from pathlib import Path
from dataclasses import asdict
import copy
import pytest
from pydantic import ValidationError
from ai_value_loop.contracts import Rating, Portfolio, Work, ClaimNature, GateResult
from ai_value_loop.repository import load_portfolio, snapshot, validate_portfolio, resolve_input
from ai_value_loop.economics import calculate, evaluate_benefit, Scenario, project, RANK
from ai_value_loop.decisions import assess
from ai_value_loop.lineage import EvidenceChain
from ai_value_loop.simulation import SalesHypothesis
from ai_value_loop.visuals import quadrant_chart

ROOT=Path(__file__).resolve().parents[1]

@pytest.fixture
def p(): return load_portfolio(ROOT/"data"/"synthetic")

def get(p, workload, period="2026-09"):
    return next(r for r in p.reviews if r.workload_id==workload and r.period==period)

def spec(p,r): return next(s for s in p.specs if s.workload_id==r.workload_id)

def test_initial_portfolio(p):
    assert len(p.specs)==5 and len(p.reviews)==6
    assert sum(calculate(r).recurring_cost for r in snapshot(p))==263000
    assert sum(r.opportunity.proposed_funding for r in snapshot(p))==1700000
    assert sum(r.decision.authorized_funding for r in snapshot(p) if r.decision)==300000
    assert {r.period for r in snapshot(p)}=={"2026-09"}

@pytest.mark.parametrize("workload,attempted,accepted,cost,benefit,rating,quadrant,action",[
    ("support",50000,38000,80000,114000,Rating.STRONG,"Optimize","Optimize"),
    ("coding",1200,900,45000,90000,Rating.PARTIAL,"Investigate","Prove"),
    ("sales",10000,8000,48000,54000,Rating.WEAK,"Reconsider","Reconsider / bounded proof"),
    ("operations",2000,1800,30000,48000,Rating.STRONG,"Scale","Review required"),
    ("knowledge",20000,15000,60000,40000,Rating.PARTIAL,"Reconsider","Sustain"),
])
def test_economics_and_decisions(p,workload,attempted,accepted,cost,benefit,rating,quadrant,action):
    r=get(p,workload);e=calculate(r);a=assess(spec(p,r),r,p.policy)
    assert (e.attempted,e.accepted,e.recurring_cost,e.estimated_benefit,e.evidence_rating)==(attempted,accepted,cost,benefit,rating)
    assert e.cost_per_accepted==pytest.approx(cost/accepted)
    assert e.benefit_to_cost==pytest.approx(benefit/cost)
    assert (a.quadrant,a.recommended_action)==(quadrant,action)
    assert not a.expansion_eligible


def test_support_nonoverlap(p):
    e=calculate(get(p,"support"));results={b.benefit_id.split(":")[-1]:b for b in e.benefits}
    assert results["benefit-capacity"].gross==114000
    assert not results["benefit-capacity"].included
    assert results["benefit-contribution"].gross==90000
    assert results["benefit-contribution"].adjusted==54000
    assert e.evidence_backed_benefit==114000
    assert e.provider_cost==35000 and e.ai_execution_cost==50000


def test_overlap_rejected(p):
    r=get(p,"support");r.benefits[0].included=True
    with pytest.raises(ValueError,match="overlap"): validate_portfolio(p)


def test_invalid_source_ref(p):
    get(p,"support").benefits[1].inputs["baseline_spend"].source_id="missing"
    with pytest.raises(ValueError,match="input reference"): validate_portfolio(p)


def test_invalid_numeric_reconciliation(p):
    get(p,"support").costs[0].amount+=1
    with pytest.raises(ValueError,match="does not reconcile"): validate_portfolio(p)


def test_invalid_work_counts():
    with pytest.raises(ValidationError): Work(id="w",attempted=10,accepted=11,human_intervention=0,execution_ids=["e"],evidence_ids=["x"])


def test_execution_trace_reconciliation(p):
    r=get(p,"support"); r.executions[0].attempts-=1
    with pytest.raises(ValueError,match="Execution and attempted"): validate_portfolio(p)


def test_causal_claim_does_not_outrun_outcome(p):
    r=get(p,"sales");r.benefits[-1].attribution="Incremental"
    with pytest.raises(ValueError,match="attribution outruns"): validate_portfolio(p)


def test_wrong_units_rejected(p):
    get(p,"coding").benefits[0].inputs["hourly_rate"].unit="USD/minute"
    with pytest.raises(ValueError,match="units"): validate_portfolio(p)


def test_source_changes_affect_portfolio_rating(p):
    r=get(p,"support");e=calculate(r);assert e.evidence_rating==Rating.STRONG
    ref=next(b for b in r.benefits if b.label=="Incremental sales contribution").inputs["margin"]
    source=next(x for x in r.evidence if x.id==ref.source_id);source.rating=Rating.WEAK
    assert calculate(r).evidence_rating==Rating.WEAK
    assert assess(spec(p,r),r,p.policy).quadrant=="Reconsider"


