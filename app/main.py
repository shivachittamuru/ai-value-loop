"""Local, read-only-by-default Streamlit demo. All economic logic lives in src/."""
from __future__ import annotations
from pathlib import Path
import pandas as pd
import streamlit as st
from ai_value_loop.repository import load_portfolio, snapshot, resolve_input
from ai_value_loop.contracts import EvidenceRecord, Benefit, Outcome, Work, Execution, CostItem, Rating
from ai_value_loop.economics import calculate, project, Scenario, RANK, evaluate_benefit
from ai_value_loop.decisions import assess
from ai_value_loop.lineage import EvidenceChain
from ai_value_loop.simulation import SalesHypothesis
from ai_value_loop.visuals import quadrant_chart

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "synthetic"
st.set_page_config(page_title="AI Value Loop", page_icon="🧭", layout="wide")
# Read source on each rerun: edits to valid JSON become evidence on refresh, not a hidden UI writeback.
try:
    portfolio = load_portfolio(DATA)
    evidence_chain = EvidenceChain(portfolio)
except Exception as exc:
    st.error("The evidence contract did not validate. Correct the source records before assessing investments.")
    st.exception(exc)
    st.stop()
specs = {s.workload_id:s for s in portfolio.specs}
reviews = {r.review_id:r for r in portfolio.reviews}
short_names = dict(support="Support",coding="Developer",sales="Sales",operations="Operations",knowledge="Knowledge")
VIEWS = ["Portfolio decision", "Evidence Chain", "Investment lab", "Decision & reassessment"]
for key, value in {"view":VIEWS[0],"review_id":"support:2026-09","node_id":"support:2026-09:assessment","followup":False,"cost_pct":100,"benefit_pct":100,"overrides":{},"revision":0}.items():
    if key not in st.session_state: st.session_state[key]=value
# Keep active Streamlit sessions on the renamed view after a code reload.
if st.session_state.view=="Evidence Spine":
    st.session_state.view="Evidence Chain"
if st.session_state.review_id not in reviews:
    st.session_state.review_id=next(iter(reviews))
if st.session_state.node_id not in evidence_chain.nodes:
    st.session_state.node_id=st.session_state.review_id+":assessment"


