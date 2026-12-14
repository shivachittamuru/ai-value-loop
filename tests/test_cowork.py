import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from ai_value_loop.api import app
from ai_value_loop.contracts import CoworkReview, GateResult, Portfolio, Rating, Review, WorkloadSpec
from ai_value_loop.decisions import assess
from ai_value_loop.economics import CoworkEconomics, calculate
from ai_value_loop.lineage import EvidenceChain
from ai_value_loop.repository import load_portfolio, validate_portfolio

ROOT = Path(__file__).resolve().parents[1]
BRIEFING = "account-briefing:2026-09"
FINANCE = "financial-reporting:2026-09"
RESEARCH = "research-analysis:2026-09"
FOLLOWUP = "account-briefing:2026-10"
client = TestClient(app)


@pytest.fixture
def portfolio():
    return load_portfolio(ROOT / "data" / "synthetic" / "cowork")


def review(portfolio, rid=BRIEFING):
    result = next(r for r in portfolio.reviews if r.review_id == rid)
    assert isinstance(result, CoworkReview)
    return result


def economics(r):
    result = calculate(r)
    assert isinstance(result, CoworkEconomics)
    return result


def source(r, kind):
    return next(e for e in r.evidence if e.kind == kind)


@pytest.mark.parametrize(
    "rid,accepted,attempted,credits,charge,cost,baseline,assisted,capacity,realized,rating,action",
    [
        (BRIEFING, 80, 100, 50_000, 500, 750, 160, 60, 7_500, None, Rating.PARTIAL, "Prove"),
        (FINANCE, 54, 60, 60_000, 600, 1_000, 162, 72, 6_750, 4_000, Rating.STRONG, "Scale candidate"),
        (RESEARCH, 65, 100, 90_000, 900, 1_500, 130, 105, 1_875, 1_200, Rating.STRONG, "Optimize"),
        (FOLLOWUP, 90, 100, 45_000, 450, 700, 180, 50, 9_750, None, Rating.PARTIAL, "Prove"),
    ],
)
def test_cowork_economics(portfolio, rid, accepted, attempted, credits, charge, cost, baseline, assisted,
                          capacity, realized, rating, action):
    r = review(portfolio, rid)
    e = economics(r)
    assert (e.accepted, e.attempted, e.allocated_credits) == (accepted, attempted, credits)
    assert (e.billed_credit_expenditure, e.recurring_cost) == (charge, cost)
    assert e.effective_credit_rate == pytest.approx(.01)
    assert e.acceptance_rate == pytest.approx(accepted / attempted)
    assert e.credits_per_accepted_deliverable == pytest.approx(credits / accepted)
    assert e.incremental_spend_per_accepted_deliverable == pytest.approx(cost / accepted)
    assert (r.effort.manual_baseline_hours, e.assisted_human_hours, e.net_hours_returned) == (baseline, assisted, baseline - assisted)
    assert (e.potential_capacity_value, e.realized_financial_value) == (capacity, realized)
    assert e.estimated_benefit == (realized if realized is not None else capacity)
    assert e.benefit_to_cost == pytest.approx(e.estimated_benefit / cost)
    assert e.effort_measurement_rating == Rating.STRONG and e.evidence_rating == rating
    assert e.productively_redeployed_hours is None and e.provider_cost is None
    assert e.estimated_assisted_hours == (115 if rid == BRIEFING else None)
    spec = next(s for s in portfolio.specs if s.workload_id == r.workload_id)
    decision = assess(spec, r, portfolio.policy)
    assert decision.recommended_action == action
    assert decision.expansion_eligible == (rid == FINANCE)


