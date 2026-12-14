---
title: Synthetic Cowork Portfolio and Evidence Profile
description: Run the Cowork vertical slice and understand its aggregate evidence, cost boundaries, and decision basis.
---

## Run the synthetic portfolio

The Cowork portfolio contains fictional Contoso evidence. The
[fixtures](../../data/synthetic/cowork) are internal normalized records, not
Microsoft exports, tenant data, prices, or customer results. No live integration
or spending enforcement is included.

From the repository root, using the existing virtual environment:

```powershell
.\.venv\Scripts\python.exe -m ai_value_loop validate --data data\synthetic\cowork
.\.venv\Scripts\python.exe -m uvicorn ai_value_loop.api:app --host 127.0.0.1 --port 8000
```

In another PowerShell terminal:

```powershell
$api = 'http://127.0.0.1:8000'
Invoke-RestMethod "$api/api/portfolios"
$cowork = Invoke-RestMethod "$api/api/bootstrap?portfolio=cowork"
$cowork.reviews | Select-Object review_id, economics, assessment
$cowork.nodes | Where-Object stage -In 'Consumption', 'Human effort', 'Reassessment'
Invoke-RestMethod "$api/api/scenario?portfolio=cowork" -Method Post `
  -ContentType 'application/json' `
  -Body '{"cowork_assumptions":{"account-briefing:2026-09":{"credits_per_attempt":450,"accepted_deliverables":90,"human_effort_hours":50,"productive_redeployment":0.5}}}'
```

Use the shared `nodes` and `edges` in the scoped response to follow evidence in
either direction. The initial snapshots all use September 2026. Latest snapshots
use October for Account Briefing and September for the other two workloads;
they are not a combined single-month total.

Start React with `npm --prefix frontend run dev`. Enterprise Agents is the default.
Select **Copilot Cowork** in the top bar to switch all five views. Each portfolio
keeps its selected review and Evidence Chain history while the app stays open.
Switching portfolios clears hypotheses; reloading the browser remembers only
the portfolio. Streamlit still shows the agent portfolio.

In the Investment Lab, the Python backend holds attempts and other incremental
spend constant. It models credits for the selected cohort at its recorded
illustrative effective rate and scales comparable manual effort per accepted
deliverable. A zero acceptance assumption produces no spend-per-deliverable
metric. Assumed productive redeployment applies only to positive modeled
capacity and is neither added to potential capacity nor treated as cash.
Operational assumptions return a separate projection and do not alter recorded
evidence, decisions or funding readiness.

The scoped Microsoft capability catalog (`GET /api/microsoft-capabilities?portfolio=cowork`)
supports both architecture modes and contextual pathways. Native estimated-value
analytics are complementary to this demo's validated outcomes, investment
decisions and reassessments. The diagram does not represent live connectors.

## Contract and validation

The [Pydantic contract](../../src/ai_value_loop/contracts.py) supports the legacy
`2.0` agent portfolio and the opt-in `2.1` Cowork portfolio. The common portfolio
schema describes both. The standalone
[workload specification](../../schemas/workload-spec.schema.json) and
[review](../../schemas/review.schema.json) schemas remain agent shapes; the
[portfolio schema](../../schemas/portfolio.schema.json) includes
`CoworkWorkloadSpec` and `CoworkReview` definitions.

`portfolio_id` and `product_id` identify the portfolio and product family.
`workload_id` identifies a stable economic subject with a unique combination of
business function, use case, and cohort. The review key is workload plus reporting
month. Mixed profiles and duplicate economic scopes are rejected.

* The Cowork profile uses `cohort_period` grain. It does not accept `executions`,
  modeled tokens, or execution IDs on business acceptance and expenses. A
  reviewed deliverable counts only after accountable business acceptance.
* Coverage reports covered and eligible units, the population they describe, and
  a gap reason when incomplete. Acceptance, consumption, effort, and financial
  coverage remain separate. Zero covered units are not a zero-valued outcome.
* `CreditConsumption` separates source total, cohort allocation, and unallocated
  residual. The source totals must reconcile, and a source record for the same
  period cannot be counted twice across reviews. Research has 91,000 credits in
  the reviewed source pool, of which 90,000 are allocated and 1,000 are retained
  as unallocated. This is not a task-level allocation.
* Billed credit expense reconciles to a separate synthetic billing record.
  The effective rate is billed credit expense divided by allocated credits when
  the source is covered and the consumption is allocated. The demo's $0.01 is
  illustrative, not an input used to manufacture billed amounts or a rate card.
