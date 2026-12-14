"""Load and validate local source records; reject broken lineage and overlapping benefits."""
from __future__ import annotations
import json
from math import isclose
from pathlib import Path
from .contracts import (
    AggregateEffort, AggregateWork, Attribution, ClaimNature, CoworkReview,
    CoworkWorkloadSpec, EvidenceRecord, EvidenceReview, GateResult, InputRef,
    Outcome, Portfolio, Rating, Review, Work,
)

FORMULA_INPUTS = {
    "time_capacity": {"volume", "time_saved", "hourly_rate", "realization"},
    "aggregate_capacity": {"net_hours_returned", "hourly_rate"},
    "revenue_contribution": {"revenue", "margin"},
    "conversion_contribution": {"volume", "uplift", "contract_value", "margin", "recognition"},
    "avoided_cost": {"baseline_spend", "current_spend"},
}


def load_portfolio(path: str | Path) -> Portfolio:
    p = Path(path)
    manifest = json.loads((p / "portfolio.json").read_text(encoding="utf-8"))
    specs = [json.loads((p / f).read_text(encoding="utf-8")) for f in manifest["specs"]]
    reviews = [json.loads((p / f).read_text(encoding="utf-8")) for f in manifest["reviews"]]
    portfolio = Portfolio.model_validate({**manifest, "specs": specs, "reviews": reviews})
    validate_portfolio(portfolio)
    return portfolio


def resolve_input(review: EvidenceReview, ref: InputRef) -> float:
    node = review.nodes().get(ref.source_id)
    if isinstance(node, EvidenceRecord) and ref.field in node.facts:
        return node.facts[ref.field]
    if isinstance(node, Outcome) and ref.field in {"baseline", "current", "improvement"}:
        return float(getattr(node, ref.field))
    if isinstance(node, Work) and ref.field in {"attempted", "accepted", "human_intervention"}:
        return float(getattr(node, ref.field))
    if isinstance(node, AggregateWork) and node.coverage.complete and ref.field in {"attempted", "accepted"}:
        return float(getattr(node, ref.field))
    if isinstance(node, AggregateEffort) and node.coverage.complete and ref.field == "net_hours_returned":
        return node.net_hours_returned
    raise ValueError(f"Invalid input reference {ref.source_id}.{ref.field}")

