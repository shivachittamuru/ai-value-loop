"""Transparent candidate assessment; never authorizes spending."""
from dataclasses import dataclass
from .contracts import WorkloadSpec, EvidenceReview, Policy, Rating, GateResult
from .economics import Economics, Projection, calculate, RANK

@dataclass(frozen=True)
class Assessment:
    quadrant: str
    recommended_action: str
    reasons: tuple[str, ...]
    expansion_eligible: bool
    hypothetical: bool


def assess(spec: WorkloadSpec, review: EvidenceReview, policy: Policy, projection: Projection | None = None) -> Assessment:
    econ = calculate(review)
    ratio = projection.ratio if projection else econ.benefit_to_cost
    hypothetical = bool(projection and projection.active)
    strong = econ.evidence_rating == Rating.STRONG
    if ratio is None or econ.evidence_rating == Rating.UNKNOWN:
        quadrant = "Insufficient data"
    elif ratio >= policy.economic_hurdle:
        quadrant = "Scale" if strong else "Investigate"
    else:
        quadrant = "Optimize" if strong else "Reconsider"
    reasons = [f"{'Projected' if hypothetical else 'Current'} benefit/cost: {ratio:.2f}×" if ratio is not None else "Cost basis unavailable",
               f"Recorded decision-relevant evidence: {econ.evidence_rating.value}",
               f"Illustrative economic hurdle: {policy.economic_hurdle:.2f}×"]
    unresolved = [g for g in review.gates if g.result != GateResult.PASS]
    dependencies = [d for d in review.dependencies if not d.last_tested]
    eligible = quadrant == "Scale" and not unresolved and not dependencies and not hypothetical and not spec.mandatory
    if unresolved or dependencies:
        action = "Review required"
        reasons.extend(f"{g.name}: {g.result.value} — {g.condition}" for g in unresolved)
        reasons.extend(f"Untested fallback: {d.description}" for d in dependencies)
        if spec.mandatory:
            reasons.append("Mandatory service: maintain authorized continuity while control owner assesses restrictions; do not retire automatically.")
    elif spec.mandatory:
        action = "Sustain"
        reasons.append("Mandatory service assessed against its required obligation and continuity, not growth return alone.")
    elif quadrant == "Scale":
        action = "Validate scale hypothesis" if hypothetical else "Scale candidate"
    elif quadrant == "Optimize":
        action = "Optimize"
    elif quadrant == "Investigate":
        action = "Prove"
    elif quadrant == "Reconsider":
        action = "Reconsider / bounded proof"
    else:
        action = "Obtain evidence"
    if hypothetical:
        reasons.append("Scenario assumptions are not new evidence or an authorization.")
    if eligible:
        reasons.append("Candidate only: marginal economics, capacity, authority and funding still need review.")
    return Assessment(quadrant, action, tuple(reasons), eligible, hypothetical)
