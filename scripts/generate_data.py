"""Create deterministic, entirely fictional Contoso evidence fixtures.
Run only to regenerate the starter data; this overwrites the synthetic JSON files.
No customer data or actual platform telemetry is used.
"""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "data" / "synthetic"
ROOT.mkdir(parents=True, exist_ok=True)
S, P, W, U = "Strong", "Partial", "Weak", "Unknown"
I, A, AS, UN = "Incremental", "Attributed", "Associated", "Unknown"

SPECS = [
    dict(workload_id="support", name="Customer Support Agent", portfolio="Customer service", purpose="Resolve routine cases and reduce avoidable service expenditure.", work_unit="customer case", acceptance_definition="Case correctly resolved within service standard, without human escalation or reopening during the observation window.", quality_floor="At least 98% correctness in audited accepted cases; seven-day reopening check.", system_boundary="Models, retrieval, runtime, case workflow, human review, engineering maintenance and controls; separately tracked implementation costs.", decision_context="Established workload with questionable current economics; optimize before expansion."),
    dict(workload_id="coding", name="AI Coding Agent", portfolio="Product development", purpose="Deliver accepted engineering work and usable developer capacity.", work_unit="engineering task", acceptance_definition="Required tests pass, review accepts the change, and no critical regression is detected.", quality_floor="Required tests and review pass; monitor rework and change failure rate.", system_boundary="Coding models, CI runtime, repository integration, review effort, maintenance and controls.", decision_context="Promising productivity economics but incomplete proof of realized benefit."),
    dict(workload_id="sales", name="Sales Assistant", portfolio="Commercial", purpose="Qualify leads and improve conversion without degrading lead quality.", work_unit="sales qualification task", acceptance_definition="Correct qualification accepted by the responsible sales representative.", quality_floor="At least 95% qualification accuracy in the audited sample; no privacy violations.", system_boundary="Model, CRM integration, runtime, human review, engineering and controls.", decision_context="Commercial hypothesis with weak causal evidence; bounded proof, not automatic scale."),
    dict(workload_id="operations", name="Operations Agent", portfolio="Operations", purpose="Resolve incidents within SLA and reduce external vendor and overtime expenditure.", work_unit="operational incident", acceptance_definition="Incident resolved correctly within SLA and change-control requirements.", quality_floor="SLA compliance at least 98%; no unauthorized changes.", system_boundary="Models, incident tooling, runtime, human review, maintenance, controls and fallback operations.", decision_context="Attractive observed economics but continuity readiness blocks expansion."),
    dict(workload_id="knowledge", name="Enterprise Knowledge Assistant", portfolio="Customer service", purpose="Provide timely grounded policy answers; maintain the required knowledge service.", mandatory=True, work_unit="user question", acceptance_definition="Correct grounded answer relevant to the question, accepted under the review protocol.", quality_floor="At least 95% grounded correctness on audited questions; accessible manual policy lookup fallback.", system_boundary="Model, retrieval, indexed documents, runtime, human review, maintenance and controls.", decision_context="Fictional policy requires access to knowledge, not use of AI itself. Sustain required service and evaluate alternatives; weak financial economics do not automatically justify retirement.")
]
for spec in SPECS:
    spec["owners"] = {"business": spec["name"] + " Business Lead", "evidence": "Evidence Steward", "technical": "AI Engineering Lead", "control": "Risk and Controls Lead", "decision_authority": "Contoso Investment Council"}
    spec["required_gates"] = ["Quality and safety", "Continuity and fallback"]