def test_aggregate_lineage_and_reassessment(portfolio):
    graph = EvidenceChain(portfolio)
    old, new = review(portfolio), review(portfolio, FOLLOWUP)
    assert old.action is not None and old.decision is not None and new.reassessment is not None
    assert all(n.stage != "Execution" for n in graph.nodes.values())
    assert old.work[0].id not in graph.descendants(old.consumption.id)
    assert old.consumption.id in graph.descendants(source(old, "Credit usage").id)
    assert source(old, "Product estimate").id not in graph.ancestors(old.benefits[0].id)
    assert source(old, "Product estimate").id in graph.ancestors(old.review_id + ":assessment")
    assert old.effort.id in graph.ancestors(old.benefits[0].id)
    assert old.decision.id in graph.ancestors(new.reassessment.id)
    assert new.review_id + ":assessment" in graph.descendants(old.action.id)
    assert economics(new).one_time_cost == new.reassessment.actual_one_time_cost == 150
    assert new.reassessment.actual_one_time_cost < old.decision.authorized_funding
    assert new.decision is None
    assert all(node_id not in graph.descendants(node_id) for node_id in graph.nodes)


def test_absent_and_partial_evidence_is_not_zero(portfolio):
    r = review(portfolio)
    assert r.benefits[0].included
    r.benefits[0].included = False
    r.work[0].coverage.eligible = 110
    r.work[0].coverage.gap_reason = "Ten delegated cases outside the reviewed register."
    validate_portfolio(portfolio)
    e = economics(r)
    assert e.accepted == 80  # Observed count, not a population-wide denominator.
    assert e.acceptance_rate is e.cost_per_accepted is e.credits_per_accepted_deliverable is None
    assert e.realized_financial_value is e.estimated_benefit is e.benefit_to_cost is None
    assert assess(portfolio.specs[0], r, portfolio.policy).recommended_action == "Obtain evidence"


def test_negative_net_effort_is_not_clamped(portfolio):
    r = review(portfolio)
    r.effort.failed_attempt_hours += 110
    record = source(r, "Effort study")
    record.facts.update(failed_attempt_hours=118, current=170)
    r.outcomes[0].current = 170
    validate_portfolio(portfolio)
    assert economics(r).net_hours_returned == -10
    assert economics(r).potential_capacity_value == -750


def test_substantiated_zero_is_distinct_from_unknown(portfolio):
    r = review(portfolio, FINANCE)
    expense = r.outcomes[1]
    expense.current = expense.baseline
    source(r, "External expense ledger").facts["current"] = expense.baseline
    validate_portfolio(portfolio)
    assert economics(r).realized_financial_value == 0
    assert economics(review(portfolio)).realized_financial_value is None


def test_billed_expense_does_not_follow_credits_automatically(portfolio):
    r = review(portfolio, RESEARCH)
    assert r.consumption.total_credits == 91_000
    assert economics(r).unallocated_credits == 1_000
    r.costs[0].amount = 675
    source(r, "Credit billing").facts["amount"] = 675
    validate_portfolio(portfolio)
    e = economics(r)
    assert e.allocated_credits == 90_000 and e.billed_credit_expenditure == 675
    assert e.effective_credit_rate == pytest.approx(.0075)
    r.consumption.coverage.eligible = 2
    r.consumption.coverage.gap_reason = "A source period could not be reconciled."
    validate_portfolio(portfolio)
    assert economics(r).credits_per_accepted_deliverable is None


def test_cost_boundaries_are_not_interchangeable(portfolio):
    r = review(portfolio, FINANCE)
    r.costs[1].category = "human_labor"
    with pytest.raises(ValueError, match="Incremental spend excludes labor"):
        validate_portfolio(portfolio)
    r.cost_boundary = "full"
    r.cost_boundary_description = "Full delivery expenditure including human labor."
    validate_portfolio(portfolio)
    assert economics(r).incremental_spend_per_accepted_deliverable is None
    assert economics(r).cost_per_accepted == pytest.approx(1_000 / 54)


