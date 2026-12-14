"""Validate or export the same model used by the app, without launching Streamlit."""
from __future__ import annotations
import argparse
import csv
import json
from pathlib import Path
from .repository import load_portfolio
from .economics import calculate
from .decisions import assess
from .lineage import EvidenceChain
from .contracts import Portfolio


def main():
    ap=argparse.ArgumentParser(description="AI Value Loop")
    ap.add_argument("command",choices=["validate","export"])
    ap.add_argument("--data",type=Path,default=Path("data/synthetic"))
    ap.add_argument("--out",type=Path,default=Path("exports"))
    args=ap.parse_args()
    p=load_portfolio(args.data);chain=EvidenceChain(p);specs={s.workload_id:s for s in p.specs}
    rows=[];benefits=[]
    for r in p.reviews:
        e=calculate(r);a=assess(specs[r.workload_id],r,p.policy)
        rows.append(dict(WorkloadId=r.workload_id,WorkloadName=specs[r.workload_id].name,Period=r.period,ReviewId=r.review_id,RecurringCost=e.recurring_cost,OneTimeCost=e.one_time_cost,Attempted=e.attempted,Accepted=e.accepted,AcceptanceRate=e.acceptance_rate,CostPerAccepted=e.cost_per_accepted,EstimatedBenefit=e.estimated_benefit,EvidenceBackedBenefit=e.evidence_backed_benefit,ValueToCost=e.benefit_to_cost,EvidenceRating=e.evidence_rating.value,Quadrant=a.quadrant,RecommendedAction=a.recommended_action,ProposedFunding=r.opportunity.proposed_funding,AuthorizedFunding=r.decision.authorized_funding if r.decision else 0,Synthetic=True))
        for b,x in zip(r.benefits,e.benefits):
            benefits.append(dict(ReviewId=r.review_id,BenefitId=b.id,Claim=b.label,Nature=b.nature.value,Attribution=b.attribution.value,Rating=x.decision_rating.value,Gross=x.gross,Adjusted=x.adjusted,Included=b.included,InclusionRationale=b.inclusion_rationale,Formula=x.formula,Inputs=json.dumps(x.inputs),Synthetic=True))
    if args.command=="validate":
        print(f"PASS: {len(p.specs)} workloads, {len(p.reviews)} reviews, {len(chain.nodes)} evidence/claim nodes, {len(chain.edges)} typed Evidence Chain links.")
        for row in rows:
            value = f"${row['EstimatedBenefit']:9,.0f}" if row['EstimatedBenefit'] is not None else " Not established"
            ratio = f"{row['ValueToCost']:.3f}x" if row['ValueToCost'] is not None else "Not established"
            print(f"{row['ReviewId']:20} ${row['RecurringCost']:9,.0f} cost  {value} value  {ratio}  {row['EvidenceRating']:7}  {row['Quadrant']:11} / {row['RecommendedAction']}")
    else:
        args.out.mkdir(parents=True,exist_ok=True)
        def write_csv(name,data):
            with (args.out/name).open("w",newline="",encoding="utf-8-sig") as f:
                w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
        write_csv("reviews.csv",rows);write_csv("benefits.csv",benefits)
        write_csv("nodes.csv",[dict(NodeId=n.id,ReviewId=n.review_id,Stage=n.stage,Label=n.label,Detail=json.dumps(n.detail,ensure_ascii=False)) for n in chain.nodes.values()])
        write_csv("links.csv",[dict(SourceId=x.source,TargetId=x.target,Relation=x.relation) for x in chain.edges])
        (args.out/"portfolio-schema.json").write_text(json.dumps(Portfolio.model_json_schema(),indent=2),encoding="utf-8")
        print(f"Wrote five exports to {args.out}")

if __name__=="__main__": main()