class Builder:
    def __init__(self, workload, period, attempted, accepted, human, tokens, calls, retries, costs, *, continuity="Pass", tested=True, one_time=0):
        self.rid = f"{workload}:{period}"
        self.workload = workload
        self.r = dict(review_id=self.rid, workload_id=workload, period=period, currency="USD", synthetic=True, evidence=[], executions=[], work=[], costs=[], outcomes=[], benefits=[], gates=[], dependencies=[])
        t = self.evidence("trace", "Execution", "Foundry/application tracing (simulated)", "Monthly execution batch", S, "Complete synthetic attempt-level aggregate, reconciled to work count.", dict(attempts=attempted, model_calls=calls, tokens=tokens, retries=retries), "Includes unsuccessful attempts and retries; no individual trace records.")
        e = self.id("execution")
        self.r["executions"].append(dict(id=e, label="Monthly execution batch", attempts=attempted, model_calls=calls, tokens=tokens, retries=retries, evidence_ids=[t]))
        w = self.evidence("work", "Accepted work", "Business workflow / evaluation (simulated)", "Acceptance audit", S, "Synthetic business acceptance audit reconciles attempted and accepted populations.", dict(attempted=attempted, accepted=accepted, human_intervention=human), "Human interventions may overlap rejected work; not a distinct partition.")
        self.work = self.id("work-batch")
        self.r["work"].append(dict(id=self.work, attempted=attempted, accepted=accepted, human_intervention=human, execution_ids=[e], evidence_ids=[w]))
        for cat, label, amount in zip(["model","infrastructure","human_review","engineering","controls"], ["Model provider charges","Allocated runtime and data","Human review and recovery","Engineering and maintenance","Operational controls"], costs):
            f = self.evidence("cost-"+cat, "Cost", "FinOps / finance (simulated)", label+" reconciliation", S, "Synthetic reconciled expense and allocation record.", dict(amount=amount), "Monthly attributable recurring AI workload delivery cost; categories are mutually exclusive. Human review is AI-specific review effort, separate from the business-as-usual expense pools used for avoided-cost benefits.")
            self.r["costs"].append(dict(id=self.id("cost-item-"+cat), label=label, category=cat, amount=amount, cadence="recurring", allocation="Direct model charges" if cat=="model" else "Documented fictional workload allocation; no overlap with other cost items", evidence_ids=[f], execution_ids=[e] if cat in {"model","infrastructure"} else []))
        if one_time:
            f = self.evidence("implementation-cost", "Cost", "Finance (simulated)", "Optimization project closeout", S, "Synthetic expense ledger reconciles actual project spend.", dict(amount=one_time), "One-time expense; excluded from monthly recurring ratio; included in investment review.")
            self.r["costs"].append(dict(id=self.id("cost-item-implementation"), label="Optimization implementation", category="implementation", amount=one_time, cadence="one_time", allocation="Direct project cost", evidence_ids=[f], execution_ids=[]))
        q = self.evidence("quality", "Control", "Evaluation and controls (simulated)", "Quality and safety review", S, "Synthetic documented quality review; required quality floor met.", {}, "No actual evaluation run or security approval.")
        f = self.evidence("fallback", "Dependency", "Continuity register (simulated)", "Fallback exercise record", S if tested else U, "Fallback exercise documented in this fictional scenario." if tested else "No peak-load fallback exercise available.", {}, "Test scope: service restoration and human handoff." if tested else "Missing exercise is an explicit gap.")
        self.r["gates"] = [dict(id=self.id("gate-quality"),name="Quality and safety",result="Pass",evidence_ids=[q],condition="Maintain required acceptance and quality floors."),dict(id=self.id("gate-continuity"),name="Continuity and fallback",result=continuity,evidence_ids=[f],condition="Complete peak-load fallback drill before expanding." if not tested else "Fallback tested; repeat after material model or workflow change.")]
        self.r["dependencies"] = [dict(id=self.id("dependency"),description="Model and business workflow availability", exposure="Service interruption and human recovery capacity", tolerance="Human handoff within agreed service SLA", fallback="Route to staffed manual workflow",last_tested=period+"-15" if tested else None,evidence_ids=[f],related_workload_ids=["knowledge"] if workload=="support" else ["support"] if workload=="knowledge" else [])]
    def id(self,s): return f"{self.rid}:{s}"
    def evidence(self,key,kind,system,record,rating,rationale,facts=None,notes="Fictional example; not actual source-system evidence."):
        i=self.id("ev-"+key)
        self.r["evidence"].append(dict(id=i,kind=kind,source_system=system,source_record=record,owner_role="Evidence Steward / source owner",rating=rating,rating_rationale=rationale,facts=facts or {},notes=notes,synthetic=True))
        return i
    def outcome(self,key,label,base,current,unit,direction,attr,method,measurement=S,causal=S,notes="Comparable workload population; synthetic measurements."):
        m=self.evidence(key+"-measure","Outcome measurement","Business system (simulated)",label+" comparison",measurement,"Documented synthetic measurement and denominator." if measurement==S else "Limited synthetic comparison coverage.",dict(baseline=base,current=current),notes)
        a=self.evidence(key+"-attribute","Attribution","Business evaluation (simulated)",method,causal,"Synthetic comparison supports causal attribution." if causal==S else "Comparison is incomplete or susceptible to confounding.",{},"No real experiment was run. This record describes the fictional evidence condition.")
        i=self.id("out-"+key)
        self.r["outcomes"].append(dict(id=i,label=label,baseline=base,current=current,unit=unit,direction=direction,method=method,attribution=attr,work_ids=[self.work],measurement_evidence_ids=[m],attribution_evidence_ids=[a]))
        return i
    def ref(self,source,field,label,unit): return dict(source_id=source,field=field,label=label,unit=unit)
    def input_record(self,key,facts,rating,rationale,notes="Explicit synthetic business input; not a real customer measurement."):
        return self.evidence(key,"Economic input","Finance / operations (simulated)",key.replace("-"," ").title(),rating,rationale,facts,notes)
    def benefit(self,key,label,kind,nature,attr,formula,inputs,outcomes,evidence,included,group,rationale,limitations):
        i=self.id("benefit-"+key)
        self.r["benefits"].append(dict(id=i,label=label,kind=kind,nature=nature,attribution=attr,formula=formula,inputs=inputs,outcome_ids=outcomes,evidence_ids=evidence,included=included,overlap_group=group,inclusion_rationale=rationale,limitations=limitations))
        return i
    def capacity(self,key,label,outcome,volume,unit,rate,realization,*,included,group,attr=AS,rating=P,rationale):
        f=self.input_record(key+"-inputs",dict(eligible_volume=volume,hourly_rate=rate,realization=realization),rating,"Fictional eligible population and finance rate; usable capacity fraction is a scenario assumption.")
        return self.benefit(key,label,"capacity","Potential",attr,"time_capacity",dict(volume=self.ref(f,"eligible_volume","Eligible work population","work units"),time_saved=self.ref(outcome,"improvement","Time reduction per eligible unit",unit),hourly_rate=self.ref(f,"hourly_rate","Loaded labor rate","USD/hour"),realization=self.ref(f,"realization","Usable capacity fraction","fraction")),[outcome],[f],included,group,rationale,"Recovered capacity is not realized cash savings; elapsed cycle time is not labor time.")
    def avoided(self,key,label,outcome,*,included,group,attr=I,nature="Realized",rating=S,rationale):
        f=self.evidence(key+"-finance","Monetization","Finance ledger (simulated)",label+" substantiation",rating,"Fictional comparable expense ledger and attribution review." if rating==S else "Forecast or incomplete expense substantiation.",{},"The avoided expense is fictional; not an actual invoice or customer result.")
        return self.benefit(key,label,"avoided_cost",nature,attr,"avoided_cost",dict(baseline_spend=self.ref(outcome,"baseline","Comparable baseline expense","USD"),current_spend=self.ref(outcome,"current","Current expense","USD")),[outcome],[f],included,group,rationale,"Comparable period and scope required; do not count expense also represented by capacity estimates.")
    def proposal(self,title,purpose,funding,claims,owner,days,criteria,gate,expected,trigger,dependency="None identified in this synthetic review."):
        self.r["opportunity"]=dict(id=self.id("proposal"),title=title,purpose=purpose,proposed_funding=funding,target_claim_ids=claims,owner_role=owner,validation_days=days,success_criteria=criteria,decision_gate=gate,expected_outcome=expected,reassessment_trigger=trigger,dependency_note=dependency)
        return self.r["opportunity"]["id"]