def money(n): return "—" if n is None else f"${n:,.0f}"
def ratio(n): return "—" if n is None else f"{n:.2f}×"
def percent(n): return "—" if n is None else f"{n:.1%}"
def display_text(text):
    replacements = {
        "Current benefit/cost:": "Current value / cost:",
        "Projected benefit/cost:": "Projected value / cost:",
        "included economic benefit": "included economic value",
        "reviewed, excluded benefit": "reviewed, excluded value",
        "new benefit evidence": "new value evidence",
        "Unknown benefit override": "Unknown value claim override",
        "Potential or observed benefit is not realized financial value": "Potential or observed value is not realized financial value",
        "shared benefits without allocation": "shared value without allocation",
        "a separately additive benefit": "separately additive value",
        "commercial benefit pathway": "commercial value pathway",
        "avoided-cost benefits": "avoided-cost value claims",
        "proof of realized benefit": "proof of realized value",
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    return text

def fmt_input(v, unit):
    if unit=="fraction": return f"{v:.1%}"
    if unit.startswith("USD"): return f"${v:,.2f}"
    return f"{v:,.2f}".rstrip("0").rstrip(".")

def goto(view, review_id=None, node_id=None):
    st.session_state.view=view
    if review_id:
        st.session_state.review_id=review_id
        st.session_state.node_id=node_id or review_id+":assessment"
    elif node_id:
        st.session_state.node_id=node_id
        st.session_state.review_id=evidence_chain.nodes[node_id].review_id
    st.rerun()

def reset_scenario():
    st.session_state.cost_pct=100
    st.session_state.benefit_pct=100
    st.session_state.overrides={}
    st.session_state.revision+=1

def scenario_for(r):
    return Scenario(st.session_state.cost_pct/100,st.session_state.benefit_pct/100,st.session_state.overrides.get(r.review_id,{}))

def selection():
    r=reviews[st.session_state.review_id]
    return r,specs[r.workload_id]

def portfolio_rows(selected_reviews):
    result=[]
    for r in selected_reviews:
        spec=specs[r.workload_id]; e=calculate(r); p=project(r,scenario_for(r)); a=assess(spec,r,portfolio.policy,p); base=assess(spec,r,portfolio.policy)
        result.append(dict(workload_id=r.workload_id,review_id=r.review_id,name=spec.name,short_name=short_names.get(r.workload_id,spec.name),period=r.period,baseline_cost=e.recurring_cost,projected_cost=p.cost,baseline_benefit=e.estimated_benefit,projected_benefit=p.benefit,baseline_ratio=e.benefit_to_cost,ratio=p.ratio,rating=e.evidence_rating.value,rating_position=RANK[e.evidence_rating],quadrant=a.quadrant,baseline_quadrant=base.quadrant,recommendation=a.recommended_action,baseline_recommendation=base.recommended_action,hypothetical=p.active))
    return result

def current_metrics(r):
    e=calculate(r); p=project(r,scenario_for(r)); a=assess(specs[r.workload_id],r,portfolio.policy); cols=st.columns(4)
    cols[0].metric("Recurring monthly cost",money(e.recurring_cost)); cols[1].metric("Accepted work",f"{e.accepted:,}",percent(e.acceptance_rate)); cols[2].metric("Included economic value (estimate)",money(e.estimated_benefit)); cols[3].metric("Recorded value / cost",ratio(e.benefit_to_cost))
    backed=money(e.evidence_backed_benefit) if e.evidence_backed_benefit is not None else "Not established"
    st.caption(f"Evidence-backed value: {backed} · Decision evidence: {e.evidence_rating.value} · Current assessment: {a.quadrant} / {a.recommended_action}")
    if p.active:
        pa=assess(specs[r.workload_id],r,portfolio.policy,p)
        st.info(f"Hypothesis active — projected monthly cost {money(p.cost)}, projected value {money(p.benefit)}, value / cost {ratio(p.ratio)}, quadrant {pa.quadrant}. Recorded evidence is unchanged.")

with st.sidebar:
    st.title("AI Value Loop")
    st.caption("CONTOSO · SYNTHETIC REFERENCE APP")
    for v in VIEWS:
        if st.button(v,key="nav-"+v,type="primary" if st.session_state.view==v else "secondary",use_container_width=True): goto(v)
    st.divider()
    st.subheader("Shared portfolio sensitivity")
    st.slider("Cost multiplier (%)",50,150,key="cost_pct",step=5,help="Uniform adjustment to recurring cost, not a forecast of investment impact.")
    st.slider("Value multiplier (%)",50,200,key="benefit_pct",step=5,help="Applied to the included economic value after any workload-specific assumption overrides.")
    st.button("Reset all hypotheses",on_click=reset_scenario,use_container_width=True)
    st.caption("Scenario state is shared across all four views. Source evidence, authorizations and historic reviews are not modified.")
    st.divider()
    st.caption("Source files: data/synthetic/ · Schema 2.0. No Azure credentials or live customer data.")

st.caption("BEYOND AI CONSUMPTION  /  EVIDENCE → DECISION → ACTION → REASSESSMENT")

if st.session_state.view=="Portfolio decision":
    st.title("Where should Contoso put the next $2M?")
    st.write("Compare five investments. Open any workload to see the evidence behind the decision, not just the metrics.")
    mode=st.radio("Evidence snapshot",["Initial review — September 2026","After Support reassessment — latest available"],index=int(st.session_state.followup),horizontal=True,key=f"snapshot-{st.session_state.followup}")
    follow=mode.startswith("After")
    if follow!=st.session_state.followup:
        st.session_state.followup=follow; st.rerun()
    chosen=snapshot(portfolio,follow)
    rows=portfolio_rows(chosen)
    same_period=len({r.period for r in chosen})==1
    a,b,c,d=st.columns(4)
    a.metric("Illustrative investment budget",money(portfolio.policy.investment_budget)); b.metric("AI workloads",len(rows)); c.metric("Recorded monthly cost",money(sum(r["baseline_cost"] for r in rows)) if same_period else "Mixed periods"); d.metric("Scale quadrant",sum(r["quadrant"]=="Scale" for r in rows))
    if not same_period: st.warning("Latest-available review view: only Support has new December evidence; all other workloads remain at September. Do not interpret these mixed-period records as a single monthly total.")
    if any(r["hypothetical"] for r in rows): st.info("Displayed positions are scenario projections. Strong evidence ratings refer to recorded value claims, not proof of the projected values. No scenario can authorize expansion.")
    left,right=st.columns([3,1])
    with left:
        event=st.plotly_chart(quadrant_chart(rows,portfolio.policy),use_container_width=True,key=f"matrix-{follow}",on_select="rerun",selection_mode="points")
        st.caption("Bubble area = displayed recurring cost. Strong is the right-side hurdle; ordinal positions are not probabilities. Unknown evidence or missing ratios are listed below but not plotted. Exact overlaps are not jittered.")
    with right:
        st.subheader("Decision policy")
        st.metric("Economic hurdle",ratio(portfolio.policy.economic_hurdle))
        st.write("**Evidence hurdle:** Strong")
        st.write("The quadrant is not an approval. Controls, dependencies, obligations and marginal returns still matter.")
        st.write("**Inspect a workload**")
        points=event.get("selection",{}).get("points",[]) if event is not None else []
        if points and points[0].get("customdata"):
            wid=points[0]["customdata"][0]
            row=next((r for r in rows if r["workload_id"]==wid),None)
            if row:
                st.write(f"Selected bubble: **{row['name']}**")
                if st.button("Open selected bubble",type="primary",use_container_width=True): goto("Evidence Chain",row["review_id"])
        ids=[r["review_id"] for r in rows]
        selected=st.selectbox("Or choose from portfolio",ids,format_func=lambda i:specs[reviews[i].workload_id].name,key="portfolio-picker")
        if st.button("Explore evidence",use_container_width=True): goto("Evidence Chain",selected)
        if st.button("Explore proposed investment",use_container_width=True): goto("Investment lab",selected)
    st.subheader("Decision summary")
    df=pd.DataFrame([{ "Workload":r["name"],"Review":r["period"],"Current cost":money(r["baseline_cost"]),"Current ratio":ratio(r["baseline_ratio"]),"Displayed ratio":ratio(r["ratio"]),"Evidence":r["rating"],"Quadrant":r["quadrant"],"Action":r["recommendation"]} for r in rows])
    st.dataframe(df,hide_index=True,use_container_width=True)
    st.caption("Investment type can differ from the quadrant: a bounded proof can be appropriate for an otherwise unattractive, uncertain opportunity.")
    with st.expander("Evidence source and model boundary"):
        st.write("Native Microsoft tools can supply execution, evaluation and cost records. The business supplies acceptance, causal and financial evidence. All source records in this app are fictional, explicitly marked synthetic; no Agent 365, Foundry or FinOps live integration is claimed.")

elif st.session_state.view=="Evidence Chain":
    r,s=selection()
    st.title(s.name)
    st.caption(f"Evidence Chain · {r.period} · {s.portfolio} · {s.work_unit}")
    current_metrics(r)
    with st.expander("Workload contract and ownership"):
        st.write(s.purpose); st.write(f"**Accepted work:** {s.acceptance_definition}"); st.write(f"**Quality floor:** {s.quality_floor}"); st.write(f"**System boundary:** {s.system_boundary}"); st.write(display_text(s.decision_context)); st.json(s.owners.model_dump())
    with st.expander("Four inputs — execution, FinOps, operations and business outcomes"):
        econ=calculate(r)
        c1,c2,c3,c4=st.columns(4)
        c1.metric("Provider charges",money(econ.provider_cost)); c2.metric("AI execution cost",money(econ.ai_execution_cost)); c3.metric("Cost / accepted unit",money(econ.cost_per_accepted) if econ.cost_per_accepted is None else f"${econ.cost_per_accepted:,.2f}"); c4.metric("One-time project cost",money(econ.one_time_cost))
        st.caption("Provider and execution cost are nested subsets of total recurring cost, not additional amounts.")
        st.dataframe(pd.DataFrame([{"Cost component":c.label,"Cadence":c.cadence,"USD":money(c.amount),"Allocation":c.allocation} for c in r.costs]),hide_index=True,use_container_width=True)
        st.dataframe(pd.DataFrame([{"Business outcome":o.label,"Baseline":fmt_input(o.baseline,o.unit),"Current":fmt_input(o.current,o.unit),"Unit":o.unit,"Attribution":o.attribution.value} for o in r.outcomes]),hide_index=True,use_container_width=True)
    # Direct links in both directions, plus stage shortcuts. The same review context is retained.
    relevant=[n for n in evidence_chain.nodes.values() if n.review_id==r.review_id]
    stages=["Workload","Execution","Accepted work","Cost","Outcome","Value","Decision","Proposal","Authorized decision","Action","Reassessment"]
    st.subheader("Navigate the Evidence Chain")
    for start in range(0,len(stages),5):
        cols=st.columns(min(5,len(stages)-start))
        for col,stage in zip(cols,stages[start:start+5]):
            options=[n for n in relevant if n.stage==stage]
            if col.button(stage,disabled=not options,key=f"stage-{stage}",use_container_width=True): goto("Evidence Chain",r.review_id,options[0].id)
    node=evidence_chain.nodes[st.session_state.node_id]
    if node.review_id!=r.review_id: node=evidence_chain.nodes[r.review_id+":assessment"]
    options=[n.id for n in relevant]
    chosen=st.selectbox("Jump to any evidence or claim record",options,index=options.index(node.id),format_func=lambda i:f"{evidence_chain.nodes[i].stage} · {evidence_chain.nodes[i].label}",key=f"node-picker-{node.id}")
    if st.button("Open record",key="open-record"): goto("Evidence Chain",node_id=chosen)
    st.divider()
    st.caption(f"{node.stage.upper()}  ·  {node.review_id}")
    st.subheader(node.label)
    obj=r.nodes().get(node.id)
    if isinstance(obj,Benefit):
        result=evaluate_benefit(r,obj)
        projection=evaluate_benefit(r,obj,scenario_for(r).overrides.get(obj.id))
        c1,c2,c3=st.columns(3); c1.metric("Gross claim",money(result.gross)); c2.metric("Adjusted value",money(result.adjusted)); c3.metric("Decision evidence",result.decision_rating.value)
        st.write(f"**Claim:** {obj.nature.value} · **Attribution:** {obj.attribution.value} · **Included:** {'Yes' if obj.included else 'No'}")
        st.write(f"**Value calculation:** {result.formula}"); st.write(f"**Inclusion rationale:** {display_text(obj.inclusion_rationale)}"); st.write(f"**Limitation:** {obj.limitations}")
        st.dataframe(pd.DataFrame([{"Input":ref.label,"Recorded":fmt_input(result.inputs[k],ref.unit),"Hypothesis":fmt_input(projection.inputs[k],ref.unit),"Source":evidence_chain.nodes[ref.source_id].label,"Field":ref.field} for k,ref in obj.inputs.items()]),hide_index=True,use_container_width=True)
        st.write("**Why this rating?** " + " ".join(display_text(reason) for reason in result.rating_reasons))
        if scenario_for(r).overrides.get(obj.id): st.caption(f"Projected adjusted value with input overrides (before global multiplier): {money(projection.adjusted)}. Not new evidence.")
        if st.button("Adjust economic inputs in investment lab"): goto("Investment lab",r.review_id)
    elif isinstance(obj,Outcome):
        c1,c2,c3=st.columns(3); c1.metric("Baseline",fmt_input(obj.baseline,obj.unit)); c2.metric("Observed in synthetic review",fmt_input(obj.current,obj.unit)); c3.metric("Attribution",obj.attribution.value)
        st.write(f"**Unit:** {obj.unit} · **Comparison:** {obj.method}")
    elif isinstance(obj,EvidenceRecord):
        st.write(f"**Source system:** {obj.source_system} · **Rating:** {obj.rating.value}"); st.write(f"**Rating rationale:** {obj.rating_rationale}"); st.write(f"**Owner:** {obj.owner_role}"); st.write(display_text(obj.notes))
        if obj.facts: st.dataframe(pd.DataFrame([{"Fact":k,"Recorded value":v} for k,v in obj.facts.items()]),hide_index=True,use_container_width=True)
    elif isinstance(obj,Execution):
        cols=st.columns(4); cols[0].metric("Attempts",f"{obj.attempts:,}");cols[1].metric("Model calls",f"{obj.model_calls:,}");cols[2].metric("Tokens",f"{obj.tokens:,}");cols[3].metric("Retries",f"{obj.retries:,}")
        st.caption("Aggregate execution batch, not individual traces. Failed attempts and retries are included.")
    elif isinstance(obj,Work):
        st.write(f"**Acceptance definition:** {s.acceptance_definition}"); st.write(f"**Quality floor:** {s.quality_floor}"); st.write(f"Attempted: {obj.attempted:,} · Accepted: {obj.accepted:,} · Human interventions: {obj.human_intervention:,}")
    elif isinstance(obj,CostItem):
        st.metric(f"{obj.cadence.replace('_',' ').title()} cost",money(obj.amount));st.write(obj.allocation)
    elif node.stage=="Decision":
        for reason in node.detail["reasons"]: st.write("• "+display_text(reason))
        st.write(f"**Recommended action:** {node.detail['recommendation']}")
        st.caption("Recorded assessment only. The separate projection banner above does not revise evidence or approve funding.")
    else:
        st.write({k:v for k,v in node.detail.items() if k not in {"id","evidence_ids","synthetic"}})
    with st.expander("Inspect complete record (JSON)"): st.json(node.detail)
    st.divider()
    l,rr=st.columns(2)
    for col,title,edges,reverse in [(l,"← Supporting evidence / upstream",evidence_chain.upstream(node.id),True),(rr,"Downstream implications →",evidence_chain.downstream(node.id),False)]:
        with col:
            st.markdown(f"**{title}**")
            if not edges: st.caption("No direct links in this direction.")
            for i,edge in enumerate(edges):
                linked=evidence_chain.nodes[edge.source if reverse else edge.target]
                st.caption(f"{display_text(edge.relation)} · {linked.stage} · {linked.review_id}")
                if st.button(linked.label,key=f"edge-{node.id}-{reverse}-{i}",use_container_width=True): goto("Evidence Chain",node_id=linked.id)
    st.divider()
    st.subheader("Value composition")
    e=calculate(r)
    st.dataframe(pd.DataFrame([{"Economic value claim":b.label,"Gross":money(x.gross),"Adjusted":money(x.adjusted),"Nature":b.nature.value,"Attribution":b.attribution.value,"Decision rating":x.decision_rating.value,"Included":b.included,"Reason":display_text(b.inclusion_rationale)} for b,x in zip(r.benefits,e.benefits)]),hide_index=True,use_container_width=True)
    st.caption("Only included non-overlapping adjusted value claims contribute to the matrix. Costs include model, runtime, review, maintenance and controls; one-time implementation is separate.")
    if st.button("Open full investment proposal",type="primary"): goto("Investment lab",r.review_id)

elif st.session_state.view=="Investment lab":
    r,s=selection(); o=r.opportunity; e=calculate(r)
    st.title(f"{s.name} — Investment lab")
    st.caption(f"{r.period} · Proposed intervention, not authorization")
    current_metrics(r)
    a,b,c=st.columns(3);a.metric("Proposed funding",money(o.proposed_funding));b.metric("Purpose",o.purpose);c.metric("Validation horizon",f"{o.validation_days} days")
    st.subheader(o.title);st.write(o.expected_outcome)
    l,rr=st.columns(2)
    with l: st.write(f"**Owner:** {o.owner_role}");st.write(f"**Success criteria:** {o.success_criteria}");st.write(f"**Decision gate:** {o.decision_gate}")
    with rr: st.write(f"**Reassessment trigger:** {o.reassessment_trigger}");st.write(f"**Dependency:** {display_text(o.dependency_note)}")
    for claim in o.target_claim_ids:
        if st.button("Inspect: "+evidence_chain.nodes[claim].label,key="proposal-target-"+claim): goto("Evidence Chain",node_id=claim)
    st.divider();st.subheader("Adjust workload-specific assumptions")
    st.write("Change the inputs behind the same included value formulas used by the portfolio. These values are session-only hypotheses; even overriding a measured input does not change the recorded claim, rating or approval.")
    if st.button("Clear this workload's hypotheses"):
        st.session_state.overrides={k:v for k,v in st.session_state.overrides.items() if k!=r.review_id};st.session_state.revision+=1;st.rerun()
    base_overrides=st.session_state.overrides.get(r.review_id,{})
    with st.form(key=f"assumptions-{r.review_id}-{st.session_state.revision}"):
        changes={}
        for claim in r.benefits:
            if not claim.included: continue
            st.markdown(f"**{claim.label}**")
            st.caption(evaluate_benefit(r,claim).formula)
            changes[claim.id]={}
            for k,ref in claim.inputs.items():
                baseline=resolve_input(r,ref); current=base_overrides.get(claim.id,{}).get(k,baseline)
                mn=-1.0 if k=="uplift" else None if k=="time_saved" else 0.0
                mx=1.0 if ref.unit=="fraction" else None
                value=st.number_input(f"{ref.label} ({ref.unit}) — recorded {fmt_input(baseline,ref.unit)}",value=float(current),min_value=mn,max_value=mx,step=.01 if ref.unit=="fraction" else 1.0,key=f"input-{claim.id}-{k}-{st.session_state.revision}")
                changes[claim.id][k]=value
        if st.form_submit_button("Apply hypotheses to workload and portfolio",type="primary"):
            try:
                project(r,Scenario(st.session_state.cost_pct/100,st.session_state.benefit_pct/100,changes))
            except ValueError as exc: st.error(display_text(str(exc)))
            else:
                st.session_state.overrides={**st.session_state.overrides,r.review_id:changes}; st.rerun()
    if st.button("Return to portfolio with hypotheses",use_container_width=True): goto("Portfolio decision")
    if r.workload_id=="sales":
        st.divider();st.subheader("Optional annual commercial hypothesis")
        st.caption("Separate first-year model; it does not modify monthly workload economics or predict uplift from spending.")
        l,rr=st.columns(2)
        with l:
            opp=st.number_input("Annual eligible opportunities",min_value=0,value=5000,step=500); uplift=st.slider("Hypothesized uplift (percentage points)",0.0,5.0,2.0,.25); acv=st.number_input("Annual contract value (USD)",min_value=0,value=20000,step=1000); margin=st.slider("Contribution margin (%)",0,100,60)
        with rr:
            recog=st.slider("First-year revenue recognition (%)",0,100,50); inv=st.number_input("Additional implementation investment (USD)",min_value=0,value=int(o.proposed_funding),step=25000); cost=st.number_input("Additional annual operating cost (USD)",min_value=0,value=100000,step=10000)
        h=SalesHypothesis(opp,uplift/100,acv,margin/100,recog/100,inv,cost).evaluate()
        a,b,c,d=st.columns(4);a.metric("Potential additional ARR",money(h["potential_arr"]));b.metric("Projected first-year contribution",money(h["first_year_contribution"]));c.metric("Additional first-year cost",money(h["additional_cost"]));d.metric("Projected net value",money(h["net_benefit"]))
        st.write(f"Projected first-year value / cost: **{ratio(h['benefit_to_cost'])}** · Break-even uplift: **{percent(h['break_even_uplift'])}**. A controlled pilot must establish whether the uplift is achievable.")

else:
    st.title("Decision, action and reassessment")
    st.write("Separate proposed funding, recorded authority, implementation spending and new evidence.")
    baseline=snapshot(portfolio,False)
    proposals=sum(r.opportunity.proposed_funding for r in baseline)
    authorized=sum(r.decision.authorized_funding for r in baseline if r.decision and r.decision.status=="Authorized")
    a,b,c,d=st.columns(4);a.metric("Initial budget",money(portfolio.policy.investment_budget));b.metric("Proposed",money(proposals));c.metric("Unallocated if all proposed",money(portfolio.policy.investment_budget-proposals));d.metric("Recorded authorization",money(authorized))
    st.caption("Initial September funding register only; proposals are not commitments. No funding optimization or automatic approval. Recorded authorization is fictional.")
    st.dataframe(pd.DataFrame([{"Workload":specs[r.workload_id].name,"Proposal":r.opportunity.title,"Purpose":r.opportunity.purpose,"Proposed":money(r.opportunity.proposed_funding),"Status":r.decision.status if r.decision else "Not authorized","Authorized":money(r.decision.authorized_funding) if r.decision else "—","Owner":r.opportunity.owner_role,"Review days":r.opportunity.validation_days} for r in baseline]),hide_index=True,use_container_width=True)
    st.divider(); st.subheader("Flagship: Support Agent review cycle")
    old=reviews["support:2026-09"];new=reviews["support:2026-12"];e0=calculate(old);e1=calculate(new);a0=assess(specs["support"],old,portfolio.policy);a1=assess(specs["support"],new,portfolio.policy)
    cols=st.columns(2)
    for col,r,e,a in [(cols[0],old,e0,a0),(cols[1],new,e1,a1)]:
        with col:
            st.markdown(f"### {r.period} — {a.quadrant}")
            st.metric("Recurring value / cost",ratio(e.benefit_to_cost)); st.write(f"Cost **{money(e.recurring_cost)}** · Recorded value **{money(e.estimated_benefit)}** · Acceptance **{percent(e.acceptance_rate)}** · Cost / accepted case **${e.cost_per_accepted:.2f}**")
            st.write(f"Evidence: **{e.evidence_rating.value}** · Recommendation: **{a.recommended_action}**")
            if st.button("Inspect review evidence",key=f"review-evidence-{r.review_id}"): goto("Evidence Chain",r.review_id)
    st.write(f"**Original authorization:** {money(old.decision.authorized_funding)} for optimization only. **Fictional implementation expense:** {money(new.reassessment.actual_one_time_cost)}. **Review:** {new.reassessment.criteria_result}")
    st.write(new.reassessment.result)
    st.caption("The December monthly ratio excludes one-time expense and is not project ROI or proof of future marginal returns. The previous action and subsequent evidence remain independently recorded. Other workloads have no December review.")
    if st.button("Inspect reassessment and prior action lineage"): goto("Evidence Chain",node_id=new.reassessment.id)
    if st.button("Show new evidence in portfolio",type="primary"):
        st.session_state.followup=True;goto("Portfolio decision",new.review_id)
    if st.button("Return to original portfolio"):
        st.session_state.followup=False;goto("Portfolio decision",old.review_id)