def test_controls_and_attribution_can_block_funding(portfolio):
    r = review(portfolio, FINANCE)
    spec = next(s for s in portfolio.specs if s.workload_id == r.workload_id)
    r.gates[0].result = GateResult.CONDITIONAL
    result = assess(spec, r, portfolio.policy)
    assert result.quadrant == "Scale" and result.recommended_action == "Review required"
    assert not result.expansion_eligible
    r.gates[0].result = GateResult.PASS
    source(r, "Financial attribution").rating = Rating.PARTIAL
    e = economics(r)
    assert e.realized_financial_value is None
    assert assess(spec, r, portfolio.policy).recommended_action == "Prove"


@pytest.mark.parametrize(
    "mutation,error",
    [
        ("execution", "executions"),
        ("allocation", "must reconcile"),
        ("acceptance", "covered attempt population"),
        ("usage_as_billing", "Expected Credit billing"),
        ("estimate_as_effort", "Capacity requires validated net hours"),
        ("overlap", "capacity and realized value overlap"),
        ("unsubstantiated_finance", "Expected Finance sign-off"),
        ("double_count", "counted twice"),
        ("mixed", "evidence profiles"),
        ("duplicate_scope", "Duplicate Cowork workload scope"),
    ],
)
def test_profile_rejects_misleading_evidence(portfolio, mutation, error):
    data = portfolio.model_dump(mode="json")
    account, finance, research, _ = data["reviews"]
    if mutation == "execution":
        account["executions"] = []
    elif mutation == "allocation":
        research["consumption"]["unallocated_credits"] = 0
    elif mutation == "acceptance":
        account["work"][0]["attempted"] = 101
    elif mutation == "usage_as_billing":
        account["costs"][0]["evidence_ids"] = account["consumption"]["evidence_ids"]
    elif mutation == "estimate_as_effort":
        estimate = account["effort"]["estimated_assisted_hours"]["evidence_ids"][0]
        next(e for e in account["evidence"] if e["id"] == estimate)["facts"]["net_hours_returned"] = 115
        account["benefits"][0]["inputs"]["net_hours_returned"]["source_id"] = estimate
    elif mutation == "overlap":
        finance["benefits"][0].update(included=True, overlap_group="another-label")
    elif mutation == "unsubstantiated_finance":
        finance["benefits"][1]["evidence_ids"] = finance["effort"]["evidence_ids"]
    elif mutation == "double_count":
        account_usage = next(e for e in account["evidence"] if e["kind"] == "Credit usage")
        finance_usage = next(e for e in finance["evidence"] if e["kind"] == "Credit usage")
        finance_usage["source_record"] = account_usage["source_record"]
    elif mutation == "mixed":
        for field in ("profile", "business_function_id", "use_case_id", "cohort_id"):
            del data["specs"][0][field]
    elif mutation == "duplicate_scope":
        for field in ("business_function_id", "use_case_id", "cohort_id"):
            data["specs"][1][field] = data["specs"][0][field]
    with pytest.raises((ValueError, ValidationError), match=error):
        validate_portfolio(Portfolio.model_validate(data))


def test_cowork_api_scope_and_scenario():
    assert {p["portfolio_id"] for p in client.get("/api/portfolios").json()["portfolios"]} == {"enterprise-agents", "cowork"}
    default = client.get("/api/bootstrap").json()
    assert default == client.get("/api/bootstrap?portfolio=enterprise-agents").json()
    assert default["funding"] == {"proposed": 1_700_000, "authorized": 300_000}
    path = "/api/bootstrap?portfolio=cowork"
    data = client.get(path).json()
    assert data["initial_ids"] == [BRIEFING, FINANCE, RESEARCH]
    assert data["latest_ids"] == [FOLLOWUP, FINANCE, RESEARCH]
    assert set(r["review_id"] for r in data["reviews"]).isdisjoint(r["review_id"] for r in default["reviews"])
    row = data["reviews"][0]
    assert (row["product_id"], row["cohort_id"], row["granularity"]) == (
        "microsoft-copilot-cowork", "sales-pilot", "cohort_period"
    )
    assert row["economics"]["realized_financial_value"] is None
    assert row["coverage"]["financial"]["covered"] == 0
    request = {"overrides": {BRIEFING: {f"{BRIEFING}:capacity-value": {"hourly_rate": 90}}}}
    response = client.post("/api/scenario?portfolio=cowork", json=request)
    assert response.status_code == 200
    projected = response.json()["reviews"][0]
    assert projected["projection"]["benefit"] == 9_000
    assert projected["economics"] == row["economics"]
    assert projected["decision"] == row["decision"]
    assert not projected["projected_assessment"]["expansion_eligible"]
    assert client.get(path).json() == data
    assert client.post("/api/scenario", json=request).status_code == 422
    assert client.get("/api/bootstrap?portfolio=combined").status_code == 422