def support(followup=False):
    b=Builder("support","2026-12" if followup else "2026-09",50000,40000 if followup else 38000,9000 if followup else 11000,110_000_000 if followup else 145_000_000,65000 if followup else 80000,5000 if followup else 10000,[28000,12000,18000,9000,3000] if followup else [35000,15000,20000,8000,2000],one_time=240000 if followup else 0)
    aht=b.outcome("handling-time","Active human handling time",12,8 if followup else 9,"minutes","decrease",A,"Matched comparison of routine case handling")
    esc=b.outcome("escalation","Escalation rate",.18,.12 if followup else .14,"fraction","decrease",A,"Matched case cohorts")
    conv=b.outcome("conversion","Eligible service-to-sales conversion",.11,.132 if followup else .13,"fraction","increase",I,"Synthetic controlled experiment",notes="Comparable eligible service-to-sales cohort; margin tracked separately.")
    contractor=b.outcome("contractor-spend","Comparable monthly contractor expenditure",120000,42000 if followup else 60000,"USD","decrease",I,"Staggered rollout with matched demand and staffing counterfactual",notes="Synthetic baseline is equivalent-volume counterfactual, current is invoiced expense; finance excludes internal payroll and AI delivery expense (including AI-specific human review).")
    # Capacity gross is reconstructed from the eligible 38/40k accepted cases, not old unexplained $150k.
    b.capacity("capacity","Released support capacity",aht,40000 if followup else 38000,"minutes",60,.5,included=False,group="support-labor",attr=A,rationale="Excluded: overlaps with contractor avoidance pathway; not separately realized.")
    avoided=b.avoided("contractor","Avoided contractor expenditure",contractor,included=True,group="support-labor",rationale="Independent external contractor expense; excludes sales contribution.")
    rev=b.input_record("recognized-revenue",dict(revenue=100000 if followup else 90000,margin=.6),S,"Synthetic finance reconciliation of experimentally attributed recognized revenue and contribution margin.","Margin is a fictional approved finance input net of non-AI variable selling costs; not an arbitrary haircut. No actual invoices.")
    contribution=b.benefit("contribution","Incremental sales contribution","revenue_contribution","Realized",I,"revenue_contribution",dict(revenue=b.ref(rev,"revenue","Incremental recognized revenue","USD"),margin=b.ref(rev,"margin","Finance contribution margin","fraction")),[conv],[rev],True,"support-commercial","Separate commercial outcome; finance assumes no overlap with contractor expense or AI costs.","Recognized revenue and margin are synthetic financial evidence; future marginal economics remain unproven.")
    if not followup:
        pid=b.proposal("Optimize support resolution and routing","Optimize",300000,[esc,avoided,contribution],"Support Operations Lead",90,"Reduce recurring cost per accepted case by at least 10% while maintaining quality floor; verify actual contractor and sales contribution evidence.","Review updated recurring economics, controls and project payback before expansion.","Lower cost per accepted case and reduced external expense.","90-day review or material cost/quality drift.","Knowledge self-service may reduce support demand; reassess volume before scaling.")
        d=b.evidence("decision-minutes","Decision authority","Investment register (simulated)","September investment council decision",S,"Fictional recorded authorization by named decision authority.",{},"Authorizes optimization only, not scale; no real funds committed.")
        b.r["decision"]=dict(id=b.id("decision-record"),action="Optimize",status="Authorized",authorized_funding=300000,authority="Contoso Investment Council",rationale="Current recurring economics are below illustrative hurdle; authorize bounded optimization.",restrictions="No scale authorization; $300K ceiling; maintain service quality.",evidence_ids=[d],opportunity_id=pid)
        b.r["action"]=dict(id=b.id("action"),decision_id=b.id("decision-record"),owner_role="Support Operations Lead",status="Planned",intervention="Route routine cases efficiently, reduce retries and improve handoff",incurred_one_time_cost=0,evidence_ids=[d])
    else:
        b.proposal("Evaluate limited expansion tranche","Scale",300000,[avoided,contribution],"Support Operations Lead",90,"Validate incremental demand, marginal cost, continuity and first-year contribution before funding.","Contoso Investment Council must authorize any expansion; no approval recorded.","Potential additional resolved cases and value under validated marginal economics.","New demand forecast or material change in unit economics.","Knowledge Agent may substitute for support demand.")
        rr=b.evidence("reassessment","Reassessment","Investment review (simulated)","90-day optimization review",S,"Fictional follow-up evidence reconciles actual recurring costs, work and one-time project closeout.",{},"Not a prediction or live customer result; baseline and follow-up are independent synthetic review snapshots.")
        b.r["reassessment"]=dict(id=b.id("reassessment"),previous_review_id="support:2026-09",action_id="support:2026-09:action",trigger="90-day review of authorized optimization",result="Lower recurring cost, higher acceptance, stronger recurring financial results. Candidate for bounded expansion, not approval.",action_status="Completed",actual_one_time_cost=240000,criteria_result="Cost per accepted case declined from $2.11 to $1.75 (16.9%); quality gate passes in fictional review.",evidence_ids=[rr,b.id("ev-implementation-cost"),b.id("ev-quality")])
    return b.r


