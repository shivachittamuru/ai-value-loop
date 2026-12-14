"""Actual typed evidence links, not merely a sequence of report pages."""
from dataclasses import dataclass
from collections import defaultdict
from .contracts import AggregateWork, CostItem, CoworkReview, Portfolio, Review, Work
from .economics import calculate
from .decisions import assess

@dataclass(frozen=True)
class Node:
    id: str
    review_id: str
    stage: str
    label: str
    detail: dict

@dataclass(frozen=True)
class Edge:
    source: str
    target: str
    relation: str

class EvidenceChain:
    def __init__(self, portfolio: Portfolio):
        self.nodes: dict[str, Node] = {}
        self.edges: list[Edge] = []
        self._up = defaultdict(list)
        self._down = defaultdict(list)
        specs = {s.workload_id: s for s in portfolio.specs}
        def node(r, id, stage, label, detail):
            self.nodes[id] = Node(id, r.review_id, stage, label, detail)
        def edge(source, target, relation):
            e = Edge(source, target, relation)
            if e not in self.edges:
                self.edges.append(e); self._up[target].append(e); self._down[source].append(e)
        def evidence_links(r, x, ids, relation="supports"):
            for i in ids: edge(i, x.id, relation)
        for r in portfolio.reviews:
            spec = specs[r.workload_id]
            eid = r.review_id + ":assessment"
            eco = calculate(r)
            decision = assess(spec, r, portfolio.policy)
            wid = r.review_id + ":workload"
            node(r, wid, "Workload", spec.name, {**spec.model_dump(mode="json"), "period": r.period})
            edge(wid, eid, "business purpose and decision authority")
            node(r, eid, "Decision", "Current decision assessment", {"quadrant": decision.quadrant, "recommendation": decision.recommended_action, "reasons": list(decision.reasons), "benefit_to_cost": eco.benefit_to_cost, "evidence_rating": eco.evidence_rating.value})
            for x in r.evidence:
                node(r, x.id, "Source evidence", f"{x.kind}: {x.source_record}", x.model_dump(mode="json"))
            if isinstance(r, Review):
                for x in r.executions:
                    node(r, x.id, "Execution", x.label, x.model_dump(mode="json")); evidence_links(r, x, x.evidence_ids); edge(wid, x.id, "defined system boundary")
            else:
                usage, effort = r.consumption, r.effort
                node(r, usage.id, "Consumption", "Copilot Credits (aggregate)",
                     {**usage.model_dump(mode="json"), "granularity": r.granularity})
                evidence_links(r, usage, usage.evidence_ids, "reports aggregate credit allocation")
                edge(wid, usage.id, "review scope (no task-level correlation)")
                edge(usage.id, eid, "aggregate consumption context, not billed expense")
                node(r, effort.id, "Human effort", "Comparable aggregate human effort", {
                    **effort.model_dump(mode="json"), "granularity": r.granularity,
                    "assisted_human_hours": effort.assisted_human_hours,
                    "net_hours_returned": effort.net_hours_returned if effort.coverage.complete else None,
                })
                evidence_links(r, effort, effort.evidence_ids, "measures comparable active effort")
                for i in effort.estimated_assisted_hours.evidence_ids:
                    edge(i, eid, "estimated assistance context, not a formula input")
                for i in effort.productively_redeployed_hours.evidence_ids:
                    edge(i, eid, "redeployment context, not a financial claim")
                edge(wid, effort.id, "review scope")
            for x in r.work:
                detail = {**x.model_dump(mode="json"), "acceptance_definition": spec.acceptance_definition, "quality_floor": spec.quality_floor}
                if isinstance(x, AggregateWork):
                    detail["granularity"] = "cohort_period"
                node(r, x.id, "Accepted work", f"{x.accepted:,} accepted / {x.attempted:,} attempted", detail); evidence_links(r, x, x.evidence_ids)
                edge(wid, x.id, "defines work and acceptance standard")
                if isinstance(x, Work):
                    for i in x.execution_ids: edge(i, x.id, "contributes to work batch")
                edge(x.id, eid, "acceptance evidence")
            for x in r.costs:
                detail = x.model_dump(mode="json")
                if isinstance(r, CoworkReview):
                    detail["cost_boundary"] = r.cost_boundary
                    detail["cost_boundary_description"] = r.cost_boundary_description
                node(r, x.id, "Cost", f"{x.label} — ${x.amount:,.0f}", detail); evidence_links(r, x, x.evidence_ids)
                if isinstance(x, CostItem):
                    for i in x.execution_ids: edge(i, x.id, "allocated execution cost")
                edge(x.id, eid, "recurring cost basis" if x.cadence == "recurring" else "one-time context (excluded from monthly ratio)")
            for x in r.outcomes:
                node(r, x.id, "Outcome", x.label, {**x.model_dump(mode="json"), "improvement": x.improvement})
                evidence_links(r, x, x.measurement_evidence_ids, "measures outcome")
                evidence_links(r, x, x.attribution_evidence_ids, "supports attribution")
                for i in x.work_ids: edge(i, x.id, "work population")
            results = {b.benefit_id: b for b in eco.benefits}
            for x in r.benefits:
                b = results[x.id]
                node(r, x.id, "Value", x.label, {**x.model_dump(mode="json"), "gross": b.gross, "adjusted": b.adjusted, "computed_inputs": b.inputs, "calculation": b.formula, "decision_rating": b.decision_rating.value, "rating_reasons": list(b.rating_reasons)})
                evidence_links(r, x, x.evidence_ids, "supports value claim")
                for i in x.outcome_ids: edge(i, x.id, "outcome basis")
                for key, ref in x.inputs.items(): edge(ref.source_id, x.id, f"formula input: {key}")
                edge(x.id, eid, "included economic benefit" if x.included else "reviewed, excluded benefit")
            for x in r.gates:
                node(r, x.id, "Control", f"{x.name}: {x.result.value}", x.model_dump(mode="json")); evidence_links(r, x, x.evidence_ids); edge(x.id, eid, "required gate")
            for x in r.dependencies:
                node(r, x.id, "Dependency", x.description, x.model_dump(mode="json")); evidence_links(r, x, x.evidence_ids); edge(x.id, eid, "dependency exposure")
            x = r.opportunity
            node(r, x.id, "Proposal", x.title, x.model_dump(mode="json")); edge(eid, x.id, "informs proposed intervention")
            for i in x.target_claim_ids: edge(i, x.id, "claim targeted by intervention")
            if r.decision:
                x = r.decision
                node(r, x.id, "Authorized decision", f"{x.status}: {x.action}", x.model_dump(mode="json")); evidence_links(r, x, x.evidence_ids); edge(x.opportunity_id, x.id, "proposal considered")
            if r.action:
                x = r.action
                node(r, x.id, "Action", x.intervention, x.model_dump(mode="json")); evidence_links(r, x, x.evidence_ids); edge(x.decision_id, x.id, "authorizes action")
            if r.reassessment:
                x = r.reassessment
                node(r, x.id, "Reassessment", "Subsequent evidence review", x.model_dump(mode="json")); evidence_links(r, x, x.evidence_ids); edge(x.action_id, x.id, "reassesses previous action"); edge(x.id, eid, "informs new assessment")
                for b in r.benefits:
                    if b.included: edge(b.id, x.id, "new benefit evidence")
                for c in r.costs: edge(c.id, x.id, "reassessed cost")
                for w in r.work: edge(w.id, x.id, "reassessed accepted work")
                for gate in r.gates: edge(gate.id, x.id, "reassessed control")
        if any(e.source not in self.nodes or e.target not in self.nodes for e in self.edges):
            raise ValueError("Lineage contains dangling nodes")

    def upstream(self, node_id: str) -> list[Edge]: return list(self._up[node_id])
    def downstream(self, node_id: str) -> list[Edge]: return list(self._down[node_id])

    def ancestors(self, node_id: str) -> set[str]:
        seen = set(); todo = [node_id]
        while todo:
            n = todo.pop()
            for e in self.upstream(n):
                if e.source not in seen: seen.add(e.source); todo.append(e.source)
        return seen

    def descendants(self, node_id: str) -> set[str]:
        seen = set(); todo = [node_id]
        while todo:
            n = todo.pop()
            for e in self.downstream(n):
                if e.target not in seen: seen.add(e.target); todo.append(e.target)
        return seen
