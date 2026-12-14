"""Reproducible benefit calculations. Amounts are USD in one monthly review."""
from dataclasses import dataclass, field
from math import isfinite
from .contracts import Benefit, CoworkBenefit, CoworkReview, EvidenceReview, ClaimNature, Attribution, Rating
from .repository import resolve_input

RANK = {Rating.UNKNOWN: 0, Rating.WEAK: 1, Rating.PARTIAL: 2, Rating.STRONG: 3}


def weakest(ratings) -> Rating:
    ratings = list(ratings)
    return min(ratings, key=RANK.__getitem__) if ratings else Rating.UNKNOWN


def evidence_rating(review: EvidenceReview, ids: list[str]) -> Rating:
    lookup = {e.id: e.rating for e in review.evidence}
    return weakest(lookup[i] for i in ids)

@dataclass(frozen=True)
class BenefitResult:
    benefit_id: str
    gross: float
    adjusted: float
    formula: str
    inputs: dict[str, float]
    input_rating: Rating
    decision_rating: Rating
    rating_reasons: tuple[str, ...]
    evidence_backed: bool
    included: bool


def evaluate_benefit(review: EvidenceReview, b: Benefit | CoworkBenefit, overrides: dict[str, float] | None = None) -> BenefitResult:
    """Overrides are hypotheses only. They never upgrade recorded evidence."""
    raw = {k: resolve_input(review, ref) for k, ref in b.inputs.items()}
    if overrides and not set(overrides) <= set(raw):
        raise ValueError("Unknown economic override")
    v = {**raw, **(overrides or {})}
    if any(not isfinite(x) or x < 0 for k, x in v.items() if k not in {"time_saved", "uplift", "net_hours_returned"}):
        raise ValueError("Invalid nonnegative economic input")
    if any(not isfinite(x) for x in v.values()):
        raise ValueError("Nonfinite economic input")
    for k in {"realization", "margin", "recognition"} & set(v):
        if not 0 <= v[k] <= 1:
            raise ValueError(f"{k} must be a fraction")
    if b.formula == "time_capacity":
        ref = b.inputs["time_saved"]
        source = review.nodes()[ref.source_id]
        if getattr(source, "unit", ref.unit) != ref.unit or ref.unit not in {"minutes", "hours"}:
            raise ValueError("Time savings must use consistent units")
        hours = v["volume"] * v["time_saved"] / (60 if ref.unit == "minutes" else 1)
        gross = hours * v["hourly_rate"]
        adjusted = gross * v["realization"]
        formula = "Eligible volume × time saved (hours) × loaded hourly rate × usable capacity fraction"
    elif b.formula == "aggregate_capacity":
        gross = adjusted = v["net_hours_returned"] * v["hourly_rate"]
        formula = "Validated net hours returned × illustrative hourly capacity rate (not cash)"
    elif b.formula == "revenue_contribution":
        gross = v["revenue"]
        adjusted = gross * v["margin"]
        formula = "Incremental recognized revenue × contribution margin"
    elif b.formula == "conversion_contribution":
        if not -1 <= v["uplift"] <= 1:
            raise ValueError("Conversion uplift must be a fraction")
        gross = v["volume"] * v["uplift"] * v["contract_value"]
        adjusted = gross * v["margin"] * v["recognition"]
        formula = "Eligible opportunities × conversion uplift × contract value × recognition fraction × margin"
    else:
        gross = adjusted = v["baseline_spend"] - v["current_spend"]
        formula = "Comparable baseline expenditure − current expenditure"
    if not isfinite(gross) or not isfinite(adjusted):
        raise ValueError("Nonfinite economic result")
    # No evidence averaging or inference from unrelated strong claims.
    source_nodes = review.nodes()
    ids = set(b.evidence_ids)
    for ref in b.inputs.values():
        n = source_nodes[ref.source_id]
        if hasattr(n, "rating"):
            ids.add(n.id)
        elif hasattr(n, "measurement_evidence_ids"):
            ids.update(n.measurement_evidence_ids)
        elif hasattr(n, "evidence_ids"):
            ids.update(n.evidence_ids)
    reasons = [f"Source evidence: {evidence_rating(review, sorted(ids)).value}"]
    measurement_rating = evidence_rating(review, sorted(ids))
    outcome_ratings = []
    for outcome in review.outcomes:
        if outcome.id in b.outcome_ids:
            measured = evidence_rating(review, outcome.measurement_evidence_ids)
            outcome_ratings.append(measured)
            reasons.append(f"{outcome.label}: measurement {measured.value}.")
            if b.attribution != Attribution.UNKNOWN:
                causal = evidence_rating(review, outcome.attribution_evidence_ids)
                outcome_ratings.append(causal)
                reasons.append(f"{outcome.label}: attribution evidence {causal.value}.")
    rating = weakest([measurement_rating, *outcome_ratings])
    if b.nature != ClaimNature.REALIZED:
        rating = weakest([rating, Rating.PARTIAL])
        reasons.append("Potential or observed benefit is not realized financial value; cap at Partial for this funding policy.")
    if b.attribution in (Attribution.UNKNOWN, Attribution.ASSOCIATED):
        cap = Rating.WEAK if b.attribution == Attribution.UNKNOWN else Rating.PARTIAL
        rating = weakest([rating, cap])
        reasons.append(f"Attribution is {b.attribution.value}; cap at {cap.value}.")
    if overrides and any(raw[k] != val for k, val in overrides.items()):
        reasons.append("Inputs overridden for a hypothesis; no change to recorded evidence rating.")
    backed = b.nature == ClaimNature.REALIZED and b.attribution in (Attribution.ATTRIBUTED, Attribution.INCREMENTAL) and rating == Rating.STRONG
    return BenefitResult(b.id, round(gross, 2), round(adjusted, 2), formula, v, measurement_rating, rating, tuple(reasons), backed, b.included)