def test_source_changes_affect_economic_value(p):
    r=get(p,"support");b=next(b for b in r.benefits if b.kind=="revenue_contribution")
    source=next(e for e in r.evidence if e.id==b.inputs["margin"].source_id)
    source.facts["margin"]=.8
    validate_portfolio(p)
    assert calculate(r).estimated_benefit==132000
    assert assess(spec(p,r),r,p.policy).quadrant=="Scale"


def test_potential_never_evidence_backed(p):
    r=get(p,"coding");e=calculate(r)
    assert e.estimated_benefit==90000 and e.evidence_backed_benefit is None
    for ev in r.evidence:ev.rating=Rating.STRONG
    assert calculate(r).evidence_rating==Rating.PARTIAL
    assert calculate(r).evidence_backed_benefit is None


def test_scenario_changes_only_projection(p):
    r=get(p,"support"); before=r.model_dump();e=calculate(r);b=next(b for b in r.benefits if b.kind=="revenue_contribution")
    s=Scenario(.7,1.2,{b.id:{"margin":.8}});projection=project(r,s);a=assess(spec(p,r),r,p.policy,projection)
    assert projection.benefit==pytest.approx(158400) and projection.cost==56000
    assert a.quadrant=="Scale" and a.hypothetical and not a.expansion_eligible
    assert r.model_dump()==before and calculate(r)==e


def test_invalid_scenarios(p):
    with pytest.raises(ValueError): Scenario(0,1)
    with pytest.raises(ValueError): Scenario(float("nan"),1)
    r=get(p,"support");b=next(b for b in r.benefits if b.kind=="revenue_contribution")
    with pytest.raises(ValueError): project(r,Scenario(overrides={b.id:{"margin":1.2}}))
    with pytest.raises(ValueError): project(r,Scenario(overrides={b.id:{"invented":.5}}))
    with pytest.raises(ValueError): project(r,Scenario(overrides={"missing":{}}))


def test_cost_zero_unknown(p):
    r=get(p,"support")
    for c in r.costs: c.amount=0
    assert calculate(r).benefit_to_cost is None
    assert assess(spec(p,r),r,p.policy).quadrant=="Insufficient data"


def test_support_reassessment(p):
    old,new=get(p,"support"),get(p,"support","2026-12");a,b=calculate(old),calculate(new)
    assert b.recurring_cost==70000 and b.one_time_cost==240000 and b.estimated_benefit==138000
    assert b.cost_per_accepted==1.75
    assert b.cost_per_accepted/a.cost_per_accepted==pytest.approx(.83125)
    assert new.reassessment.previous_review_id==old.review_id
    assert old.decision.status=="Authorized" and old.decision.authorized_funding==300000 and new.decision is None
    assert assess(spec(p,new),new,p.policy).expansion_eligible
    assert {r.period for r in snapshot(p,True)}=={"2026-09","2026-12"}


def test_authorization_is_separate(p):
    r=get(p,"support");r.decision.authority="Unknown individual"
    with pytest.raises(ValueError,match="authority mismatch"):validate_portfolio(p)


def test_reassessment_spending_and_lineage(p):
    r=get(p,"support","2026-12");r.reassessment.actual_one_time_cost=240001
    with pytest.raises(ValueError,match="does not reconcile"):validate_portfolio(p)


def test_lineage_forward_reverse(p):
    chain=EvidenceChain(p);r=get(p,"support");new=get(p,"support","2026-12")
    target=r.review_id+":assessment";execution=r.executions[0].id;source=r.executions[0].evidence_ids[0]
    assert execution in chain.ancestors(target) and source in chain.ancestors(target)
    assert target in chain.descendants(source)
    assert new.review_id+":assessment" in chain.descendants(r.action.id)
    assert r.decision.id in chain.ancestors(new.reassessment.id)
    assert new.costs[0].id in chain.ancestors(new.reassessment.id)
    for n in chain.nodes:assert n not in chain.descendants(n) # acyclic graph


def test_chart_coordinates_use_domain(p):
    rows=[]
    for r in snapshot(p):
        e=calculate(r);a=assess(spec(p,r),r,p.policy)
        rows.append(dict(workload_id=r.workload_id,period=r.period,name=spec(p,r).name,short_name=r.workload_id,ratio=e.benefit_to_cost,baseline_ratio=e.benefit_to_cost,projected_cost=e.recurring_cost,rating=e.evidence_rating.value,rating_position=RANK[e.evidence_rating],quadrant=a.quadrant,recommendation=a.recommended_action))
    f=quadrant_chart(rows,p.policy)
    assert len(f.data)==5
    assert list(f.data[0].x)==[3] and list(f.data[0].y)==[pytest.approx(1.425)]
    assert f.layout.yaxis.title.text == "Monthly economic value / recurring cost"
    assert len(f.to_json())>100


def test_sales_hypothesis():
    s=SalesHypothesis().evaluate()
    assert s["potential_arr"]==2000000 and s["first_year_contribution"]==600000 and s["net_benefit"]==0
    assert s["break_even_uplift"]==pytest.approx(.02)
    assert SalesHypothesis(conversion_uplift=.03).evaluate()["net_benefit"]==300000
    assert SalesHypothesis(contribution_margin=0).evaluate()["break_even_uplift"] is None