* Credits per accepted deliverable use allocated cohort-period credits, including
  unsuccessful attempts, divided by independently accepted deliverables. Missing
  consumption coverage, an unallocated-only source, incomplete acceptance, or a
  zero denominator makes that metric unavailable. An estimated allocation yields
  an aggregate estimate, not the exact cost of any deliverable.
* Net returned hours subtract preparation and prompting, review, corrections, and
  failed-attempt human effort from the comparable manual baseline. A negative
  result is retained. The capacity formula multiplies validated aggregate net
  hours by the illustrative hourly rate once; no volume multiplier is applied.
* Estimated assisted hours and measured redeployment have separate evidence and
  availability fields. Account Briefing's 115 reported hours are a fictional
  example of an estimate, not the 100 validated hours returned. Redeployment has
  not been established for any of the fixtures.
* Missing or insufficiently substantiated financial realization is `null`, not
  zero. An included realized claim requires a separate financial outcome,
  comparable expense ledger, financial attribution evidence and finance sign-off.
  Capacity and realized value are shown separately and never added in this
  profile. A favorable estimated ratio cannot upgrade funding readiness.
* Cowork profiles declare an `incremental` or `full` cost boundary. All fixtures
  use incremental recurring cash spend: billed credits plus additional non-labor
  expense. Existing licenses and labor are excluded, and human effort is already
  netted from capacity. Explicit full costs are not returned as incremental spend.
  One-time intervention expenditure is shown separately.

## Derived assessments

The existing 1.5x hurdle, Strong funding-readiness threshold, and mandatory
controls are unchanged. The decision basis is included value divided by
recurring incremental spend, not lifetime ROI.

| Review                      | Spend  | Capacity | Realized | Ratio  | Funding evidence | Recommendation  |
|-----------------------------|--------|----------|----------|--------|------------------|-----------------|
| Account Briefing, September | $750   | $7,500   | Unknown  | 10.00x | Partial          | Prove           |
| Financial Reporting         | $1,000 | $6,750   | $4,000   | 4.00x  | Strong           | Scale candidate |
| Research and Analysis       | $1,500 | $1,875   | $1,200   | 0.80x  | Strong           | Optimize        |
| Account Briefing, October   | $700   | $9,750   | Unknown  | 13.93x | Partial          | Prove           |

Financial Reporting and Research use the attributable external expenditure
reduction, not the capacity estimate, as the decision numerator. Account
Briefing has Strong synthetic effort measurement but a Partial funding rating.
Its October review links to the explicitly authorized September workflow
improvement. The fictional $150 one-time spend is separate from the $700
recurring basis and within the $200 approval. No expansion is authorized.

## Microsoft discovery references

These references describe possible source and control surfaces. They were used
for discovery context, not as input formats or confirmation of tenant access.

* [Cowork usage report](https://learn.microsoft.com/en-us/microsoft-365/admin/activity-reports/cowork-usage-report):
  activity and adoption, including tasks defined as conversations or scheduled
  executions. Neither tasks nor generated files are accepted business work.
* [Agent 365 Business Analytics for Microsoft Copilot](https://learn.microsoft.com/en-us/microsoft-agent-365/business-analytics/services/microsoft-copilot):
  Frontier Cowork usage, cost, deliverables produced, coverage, and estimates of
  assisted hours or AI value. Related use-case metrics can cover different
  windows and only a subset of sessions. They do not validate saved human time.
* [Copilot Credit usage and `/cost`](https://learn.microsoft.com/en-us/microsoft-365/copilot/ubb-cost-skill):
  approximate credits, not authoritative billing or invoice evidence.
* [Copilot Credits usage-based billing](https://learn.microsoft.com/en-us/copilot/plan/usage-based-billing-overview-copilot-credits):
  eligibility, billing methods, and administrative spending controls, not a
  universal rate or an assumption that all consumed credits are billed alike.
* [Pilot, decide, and operate Cowork](https://learn.microsoft.com/en-us/copilot/cowork/guidance/pilot-decide-operate):
  compare quality, effort, risk, and credit consumption, including failed
  attempts. Limits are not a real-time stop.
* [Copilot Cost Management API](https://learn.microsoft.com/en-us/microsoft-365/copilot/extensibility/api/admin-settings/cost-management/overview):
  beta credit-denominated Graph reporting and policies; it excludes currency,
  invoice, price, and settlement amounts.
