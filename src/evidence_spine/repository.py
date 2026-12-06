"""Load and validate local source records; reject broken lineage and overlapping benefits."""
from __future__ import annotations
import json
from math import isclose
from pathlib import Path
from .contracts import Portfolio, Review, InputRef, EvidenceRecord, Outcome, Work, ClaimNature, Attribution, GateResult, Rating

FORMULA_INPUTS = {
    "time_capacity": {"volume", "time_saved", "hourly_rate", "realization"},
    "revenue_contribution": {"revenue", "margin"},
    "conversion_contribution": {"volume", "uplift", "contract_value", "margin", "recognition"},
    "avoided_cost": {"baseline_spend", "current_spend"},
}


def load_portfolio(path: str | Path) -> Portfolio:
    p = Path(path)
    manifest = json.loads((p / "portfolio.json").read_text(encoding="utf-8"))
    specs = [json.loads((p / f).read_text(encoding="utf-8")) for f in manifest["specs"]]
    reviews = [json.loads((p / f).read_text(encoding="utf-8")) for f in manifest["reviews"]]
    portfolio = Portfolio.model_validate({"schema_version": manifest["schema_version"], "policy": manifest["policy"], "specs": specs, "reviews": reviews})
    validate_portfolio(portfolio)
    return portfolio


def resolve_input(review: Review, ref: InputRef) -> float:
    node = review.nodes().get(ref.source_id)
    if isinstance(node, EvidenceRecord) and ref.field in node.facts:
        return node.facts[ref.field]
    if isinstance(node, Outcome) and ref.field in {"baseline", "current", "improvement"}:
        return float(getattr(node, ref.field))
    if isinstance(node, Work) and ref.field in {"attempted", "accepted", "human_intervention"}:
        return float(getattr(node, ref.field))
    raise ValueError(f"Invalid input reference {ref.source_id}.{ref.field}")


def validate_portfolio(p: Portfolio) -> None:
    specs = {s.workload_id: s for s in p.specs}
    reviews = {r.review_id: r for r in p.reviews}
    if len(specs) != len(p.specs) or len(reviews) != len(p.reviews):
        raise ValueError("Duplicate workload or review ID")
    if len({(r.workload_id, r.period) for r in p.reviews}) != len(p.reviews):
        raise ValueError("Duplicate workload-period")
    if set(specs) != {r.workload_id for r in p.reviews}:
        raise ValueError("Every specification needs a review and vice versa")
    seen: set[str] = set()
    for r in p.reviews:
        groups = [r.evidence, r.executions, r.work, r.costs, r.outcomes, r.benefits, r.gates, r.dependencies, [r.opportunity], [x for x in (r.decision, r.action, r.reassessment) if x]]
        for group in groups:
            for n in group:
                if n.id in seen or n.id.endswith((":assessment", ":workload")):
                    raise ValueError(f"Duplicate or reserved node ID {n.id}")
                seen.add(n.id)
        ev = {x.id for x in r.evidence}
        ex = {x.id for x in r.executions}
        wk = {x.id for x in r.work}
        oc = {x.id for x in r.outcomes}
        bc = {x.id for x in r.benefits}
        def refs(ids, allowed, context):
            if len(ids) != len(set(ids)) or not set(ids) <= allowed:
                raise ValueError(f"Invalid or repeated references in {context}: {ids}")
        for x in [*r.executions, *r.work, *r.costs, *r.benefits, *r.gates, *r.dependencies, *[q for q in (r.decision, r.action, r.reassessment) if q]]:
            refs(x.evidence_ids, ev, x.id)
        for x in r.work: refs(x.execution_ids, ex, x.id)
        assigned = [e for x in r.work for e in x.execution_ids]
        if len(assigned) != len(set(assigned)) or set(assigned) != ex:
            raise ValueError("Execution batches must map to exactly one work batch")
        execution = {x.id: x for x in r.executions}
        for x in r.work:
            if sum(execution[k].attempts for k in x.execution_ids) != x.attempted:
                raise ValueError("Execution and attempted work totals disagree")
        for x in r.costs: refs(x.execution_ids, ex, x.id)
        # When a source exposes the numeric fact, the normalized record must reconcile.
        source_by_id = {e.id: e for e in r.evidence}
        def reconcile(record, evidence_ids, fields):
            for field in fields:
                actual = getattr(record, field)
                candidates = [source_by_id[i].facts[field] for i in evidence_ids if field in source_by_id[i].facts]
                if candidates and not all(isclose(actual, value, rel_tol=1e-9, abs_tol=1e-8) for value in candidates):
                    raise ValueError(f"Source fact does not reconcile: {record.id}.{field}")
        for x in r.executions: reconcile(x, x.evidence_ids, ("attempts", "model_calls", "tokens", "retries"))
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
            expected_kind = {"time_capacity": "capacity", "revenue_contribution": "revenue_contribution", "conversion_contribution": "revenue_contribution", "avoided_cost": "avoided_cost"}[b.formula]
            if b.kind != expected_kind:
                raise ValueError("Formula does not match benefit kind")
            expected_units = {"time_capacity": {"volume":"work units","hourly_rate":"USD/hour","realization":"fraction"}, "revenue_contribution":{"revenue":"USD","margin":"fraction"}, "conversion_contribution":{"volume":"opportunities","uplift":"fraction","contract_value":"USD/opportunity","margin":"fraction","recognition":"fraction"}, "avoided_cost":{"baseline_spend":"USD","current_spend":"USD"}}[b.formula]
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
            for ref in b.inputs.values():
                value = resolve_input(r, ref)
                if ref.field == "improvement" and ref.source_id not in b.outcome_ids:
                    raise ValueError("Benefit input outcome not linked")
                if value < 0 and ref.field != "improvement":
                    raise ValueError("Economic inputs must be nonnegative")
            if b.nature == ClaimNature.REALIZED and b.kind == "capacity":
                raise ValueError("Capacity estimates cannot be marked realized cash benefit")
            if b.attribution in (Attribution.ATTRIBUTED, Attribution.INCREMENTAL):
                linked = [o for o in r.outcomes if o.id in b.outcome_ids]
                allowed = {Attribution.INCREMENTAL} if b.attribution == Attribution.INCREMENTAL else {Attribution.INCREMENTAL, Attribution.ATTRIBUTED}
                if not all(o.attribution in allowed for o in linked):
                    raise ValueError("Benefit attribution outruns linked outcome evidence")
        if not included_groups:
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
            if r.reassessment.actual_one_time_cost != sum(c.amount for c in r.costs if c.cadence == "one_time"):
                raise ValueError("Reassessment one-time cost does not reconcile")
            if r.reassessment.actual_one_time_cost > prev.decision.authorized_funding:
                raise ValueError("Reassessment spending exceeds authorization")
    # Check formula domains and cost/benefit arithmetic as part of loading.
    from .economics import evaluate_benefit
    for r in p.reviews:
        for b in r.benefits: evaluate_benefit(r, b)


def snapshot(p: Portfolio, followup: bool = False) -> list[Review]:
    """Earliest or latest available review for each workload. No silent period filling."""
    return [sorted((r for r in p.reviews if r.workload_id == s.workload_id), key=lambda r: r.period)[-1 if followup else 0] for s in p.specs]