@dataclass(frozen=True)
class Economics:
    recurring_cost: float
    ai_execution_cost: float | None
    provider_cost: float | None
    one_time_cost: float
    attempted: int
    accepted: int
    acceptance_rate: float | None
    cost_per_accepted: float | None
    estimated_benefit: float | None
    evidence_backed_benefit: float | None
    benefit_to_cost: float | None
    evidence_rating: Rating
    benefits: tuple[BenefitResult, ...]


@dataclass(frozen=True)
class CoworkEconomics(Economics):
    allocated_credits: int
    unallocated_credits: int
    billed_credit_expenditure: float
    effective_credit_rate: float | None
    credits_per_accepted_deliverable: float | None
    incremental_spend_per_accepted_deliverable: float | None
    cost_boundary: str
    assisted_human_hours: float
    net_hours_returned: float | None
    estimated_assisted_hours: float | None
    productively_redeployed_hours: float | None
    effort_measurement_rating: Rating
    potential_capacity_value: float | None
    realized_financial_value: float | None


def calculate(review: EvidenceReview) -> Economics:
    recurring = sum(c.amount for c in review.costs if c.cadence == "recurring")
    # Synthetic model charges are provider charges, execution includes model + allocated runtime.
    cowork = isinstance(review, CoworkReview)
    provider = None if cowork else sum(c.amount for c in review.costs if c.category == "model" and c.cadence == "recurring")
    execution = None if cowork else sum(c.amount for c in review.costs if c.category in {"model", "infrastructure"} and c.cadence == "recurring")
    one_time = sum(c.amount for c in review.costs if c.cadence == "one_time")
    attempted = sum(w.attempted for w in review.work)
    accepted = sum(w.accepted for w in review.work)
    results = tuple(evaluate_benefit(review, b) for b in review.benefits)
    included = [b for b in results if b.included]
    total = sum(b.adjusted for b in included) if included else None
    backed_claims = [b.adjusted for b in included if b.evidence_backed]
    backed = sum(backed_claims) if backed_claims else None
    # Conservative decision rating: all included benefits, recurring cost, accepted work.
    supporting = [evidence_rating(review, c.evidence_ids) for c in review.costs if c.cadence == "recurring"]
    supporting += [evidence_rating(review, w.evidence_ids) for w in review.work]
    rating = weakest([*[b.decision_rating for b in included], *supporting])
    if isinstance(review, CoworkReview) and not review.work[0].coverage.complete:
        rating = weakest([rating, Rating.PARTIAL])
    complete_work = not isinstance(review, CoworkReview) or review.work[0].coverage.complete
    common = (
        recurring, execution, provider, one_time, attempted, accepted,
        accepted/attempted if attempted and complete_work else None,
        recurring/accepted if accepted and complete_work else None,
        total, backed, total/recurring if recurring and total is not None else None, rating, results,
    )
    if not isinstance(review, CoworkReview):
        return Economics(*common)
    effort = review.effort
    usage = review.consumption
    credit_cost = sum(c.amount for c in review.costs if c.category == "credit_charge")
    comparable_credits = usage.coverage.complete and usage.allocation != "unallocated"
    capacity = next((b.adjusted for claim, b in zip(review.benefits, results) if claim.kind == "capacity"), None)
    realized = next((b.adjusted for b in results if b.evidence_backed), None)
    return CoworkEconomics(
        *common,
        allocated_credits=usage.allocated_credits, unallocated_credits=usage.unallocated_credits,
        billed_credit_expenditure=credit_cost,
        effective_credit_rate=credit_cost/usage.allocated_credits if comparable_credits and usage.allocated_credits else None,
        credits_per_accepted_deliverable=usage.allocated_credits/accepted if comparable_credits and accepted and complete_work else None,
        incremental_spend_per_accepted_deliverable=recurring/accepted if review.cost_boundary == "incremental" and accepted and complete_work else None,
        cost_boundary=review.cost_boundary, assisted_human_hours=effort.assisted_human_hours,
        net_hours_returned=effort.net_hours_returned if effort.coverage.complete else None,
        estimated_assisted_hours=effort.estimated_assisted_hours.hours,
        productively_redeployed_hours=effort.productively_redeployed_hours.hours,
        effort_measurement_rating=evidence_rating(review, effort.evidence_ids),
        potential_capacity_value=capacity, realized_financial_value=realized,
    )

