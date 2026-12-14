"""Generate internal synthetic Cowork evidence, not Microsoft export files."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "data" / "synthetic" / "cowork"
AUTHORITY = "Fictional Contoso Investment Council"
GATES = ["Deliverable quality", "Data handling and human fallback"]
BOUNDARY = (
    "Monthly incremental cash expense versus the existing manual workflow: allocated billed "
    "credits and new non-labor operating expenditure. Existing licenses and payroll excluded; "
    "human effort is netted in returned hours. One-time intervention costs are separate."
)
PERIOD = "2026-09"
FOLLOWUP = "2026-10"


def spec(workload, name, function, unit, acceptance):
    return dict(
        profile="cowork", workload_id=workload, name=name, portfolio="Contoso Cowork pilot",
        business_function_id=function, use_case_id=workload, cohort_id=f"{function}-pilot",
        purpose=f"Measure delegated preparation of {unit}s in a bounded pilot.",
        owners=dict(business=f"{function.title()} pilot owner", evidence="Pilot evidence steward",
                    technical="Workplace AI lead", control="Risk and controls lead", decision_authority=AUTHORITY),
        work_unit=unit, acceptance_definition=acceptance, quality_floor="Business owner rubric passed.",
        system_boundary=BOUNDARY, required_gates=GATES, decision_context="Fictional pilot economics and quality.",
    )


def review(workload, period, *, attempts, accepted, credits, credit_charge, other_spend,
           manual_hours, assisted_components, intervention, expense_comparison=None,
           residual=0, product_estimate=None, followup=False):
    rid = f"{workload}:{period}"

    def key(suffix):
        return f"{rid}:{suffix}"

    evidence = []

    def source(suffix, kind, system, facts=None, *, notes="Internal normalized synthetic evidence."):
        i = key(suffix)
        evidence.append(dict(id=i, kind=kind, source_system=system, source_record=i,
                             owner_role="Fictional Contoso evidence steward", rating="Strong",
                             rating_rationale="Reconciled within the fictional pilot and reporting scope.",
                             facts=facts or {}, notes=notes))
        return i

    def coverage(population, covered, eligible, reason=None):
        return dict(population=population, covered=covered, eligible=eligible, gap_reason=reason)

    def item(suffix, category, label, amount, evidence_id, cadence="recurring"):
        return dict(id=key(suffix), category=category, label=label, amount=amount, cadence=cadence,
                    allocation="Recorded amount for this cohort and reporting period.", evidence_ids=[evidence_id])

    def ref(source_id, field, label, unit):
        return dict(source_id=source_id, field=field, label=label, unit=unit)

    work_id = key("deliverables")
    acceptance = source("acceptance-audit", "Acceptance audit", "Pilot deliverable register",
                        dict(attempted=attempts, accepted=accepted),
                        notes="Accepted only after owner rubric and sign-off; rejected and abandoned attempts remain in the denominator.")
    usage = source("credit-usage", "Credit usage", "Synthetic aggregate usage and allocation register",
                   dict(total_credits=credits + residual, allocated_credits=credits, unallocated_credits=residual),
                   notes="Period-level usage includes retries and failed attempts. No task or session correlation.")
    billing = source("credit-billing", "Credit billing", "Synthetic billing reconciliation",
                     dict(amount=credit_charge), notes="Fictional billed expense allocated to the cohort, not a usage-export currency field.")
    other = source("other-spend", "Delivery expenditure", "Synthetic accounts payable",
                   dict(amount=other_spend), notes="Incremental non-labor service expense; excludes the external expense used for the avoided-cost comparison.")
    effort_facts = dict(zip(("preparation_and_prompting_hours", "review_hours", "correction_hours", "failed_attempt_hours"),
                            assisted_components, strict=True))
    assisted_hours = sum(assisted_components)
    method = (
        "Matched manual active effort for comparable accepted deliverables. Assisted effort includes "
        "preparation and prompting, review, corrections and time spent on failed attempts in the same cohort."
    )
    effort_measurement = source("effort-study", "Effort study", "Synthetic paired active-time study",
                                dict(manual_baseline_hours=manual_hours, baseline=manual_hours, current=assisted_hours, **effort_facts),
                                notes=method)
    effort_attribution = source("effort-attribution", "Effort attribution", "Synthetic pilot comparison protocol",
                                notes="Matched deliverable mix, quality and accepted volume. Counterfactual is a comparable manual process, not elapsed time.")
    estimated = dict(hours=None, unavailable_reason="No product estimate is represented for this review.")
    if product_estimate is not None:
        estimated = dict(hours=product_estimate, evidence_ids=[
            source("product-estimate", "Product estimate", "Synthetic product reporting illustration",
                   dict(hours=product_estimate),
                   notes="Illustrates a separately reported estimate. Not a verified Cowork metric or export field.")
        ])
    rate = source("capacity-rate", "Capacity rate", "Synthetic finance valuation assumption", dict(hourly_rate=75),
                  notes="Illustrative USD per active hour returned; does not establish redeployment or cash savings.")
    effort_outcome = key("effort-comparison")
    outcomes = [
        dict(id=effort_outcome, label="Comparable active human effort", baseline=manual_hours, current=assisted_hours,
             unit="hours", direction="decrease", method=method, attribution="Attributed", work_ids=[work_id],
             measurement_evidence_ids=[effort_measurement], attribution_evidence_ids=[effort_attribution]),
    ]
    capacity = key("capacity-value")
    benefits = [
        dict(id=capacity, label="Potential capacity value", kind="capacity", nature="Potential", attribution="Attributed",
             formula="aggregate_capacity", inputs=dict(
                 net_hours_returned=ref(key("human-effort"), "net_hours_returned", "Validated aggregate net hours returned", "hours"),
                 hourly_rate=ref(rate, "hourly_rate", "Illustrative hourly capacity rate", "USD/hour"),
             ), outcome_ids=[effort_outcome], evidence_ids=[rate], included=expense_comparison is None,
             overlap_group="delivery-efficiency",
             inclusion_rationale=("Capacity hypothesis only; no substantiated financial realization." if expense_comparison is None
                                  else "Excluded from decision total because it may overlap the realized expense reduction."),
             limitations="Returned hours are not proof of productive redeployment or financial realization."),
    ]
    target = capacity
    if expense_comparison is not None:
        baseline, current = expense_comparison
        outcome = key("external-expense")
        ledger = source("external-expense-ledger", "External expense ledger", "Synthetic vendor invoice reconciliation",
                        dict(baseline=baseline, current=current),
                        notes="Comparable external delivery spend; excludes Cowork charges and other incremental expenditure in this review.")
        attribution = source("financial-attribution", "Financial attribution", "Synthetic procurement comparison",
                             notes="Same accepted workload scope and quality at unchanged vendor rates. Approved purchasing changes removed attributable external work; no unrelated price or volume change.")
        signoff = source("finance-signoff", "Finance sign-off", "Synthetic finance close review",
                         notes="Fictional finance owner approved the comparable external expense reduction, not capacity converted to cash.")
        outcomes.append(dict(id=outcome, label="Comparable external delivery expenditure", baseline=baseline, current=current,
                             unit="USD", direction="decrease", method="Matched vendor scope, rate, volume and period; validated against invoices.",
                             attribution="Incremental", work_ids=[work_id], measurement_evidence_ids=[ledger],
                             attribution_evidence_ids=[attribution]))
        target = key("avoided-expenditure")
        benefits.append(dict(id=target, label="Realized external expense reduction", kind="avoided_cost", nature="Realized",
                             attribution="Incremental", formula="avoided_cost", inputs=dict(
                                 baseline_spend=ref(outcome, "baseline", "Comparable external baseline spend", "USD"),
                                 current_spend=ref(outcome, "current", "Current external spend", "USD"),
                             ), outcome_ids=[outcome], evidence_ids=[signoff], included=True, overlap_group="delivery-efficiency",
                             inclusion_rationale="Independently substantiated fictional expense reduction; do not add overlapping capacity.",
                             limitations="Fictional analysis; not a claim about a customer, invoice, or future marginal impact."))

    quality = source("quality-audit", "Control", "Synthetic quality and acceptance audit")
    fallback = source("fallback-test", "Control", "Synthetic risk and fallback review",
                      notes="Fictional check of data scope, owner approval, credit monitoring, and tested manual fallback.")
    result = dict(
        profile="cowork", granularity="cohort_period", review_id=rid, workload_id=workload, period=period,
        currency="USD", synthetic=True, evidence=evidence, outcomes=outcomes, benefits=benefits,
        work=[dict(id=work_id, attempted=attempts, accepted=accepted, evidence_ids=[acceptance],
                   coverage=coverage("Delegated attempts in cohort", attempts, attempts))],
        consumption=dict(id=key("consumption"), meter="copilot_credits", total_credits=credits + residual,
                         allocated_credits=credits, unallocated_credits=residual,
                         allocation="estimated_allocation" if residual else "direct_aggregate",
                         allocation_method=("Reviewed cohort allocation from a broader usage pool; remainder stays unallocated."
                                            if residual else "Cohort-period total from a dedicated pilot usage scope."),
                         coverage=coverage("Reconciled usage periods in source billing scope", 1, 1),
                         evidence_ids=[usage]),
        effort=dict(id=key("human-effort"), manual_baseline_hours=manual_hours, **effort_facts,
                    coverage=coverage("Comparable accepted deliverables (with failed-attempt effort included)", accepted, accepted),
                    comparison_method=method, evidence_ids=[effort_measurement], estimated_assisted_hours=estimated,
                    productively_redeployed_hours=dict(hours=None, unavailable_reason="No independently measured redeployment.")),
        financial_coverage=coverage("Comparable manual and assisted external spending windows",
                                    2 if expense_comparison else 0, 2,
                                    None if expense_comparison else "No reconciled finance comparison; realization unknown."),
        cost_boundary="incremental", cost_boundary_description=BOUNDARY,
        costs=[
            item("billed-credits", "credit_charge", "Billed Copilot Credit expense", credit_charge, billing),
            item("other-incremental", "other_non_labor", "Other incremental expense", other_spend, other),
        ],
        gates=[dict(id=key(f"gate-{index}"), name=name, result="Pass", evidence_ids=[source_id],
                    condition="Maintain approved scope and review evidence before changing the workflow.")
               for index, (name, source_id) in enumerate(zip(GATES, (quality, fallback), strict=True))],
        dependencies=[dict(id=key("dependency"), description="Manual workflow remains available",
                           exposure="Missing source access or rejected draft", tolerance="No unreviewed delivery",
                           fallback="Return to manual preparation with owner review", last_tested=f"{period}-15",
                           evidence_ids=[fallback])],
        opportunity=dict(id=key("proposal"), title=intervention, purpose="Prove", proposed_funding=200,
                         target_claim_ids=[target], owner_role="Fictional pilot owner", validation_days=30,
                         success_criteria="Maintain quality, compare accepted volume, credits, and active effort.",
                         decision_gate="Human approval required; verify marginal economics before expansion.",
                         expected_outcome="Better evidence of repeatable economics without weaker acceptance.",
                         reassessment_trigger="Next reporting period or material quality or spending change."),
    )
    if workload == "account-briefing" and not followup:
        approval = source("authorization", "Decision authority", "Synthetic investment register")
        result["decision"] = dict(id=key("decision"), action="Approve bounded workflow improvement",
                                  status="Authorized", authorized_funding=200, authority=AUTHORITY,
                                  rationale="Improve the review workflow and measure the next comparable cohort period.",
                                  restrictions="Workflow improvement only; no expansion.", evidence_ids=[approval],
                                  opportunity_id=key("proposal"))
        result["action"] = dict(id=key("action"), decision_id=key("decision"), owner_role="Pilot owner",
                                status="Planned", intervention="Standardize the briefing template and acceptance checklist.",
                                incurred_one_time_cost=0, evidence_ids=[approval])
    if followup:
        prior = f"{workload}:{PERIOD}"
        closeout = source("closeout", "Delivery expenditure", "Synthetic project closeout", dict(amount=150))
        result["costs"].append(item("workflow-improvement", "other_non_labor", "One-time workflow improvement", 150, closeout, "one_time"))
        result["reassessment"] = dict(
            id=key("reassessment"), previous_review_id=prior, action_id=f"{prior}:action",
            trigger="Next reporting period after approved workflow improvement",
            result="More accepted briefs and net hours returned with lower recurring incremental spend. Financial realization remains unknown.",
            action_status="Completed", actual_one_time_cost=150,
            criteria_result="Acceptance improved from 80% to 90%; quality gate passed. No expansion authorization.",
            evidence_ids=[closeout, acceptance, effort_measurement, quality],
        )
    return result


def main():
    specs = [
        spec("account-briefing", "Account Briefing", "sales", "account briefing",
             "Account owner accepts one fact-checked briefing per delegated account case."),
        spec("financial-reporting", "Financial Reporting", "finance", "reporting pack",
             "Finance reviewer accepts one reconciled pack per reporting case after required controls."),
        spec("research-analysis", "Research and Analysis", "strategy", "research brief",
             "Research owner accepts one brief per request after checking sources and required analysis."),
    ]
    reviews = [
        review("account-briefing", PERIOD, attempts=100, accepted=80, credits=50_000, credit_charge=500,
               other_spend=250, manual_hours=160, assisted_components=(20, 20, 12, 8),
               product_estimate=115, intervention="Standardize briefing preparation and review"),
        review("financial-reporting", PERIOD, attempts=60, accepted=54, credits=60_000, credit_charge=600,
               other_spend=400, manual_hours=162, assisted_components=(18, 30, 18, 6),
               expense_comparison=(14_000, 10_000), intervention="Validate marginal reporting demand and controls"),
        review("research-analysis", PERIOD, attempts=100, accepted=65, credits=90_000, credit_charge=900,
               other_spend=600, manual_hours=130, assisted_components=(30, 30, 30, 15), residual=1_000,
               expense_comparison=(7_000, 5_800), intervention="Reduce research rework and monitor consumption"),
        review("account-briefing", FOLLOWUP, attempts=100, accepted=90, credits=45_000, credit_charge=450,
               other_spend=250, manual_hours=180, assisted_components=(16, 20, 10, 4), followup=True,
               intervention="Validate productive redeployment and finance evidence"),
    ]

    def write(path, data):
        path = ROOT / path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

    spec_paths = [f"{s['workload_id']}/spec.json" for s in specs]
    review_paths = [f"{r['workload_id']}/review-{r['period']}.json" for r in reviews]
    for path, data in zip(spec_paths + review_paths, specs + reviews, strict=True):
        write(path, data)
    write("portfolio.json", dict(schema_version="2.1", portfolio_id="cowork",
                                 product_id="microsoft-copilot-cowork",
                                 policy=dict(economic_hurdle=1.5, evidence_hurdle="Strong", investment_budget=2_000),
                                 specs=spec_paths, reviews=review_paths))


if __name__ == "__main__":
    main()