def coding():
    b=Builder("coding","2026-09",1200,900,300,36_000_000,7200,800,[16000,9000,11000,7000,2000])
    cycle=b.outcome("cycle","Elapsed engineering cycle time",16,12,"hours","decrease",A,"Matched task comparison",causal=P,notes="Elapsed time is not saved labor; separate active-effort sample below.")
    active=b.outcome("active","Active engineering effort on matched tasks",10,6,"hours","decrease",A,"Matched time study",measurement=P,causal=P,notes="450 comparable accepted tasks; sample is incomplete and not proof of redeployment.")
    b.outcome("rework","Rework rate",.20,.15,"fraction","decrease",AS,"Before/after comparison",causal=W)
    b.outcome("throughput","Deployments per month",80,96,"count","increase",AS,"Before/after comparison",causal=W)
    c=b.capacity("capacity","Usable engineering capacity hypothesis",active,450,"hours",100,.5,included=True,group="developer-capacity",attr=A,rationale="Primary economic pathway; gross $180K, explicit 50% usable-capacity assumption; exclude other capacity proxies.")
    rework=b.outcome("active-rework","Active rework effort in matched tasks",3,2,"hours","decrease",AS,"Limited active-effort sample",measurement=P,causal=W)
    b.capacity("rework","Alternative avoided rework capacity",rework,200,"hours",100,.5,included=False,group="developer-capacity",rationale="Excluded: active engineering effort already includes rework; not a separately additive benefit.")
    b.proposal("Validate developer productivity","Prove",400000,[active,c],"Developer Productivity Research Lead",120,"Controlled pilot demonstrates at least 10% improvement in accepted engineering output without rework or change-failure regression; track productive redeployment.","Validate realization and incremental delivery economics before scale.","Evidence of productive use of released engineering time.","120-day evidence review or engineering quality regression.")
    return b.r