@pytest.mark.parametrize(
    "accepted,effort,expected_spend_per_accepted,net,capacity,redeployed",
    [(90, 50, 700 / 90, 130, 9_750, 4_875), (0, 5, None, -5, -375, 0)],
)
def test_workflow_projection_keeps_recorded_decision_and_evidence(
    accepted, effort, expected_spend_per_accepted, net, capacity, redeployed,
):
    baseline = client.get("/api/bootstrap?portfolio=cowork").json()["reviews"]
    response = client.post("/api/scenario?portfolio=cowork", json={"cowork_assumptions": {BRIEFING: {
        "credits_per_attempt": 450, "accepted_deliverables": accepted,
        "human_effort_hours": effort, "productive_redeployment": .5,
    }}})
    assert response.status_code == 200
    projected = response.json()["reviews"]
    for row, original in zip(projected, baseline, strict=True):
        projection = row.pop("cowork_projection")
        original.pop("cowork_projection")
        assert row == original
        if row["review_id"] == BRIEFING:
            assert projection == {
                "projected_credits": 45_000, "credit_cost": 450, "incremental_spend": 700,
                "spend_per_accepted": expected_spend_per_accepted, "net_hours_returned": net,
                "potential_capacity_value": capacity, "modeled_redeployed_value": redeployed,
            }
            assert row["economics"]["realized_financial_value"] is None
            assert row["assessment"]["recommended_action"] == "Prove"
        else:
            assert projection is None


@pytest.mark.parametrize("portfolio,review_id,changes", [
    ("enterprise-agents", "support:2026-09", {}),
    ("cowork", "support:2026-09", {}),
    ("cowork", BRIEFING, {"accepted_deliverables": 101}),
    ("cowork", BRIEFING, {"productive_redeployment": 1.01}),
])
def test_reject_invalid_workflow_assumptions(portfolio, review_id, changes):
    assumptions = {
        "credits_per_attempt": 450, "accepted_deliverables": 90,
        "human_effort_hours": 50, "productive_redeployment": .5, **changes,
    }
    response = client.post(f"/api/scenario?portfolio={portfolio}", json={"cowork_assumptions": {review_id: assumptions}})
    assert response.status_code == 422


def test_cowork_capability_catalog_is_scoped(portfolio):
    response = client.get("/api/microsoft-capabilities?portfolio=cowork")
    assert response.status_code == 200
    catalog = response.json()
    assert {m["workload_id"] for m in catalog["workloads"]} == {s.workload_id for s in portfolio.specs}
    assert {i["proposal_id"] for m in catalog["workloads"] for i in m["interventions"]} == {
        r.opportunity.id for r in portfolio.reviews
    }
    for mapping in catalog["workloads"]:
        graph = next(m for m in mapping["evidence_mappings"] if m["capability_id"] == "graph-cost-management")
        assert graph["evidence_types"] == ["Consumption"]
    default = client.get("/api/microsoft-capabilities").json()
    assert "copilot-cowork" not in {cap["id"] for cap in default["capabilities"]}


def test_json_schema_parity():
    for name, model in (("portfolio", Portfolio), ("review", Review), ("workload-spec", WorkloadSpec)):
        stored = json.loads((ROOT / "schemas" / f"{name}.schema.json").read_text(encoding="utf-8"))
        assert stored == model.model_json_schema()