def _validate_cowork(review: CoworkReview, sources: dict[str, EvidenceRecord]) -> None:
    def require_facts(ids: list[str], kind: str, **facts: float) -> None:
        records = [sources[i] for i in ids]
        if any(record.kind != kind for record in records):
            raise ValueError(f"Expected {kind} source in {review.review_id}")
        for field, value in facts.items():
            observed = [record.facts[field] for record in records if field in record.facts]
            if not observed or not all(isclose(value, x, rel_tol=0, abs_tol=1e-8) for x in observed):
                raise ValueError(f"{kind} source fact does not reconcile: {field}")

    work = review.work[0]
    require_facts(work.evidence_ids, "Acceptance audit", attempted=work.attempted, accepted=work.accepted)
    usage = review.consumption
    if not usage.coverage.eligible or not review.financial_coverage.eligible:
        raise ValueError("Consumption and financial coverage require nonempty expected populations")
    require_facts(usage.evidence_ids, "Credit usage", total_credits=usage.total_credits,
                  allocated_credits=usage.allocated_credits, unallocated_credits=usage.unallocated_credits)
    effort = review.effort
    if work.coverage.complete and effort.coverage.eligible != work.accepted:
        raise ValueError("Effort comparison population must match the accepted deliverable count")
    if effort.coverage.covered == 0 and effort.manual_baseline_hours:
        raise ValueError("Manual baseline hours require a covered comparison population")
    require_facts(effort.evidence_ids, "Effort study", manual_baseline_hours=effort.manual_baseline_hours,
                  preparation_and_prompting_hours=effort.preparation_and_prompting_hours,
                  review_hours=effort.review_hours, correction_hours=effort.correction_hours,
                  failed_attempt_hours=effort.failed_attempt_hours)
    for hours, kind in ((effort.estimated_assisted_hours, "Product estimate"),
                        (effort.productively_redeployed_hours, "Redeployment evidence")):
        if hours.hours is not None:
            require_facts(hours.evidence_ids, kind, hours=hours.hours)

    charges = [c for c in review.costs if c.category == "credit_charge"]
    if len(charges) != 1 or charges[0].cadence != "recurring":
        raise ValueError("Cowork requires one reconciled recurring credit charge")
    for cost in review.costs:
        if review.cost_boundary == "incremental" and cost.category not in {"credit_charge", "other_non_labor"}:
            raise ValueError("Incremental spend excludes labor and existing license costs")
        kind = "Credit billing" if cost.category == "credit_charge" else "Delivery expenditure"
        require_facts(cost.evidence_ids, kind, amount=cost.amount)
    cost_source_ids = [i for c in review.costs for i in c.evidence_ids]
    if len(set(cost_source_ids)) != len(cost_source_ids):
        raise ValueError("Cowork expense sources cannot be counted twice")

    if len({b.formula for b in review.benefits}) != len(review.benefits):
        raise ValueError("Cowork supports one capacity claim and one expense comparison per review")
    included = [b for b in review.benefits if b.included]
    if any(b.kind == "capacity" for b in included) and any(b.nature == ClaimNature.REALIZED for b in included):
        raise ValueError("Cowork capacity and realized value overlap in this profile")
    if any(b.kind == "capacity" for b in included) and any(c.category == "human_labor" for c in review.costs):
        raise ValueError("Do not charge human effort already netted in the capacity claim")
    outcomes = {o.id: o for o in review.outcomes}
    for benefit in review.benefits:
        if benefit.formula == "aggregate_capacity":
            hours = benefit.inputs["net_hours_returned"]
            rate = benefit.inputs["hourly_rate"]
            if hours.source_id != effort.id or hours.field != "net_hours_returned":
                raise ValueError("Capacity requires validated net hours from the effort study")
            if rate.source_id not in sources or rate.field != "hourly_rate":
                raise ValueError("Capacity requires a source-backed hourly rate")
            require_facts([rate.source_id], "Capacity rate", hourly_rate=resolve_input(review, rate))
            for oid in benefit.outcome_ids:
                outcome = outcomes[oid]
                if (outcome.unit, outcome.direction, outcome.baseline, outcome.current) != (
                    "hours", "decrease", effort.manual_baseline_hours, effort.assisted_human_hours
                ) or set(outcome.measurement_evidence_ids) != set(effort.evidence_ids):
                    raise ValueError("Capacity outcome must reconcile to comparable aggregate effort")
        elif benefit.formula == "avoided_cost" and benefit.nature == ClaimNature.REALIZED:
            if (not review.financial_coverage.complete or len(benefit.outcome_ids) != 1
                    or benefit.attribution not in (Attribution.ATTRIBUTED, Attribution.INCREMENTAL)):
                raise ValueError("Realized Cowork value requires comparable, attributable financial evidence")
            outcome = outcomes[benefit.outcome_ids[0]]
            if (outcome.unit, outcome.direction) != ("USD", "decrease"):
                raise ValueError("Realized Cowork avoidance requires a comparable USD expense reduction")
            for key, field in (("baseline_spend", "baseline"), ("current_spend", "current")):
                ref = benefit.inputs[key]
                if (ref.source_id, ref.field) != (outcome.id, field):
                    raise ValueError("Realized value inputs must reference the financial outcome")
            require_facts(outcome.measurement_evidence_ids, "External expense ledger",
                          baseline=outcome.baseline, current=outcome.current)
            require_facts(outcome.attribution_evidence_ids, "Financial attribution")
            require_facts(benefit.evidence_ids, "Finance sign-off")
        else:
            raise ValueError("Unsupported Cowork claim: use validated capacity or realized expense avoidance")