def sales():
    b=Builder("sales","2026-09",10000,8000,2000,48_000_000,17000,1800,[18000,9000,14000,5000,2000])
    time=b.outcome("qualification","Lead qualification time",30,20,"minutes","decrease",AS,"Before/after sales cohort",causal=W)
    b.outcome("qualified-rate","Qualified lead rate",.40,.45,"fraction","increase",AS,"Before/after sales cohort",causal=W)
    conv=b.outcome("conversion","Sales conversion rate",.20,.22,"fraction","increase",AS,"Uncontrolled pre/post comparison",causal=W,notes="Observed change is not proof that AI caused it; treated as an uplift hypothesis.")
    b.capacity("capacity","Sales capacity opportunity",time,8000,"minutes",60,.6,included=False,group="sales-commercial",rationale="Excluded to avoid adding capacity to revenue produced by the same sales effort.")
    f=b.input_record("sales-commercial-assumptions",dict(volume=1000,contract_value=4500,margin=.6,recognition=1),W,"Illustrative monthly eligible opportunities, contract economics and timing; no controlled validation.")
    c=b.benefit("revenue","Potential incremental contribution","revenue_contribution","Potential",AS,"conversion_contribution",dict(volume=b.ref(f,"volume","Eligible opportunities in review month","opportunities"),uplift=b.ref(conv,"improvement","Hypothesized conversion uplift","fraction"),contract_value=b.ref(f,"contract_value","Contract revenue basis","USD/opportunity"),margin=b.ref(f,"margin","Contribution margin assumption","fraction"),recognition=b.ref(f,"recognition","Recognition fraction in matching period","fraction")),[conv],[f],True,"sales-commercial","Use commercial benefit pathway; do not add capacity estimate.","No incremental causal proof; observed uplift is only a hypothesis; not ARR or realized revenue.")
    b.proposal("Establish sales impact through a controlled pilot","Prove",500000,[conv,c],"Sales Operations Experiment Lead",120,"Pre-register controlled sales pilot; demonstrate attributable conversion uplift, maintained qualification accuracy and finance-supported contribution.","Approve expansion only on credible marginal economics and controls.","Learn whether AI-assisted qualification produces incremental commercial outcomes.","120-day pilot review or material CRM data-quality issue.")
    return b.r