@dataclass(frozen=True)
class Scenario:
    cost_multiplier: float = 1.0
    benefit_multiplier: float = 1.0
    overrides: dict[str, dict[str, float]] = field(default_factory=dict)
    def __post_init__(self):
        from math import isfinite
        if not isfinite(self.cost_multiplier) or self.cost_multiplier <= 0 or not isfinite(self.benefit_multiplier) or self.benefit_multiplier < 0:
            raise ValueError("Invalid scenario multipliers")

@dataclass(frozen=True)
class Projection:
    cost: float
    benefit: float | None
    ratio: float | None
    active: bool


@dataclass(frozen=True)
class CoworkAssumptions:
    credits_per_attempt: float
    accepted_deliverables: int
    human_effort_hours: float
    productive_redeployment: float


@dataclass(frozen=True)
class CoworkProjection:
    projected_credits: float
    credit_cost: float
    incremental_spend: float
    spend_per_accepted: float | None
    net_hours_returned: float
    potential_capacity_value: float
    modeled_redeployed_value: float


def cowork_assumptions(review: CoworkReview, economics: CoworkEconomics) -> CoworkAssumptions | None:
    if (review.cost_boundary != "incremental" or not review.work[0].coverage.complete
            or not economics.attempted or not economics.accepted or economics.effective_credit_rate is None
            or economics.net_hours_returned is None or economics.potential_capacity_value is None):
        return None
    return CoworkAssumptions(economics.allocated_credits / economics.attempted,
                             economics.accepted, economics.assisted_human_hours, 0)


def project_cowork(review: CoworkReview, economics: CoworkEconomics, assumptions: CoworkAssumptions) -> CoworkProjection:
    if cowork_assumptions(review, economics) is None or economics.effective_credit_rate is None:
        raise ValueError("Cowork scenario requires covered incremental cost, acceptance and effort evidence")
    if (not all(isfinite(x) and x >= 0 for x in (assumptions.credits_per_attempt, assumptions.human_effort_hours))
            or not 0 <= assumptions.accepted_deliverables <= economics.attempted
            or not 0 <= assumptions.productive_redeployment <= 1):
        raise ValueError("Invalid Cowork scenario assumptions")
    credits = assumptions.credits_per_attempt * economics.attempted
    credit_cost = round(credits * economics.effective_credit_rate, 2)
    spend = round(credit_cost + economics.recurring_cost - economics.billed_credit_expenditure, 2)
    baseline = review.effort.manual_baseline_hours / economics.accepted * assumptions.accepted_deliverables
    net_hours = baseline - assumptions.human_effort_hours
    capacity = next(b for b in review.benefits if b.formula == "aggregate_capacity")
    value = evaluate_benefit(review, capacity, {"net_hours_returned": net_hours}).adjusted
    return CoworkProjection(credits, credit_cost, spend,
                            spend / assumptions.accepted_deliverables if assumptions.accepted_deliverables else None,
                            net_hours, value, round(max(value, 0) * assumptions.productive_redeployment, 2))


def project(review: EvidenceReview, scenario: Scenario) -> Projection:
    base = calculate(review)
    known = {b.id for b in review.benefits}
    if not set(scenario.overrides) <= known:
        raise ValueError("Unknown benefit override")
    for b in review.benefits:
        if b.id in scenario.overrides and not set(scenario.overrides[b.id]) <= set(b.inputs):
            raise ValueError("Unknown economic input override")
    benefits = [evaluate_benefit(review, b, scenario.overrides.get(b.id)).adjusted for b in review.benefits if b.included]
    benefit = sum(benefits) * scenario.benefit_multiplier if benefits else None
    cost = base.recurring_cost * scenario.cost_multiplier
    active = scenario.cost_multiplier != 1 or scenario.benefit_multiplier != 1 or any(
        resolve_input(review, b.inputs[k]) != value for b in review.benefits for k, value in scenario.overrides.get(b.id, {}).items())
    return Projection(cost, benefit, benefit/cost if cost and benefit is not None else None, active)