def validate_portfolio(p: Portfolio) -> None:
    specs = {s.workload_id: s for s in p.specs}
    reviews = {r.review_id: r for r in p.reviews}
    if len(specs) != len(p.specs) or len(reviews) != len(p.reviews):
        raise ValueError("Duplicate workload or review ID")
    if len({(r.workload_id, r.period) for r in p.reviews}) != len(p.reviews):
        raise ValueError("Duplicate workload-period")
    if set(specs) != {r.workload_id for r in p.reviews}:
        raise ValueError("Every specification needs a review and vice versa")
    scopes = [(s.business_function_id, s.use_case_id, s.cohort_id)
              for s in p.specs if isinstance(s, CoworkWorkloadSpec)]
    if len(set(scopes)) != len(scopes):
        raise ValueError("Duplicate Cowork workload scope")
    seen: set[str] = set()
    usage_sources: set[tuple[str, str, str]] = set()
    for r in p.reviews:
        executions = r.executions if isinstance(r, Review) else []
        profile_nodes = [r.consumption, r.effort] if isinstance(r, CoworkReview) else []
        records = [*r.evidence, *r.outcomes, *r.benefits, *r.lifecycle_nodes(),
                   *executions, *r.work, *r.costs, *profile_nodes]
        for n in records:
            if n.id in seen or n.id.endswith((":assessment", ":workload")):
                raise ValueError(f"Duplicate or reserved node ID {n.id}")
            seen.add(n.id)
        ev = {x.id for x in r.evidence}
        ex = {x.id for x in executions}
        wk = {x.id for x in r.work}
        oc = {x.id for x in r.outcomes}
        bc = {x.id for x in r.benefits}
        def refs(ids, allowed, context):
            if len(ids) != len(set(ids)) or not set(ids) <= allowed:
                raise ValueError(f"Invalid or repeated references in {context}: {ids}")
        for x in [*executions, *r.work, *r.costs, *profile_nodes, *r.benefits, *r.gates, *r.dependencies, *[q for q in (r.decision, r.action, r.reassessment) if q]]:
            refs(x.evidence_ids, ev, x.id)
        if isinstance(r, Review):
            for x in r.work: refs(x.execution_ids, ex, x.id)
            assigned = [e for x in r.work for e in x.execution_ids]
            if len(assigned) != len(set(assigned)) or set(assigned) != ex:
                raise ValueError("Execution batches must map to exactly one work batch")
            execution = {x.id: x for x in r.executions}
            for x in r.work:
                if sum(execution[k].attempts for k in x.execution_ids) != x.attempted:
                    raise ValueError("Execution and attempted work totals disagree")
            for x in r.costs: refs(x.execution_ids, ex, x.id)
        else:
            refs(r.effort.estimated_assisted_hours.evidence_ids, ev, r.effort.id)
            refs(r.effort.productively_redeployed_hours.evidence_ids, ev, r.effort.id)
        # When a source exposes the numeric fact, the normalized record must reconcile.
        source_by_id = {e.id: e for e in r.evidence}
        def reconcile(record, evidence_ids, fields):
            for field in fields:
                actual = getattr(record, field)
                candidates = [source_by_id[i].facts[field] for i in evidence_ids if field in source_by_id[i].facts]
                if candidates and not all(isclose(actual, value, rel_tol=1e-9, abs_tol=1e-8) for value in candidates):
                    raise ValueError(f"Source fact does not reconcile: {record.id}.{field}")
        for x in executions: reconcile(x, x.evidence_ids, ("attempts", "model_calls", "tokens", "retries"))
        if isinstance(r, Review):
            for x in r.work: reconcile(x, x.evidence_ids, ("attempted", "accepted", "human_intervention"))
        for x in r.costs: reconcile(x, x.evidence_ids, ("amount",))
        for x in r.outcomes:
            refs(x.work_ids, wk, x.id)
            refs(x.measurement_evidence_ids, ev, x.id)
            refs(x.attribution_evidence_ids, ev, x.id)
            reconcile(x, x.measurement_evidence_ids, ("baseline", "current"))
        included_groups = set()
        for b in r.benefits:
            refs(b.outcome_ids, oc, b.id)
            if set(b.inputs) != FORMULA_INPUTS[b.formula]:
                raise ValueError(f"Wrong formula inputs: {b.id}")
            expected_kind = {"time_capacity": "capacity", "aggregate_capacity": "capacity", "revenue_contribution": "revenue_contribution", "conversion_contribution": "revenue_contribution", "avoided_cost": "avoided_cost"}[b.formula]
            if b.kind != expected_kind:
                raise ValueError("Formula does not match benefit kind")
            expected_units = {"time_capacity": {"volume":"work units","hourly_rate":"USD/hour","realization":"fraction"}, "aggregate_capacity":{"net_hours_returned":"hours","hourly_rate":"USD/hour"}, "revenue_contribution":{"revenue":"USD","margin":"fraction"}, "conversion_contribution":{"volume":"opportunities","uplift":"fraction","contract_value":"USD/opportunity","margin":"fraction","recognition":"fraction"}, "avoided_cost":{"baseline_spend":"USD","current_spend":"USD"}}[b.formula]
            if any(b.inputs[k].unit != unit for k, unit in expected_units.items()):
                raise ValueError("Inconsistent economic input units")
            for ref in b.inputs.values():
                source = r.nodes().get(ref.source_id)
                if isinstance(source, Outcome) and (source.id not in b.outcome_ids or source.unit != ref.unit):
                    raise ValueError("Economic input outcome must be linked with matching units")
            if b.included:
                if not b.overlap_group or b.overlap_group in included_groups:
                    raise ValueError(f"Included benefits overlap: {b.id}")
                included_groups.add(b.overlap_group)
            for key, ref in b.inputs.items():
                value = resolve_input(r, ref)
                if ref.field == "improvement" and ref.source_id not in b.outcome_ids:
                    raise ValueError("Benefit input outcome not linked")
                aggregate_net_hours = b.formula == "aggregate_capacity" and key == "net_hours_returned"
                if value < 0 and ref.field != "improvement" and not aggregate_net_hours:
                    raise ValueError("Economic inputs must be nonnegative")
            if b.nature == ClaimNature.REALIZED and b.kind == "capacity":
                raise ValueError("Capacity estimates cannot be marked realized cash benefit")
            if b.attribution in (Attribution.ATTRIBUTED, Attribution.INCREMENTAL):
                linked = [o for o in r.outcomes if o.id in b.outcome_ids]
                allowed = {Attribution.INCREMENTAL} if b.attribution == Attribution.INCREMENTAL else {Attribution.INCREMENTAL, Attribution.ATTRIBUTED}
                if not all(o.attribution in allowed for o in linked):
                    raise ValueError("Benefit attribution outruns linked outcome evidence")
        if isinstance(r, CoworkReview):
            _validate_cowork(r, source_by_id)
            for i in r.consumption.evidence_ids:
                source = source_by_id[i]
                scope = (r.period, source.source_system, source.source_record)
                if scope in usage_sources:
                    raise ValueError("Cowork usage source scope cannot be counted twice")
                usage_sources.add(scope)
        elif not included_groups:
            raise ValueError("At least one included benefit required in this demo")
        for gate in r.gates:
            if gate.result == GateResult.PASS and any(source_by_id[i].rating in (Rating.WEAK, Rating.UNKNOWN) for i in gate.evidence_ids):
                raise ValueError("A passing gate requires at least Partial supporting evidence")
        names = [g.name for g in r.gates]
        if len(names) != len(set(names)) or set(names) != set(specs[r.workload_id].required_gates):
            raise ValueError("Required gates must be explicit, including unknown results")
        for d in r.dependencies: refs(d.related_workload_ids, set(specs), d.id)
        refs(r.opportunity.target_claim_ids, oc | bc, r.opportunity.id)
        if r.decision:
            if r.decision.opportunity_id != r.opportunity.id or r.decision.authority != specs[r.workload_id].owners.decision_authority:
                raise ValueError("Decision opportunity or authority mismatch")
            if r.decision.authorized_funding > r.opportunity.proposed_funding:
                raise ValueError("Authorization exceeds proposal")
        if r.action and (not r.decision or r.decision.status != "Authorized" or r.action.decision_id != r.decision.id or r.action.incurred_one_time_cost > r.decision.authorized_funding):
            raise ValueError("Action lacks valid authorization")
        if r.reassessment:
            prev = reviews.get(r.reassessment.previous_review_id)
            if not prev or prev.workload_id != r.workload_id or prev.period >= r.period or not prev.action or prev.action.id != r.reassessment.action_id:
                raise ValueError("Invalid reassessment lineage")
            if isinstance(r, CoworkReview) and isinstance(prev, CoworkReview) and r.cost_boundary != prev.cost_boundary:
                raise ValueError("Cowork reassessment requires a comparable cost boundary")
            if r.reassessment.actual_one_time_cost != sum(c.amount for c in r.costs if c.cadence == "one_time"):
                raise ValueError("Reassessment one-time cost does not reconcile")
            if r.reassessment.actual_one_time_cost > prev.decision.authorized_funding:
                raise ValueError("Reassessment spending exceeds authorization")
    # Check formula domains and cost/benefit arithmetic as part of loading.
    from .economics import evaluate_benefit
    for r in p.reviews:
        for b in r.benefits: evaluate_benefit(r, b)


def snapshot(p: Portfolio, followup: bool = False) -> list[EvidenceReview]:
    """Earliest or latest available review for each workload. No silent period filling."""
    return [sorted((r for r in p.reviews if r.workload_id == s.workload_id), key=lambda r: r.period)[-1 if followup else 0] for s in p.specs]