def operations():
    b=Builder("operations","2026-09",2000,1800,200,22_000_000,5500,400,[10000,7000,8000,3000,2000],continuity="Conditional",tested=False)
    b.outcome("resolution","Incident resolution time",45,30,"minutes","decrease",A,"Matched incident cohorts")
    b.outcome("sla","SLA compliance",.96,.99,"fraction","increase",A,"Matched incident cohorts")
    b.outcome("intervention","Human intervention rate",.20,.10,"fraction","decrease",A,"Matched incident cohorts")
    vendor=b.outcome("vendor-cost","Comparable external vendor expense",60000,30000,"USD","decrease",I,"Controlled rollout with equivalent incident mix")
    overtime=b.outcome("overtime","Comparable payroll overtime expense",26000,8000,"USD","decrease",I,"Controlled rollout with payroll reconciliation",notes="Overtime ledger covers non-AI business-as-usual incident staffing; excludes vendor invoices and AI delivery cost.")
    v=b.avoided("vendor","Avoided external vendor expense",vendor,included=True,group="external-vendor",rationale="Verified fictional vendor expense reduction.")
    o=b.avoided("overtime","Avoided internal overtime expense",overtime,included=True,group="internal-overtime",rationale="Separate payroll cost pool, excludes vendor invoices and normal capacity.")
    b.proposal("Validate continuity and optimize incident automation","Optimize",300000,[v,o],"Operations Incident Response Lead",90,"Complete peak-load fallback drill, maintain SLA and quality, verify marginal incident economics.","No expansion until continuity gate passes and authority approves funding.","More economical and resilient incident resolution.","Fallback exercise or material SLA decline.")
    return b.r


def knowledge():
    b=Builder("knowledge","2026-09",20000,15000,4000,70_000_000,24000,2500,[20000,15000,12000,10000,3000])
    b.outcome("completion","Task completion rate",.62,.74,"fraction","increase",A,"Matched question cohorts",causal=P)
    t=b.outcome("time","Active user time to answer",10,6,"minutes","decrease",AS,"Before/after time sample",causal=P)
    esc=b.outcome("escalation","Support escalation rate",.22,.16,"fraction","decrease",A,"Matched comparison",causal=P)
    c=b.capacity("productivity","Usable knowledge capacity hypothesis",t,15000,"minutes",80,.5,included=True,group="knowledge-service",rationale="Explicit time × eligible population × loaded rate × usable capacity assumption.")
    b.proposal("Validate self-service and protect required knowledge access","Prove",200000,[esc,c],"Knowledge Management Product Lead",90,"Measure unique support requests per eligible user and maintain grounded correctness; validate actual capacity redeployment and substitution with support workload.","Maintain required policy access; compare AI and manual alternatives before further funding.","Evidence of usable capacity and reduced support demand.","90-day review or knowledge quality / access deterioration.","Reduced demand may lower marginal opportunity for Support Agent; do not add shared benefits without allocation.")
    return b.r


def write(path, obj):
    p=ROOT/path; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")

def main():
    specs=[]; reviews=[]
    for s in SPECS:
        name=f"{s['workload_id']}/spec.json"; write(name,s); specs.append(name)
    for r in [support(),coding(),sales(),operations(),knowledge(),support(True)]:
        name=f"{r['workload_id']}/review-{r['period']}.json"; write(name,r); reviews.append(name)
    write("portfolio.json",dict(schema_version="2.0",policy=dict(economic_hurdle=1.5,evidence_hurdle="Strong",investment_budget=2000000),specs=specs,reviews=reviews))
    print(f"Wrote {len(specs)} specifications and {len(reviews)} reviews to {ROOT}")

if __name__ == "__main__": main()
