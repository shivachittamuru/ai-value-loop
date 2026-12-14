---
title: Evidence Contract v2
description: Starter specification for economic claims, evidence and decisions.
---

## What is standardized

The contract connects identity, source records, normalized observations, economic claims and decisions. It does not prescribe every workload's KPI or every source-system implementation. JSON Schema documents the shape; Pydantic and repository checks validate identity, links, arithmetic and cross-record consistency. The contract version `2.0` is a new reference implementation version, not a claim about an officially approved contract.

## Record families

| Record | Grain | Main fields and role |
|---|---|---|
| WorkloadSpec | Workload | Stable ID, purpose, business/evidence/technical/control/decision owners, work unit, acceptance and quality floor, system boundary, mandatory service flag, required gates |
| Review | Workload + period | Stable review ID, currency, explicit synthetic flag, source observations, benefits, conditions, proposal and optional recorded action/reassessment |
| EvidenceRecord | Source observation | Unique ID, type, source system + source record, owner, rating and rationale, numeric facts, notes |
| Execution | Aggregate execution batch | Attempt count, model calls, tokens, retries, source links |
| Work | Aggregate business-work batch | Attempted and accepted work, human intervention, execution IDs and acceptance evidence |
| CostItem | Allocated cost component | Category, amount, recurring vs one-time, allocation explanation, evidence and relevant execution links |
| Outcome | Comparable business metric | Baseline/current, unit, direction, comparison method, attribution, related work, separate measurement and attribution evidence IDs |
| Benefit | Economic value claim | Formula, typed input references, linked outcomes and evidence, claim nature, attribution, inclusion policy, overlap group, rationale, limitations |
| Gate | Required decision condition | Pass / Conditional / Fail / Unknown, evidence and condition |
| Dependency | Exposure | Tolerance, fallback, last exercise date, related workloads, evidence |
| Opportunity | Proposed intervention | Purpose, targeted claims, funding, owner, horizon, criteria, gate, hypothesis, reassessment trigger, dependencies |
| DecisionRecord | Recorded human decision | Authorized/Deferred/Rejected, amount, accountable authority, rationale, restrictions, evidence, proposal ID |
| ActionRecord | Authorized intervention | Decision ID, intervention, owner, status, known incurred one-time cost as of review |
| Reassessment | Subsequent review | Prior review + action link, trigger, status, actual one-time cost, criteria/result and evidence |

## IDs and provenance

`workload_id` persists across reviews. `review_id` in this starter is `<workload>:<YYYY-MM>`; node IDs are namespaced by the review. Source IDs resolve within a review except explicit previous-review/action and cross-workload dependency references. No display name is used as a join key. Portfolio snapshots choose one review per workload. All fixtures are fictional; source labels indicate what evidence would be required in a real implementation. A Strong rating in these fixtures describes a fictional evidence condition, not real verification by Microsoft or a customer.

The Evidence Chain connects a workload to execution, accepted work, business outcomes, economic value, decisions, actions and reassessment. The application materializes this as a branching graph of typed directed edges, not a required linear sequence: for example, `source -> execution`, `execution -> accepted work`, `work -> outcome`, `outcome/input -> benefit`, `included benefit/cost/gate -> assessment`, `assessment -> proposal`, `proposal -> recorded decision -> action`, and `prior action + later evidence -> reassessment -> later assessment`. Multiple sources and branches can support a record, and navigation traverses edges in either direction. This is record-level lineage at aggregate batch/claim granularity, not individual customer case or distributed trace lineage. Causation still requires appropriate attribution evidence.

## Three distinct claim dimensions

| Dimension | Values | Meaning |
|---|---|---|
| Claim nature | Potential, Observed, Realized | Modeled opportunity, measured change, or substantiated economic result (in the synthetic scenario) |
| Attribution | Unknown, Associated, Attributed, Incremental | Unknown causal connection, association, supported contribution, or additional result relative to a credible counterfactual |
| Evidence rating | Unknown, Weak, Partial, Strong | Assessed reliability and completeness of supporting evidence |

These are not interchangeable. A robust observed association may have Strong measurement evidence but Weak attribution evidence. A precisely modeled potential value is not realized savings. Evidence ratings in this starter are declared at source-record level with rationale; an organization would set review protocols and approval authority for those ratings.

### Demo decision-rating rule

For an economic value claim, take the weakest required source/input evidence, outcome measurement and relevant attribution evidence. Do not average ordinal positions. Potential or observed claims are capped at Partial for this demonstration's **funding-readiness** rating; unknown attribution is capped at Weak, associated attribution at Partial. Strong evidence of a calculation is distinct from funding readiness. This explicit conservative cap is our design choice, not Patrick's required method. `input_rating` retains the evidence rating before those claim/attribution caps; detailed reasons show the relevant evidence.

For the plotted workload rating, take the weakest among included value claims, recurring cost evidence and accepted-work evidence. No materiality threshold or weighted composite score is used in this starter. Controls and dependency checks remain independent. This can be conservative when small uncertain claims are included; review inclusion with business owners rather than silently elevating the whole workload.

Evidence-backed value is the sum of included, realized, attributed/incremental, Strong-rated claims. If none qualify, it is **not established** (null / dash), not an estimate of zero actual business value. Missing required source inputs fail validation rather than becoming zero. A zero cost denominator produces an unavailable ratio, not infinity. No result is presented as actual customer ROI.

## Value calculation methods

Every input is an `InputRef` with label, unit, `source_id`, and field. It resolves to a numeric fact from an evidence record, a normalized outcome, or a work aggregate. The source-to-claim edge is built automatically.

| Formula key | Calculation | Example |
|---|---|---|
| time_capacity | eligible volume × active time saved in hours × loaded rate × usable capacity fraction | Developer: 450 tasks × 4 hours × $100 × 0.5 = $90K adjusted; $180K gross |
| revenue_contribution | recognized incremental revenue × contribution margin | Support: $90K × 0.60 = $54K |
| conversion_contribution | eligible opportunities × conversion uplift (fraction) × contract revenue basis × recognition fraction × margin | Sales: 1,000 × 0.02 × $4,500 × 1 × 0.6 = $54K potential contribution |
| avoided_cost | comparable baseline spend − current spend | Operations: $60K − $30K = $30K vendor expense avoided |

The `realization` variable is explicitly a usable-capacity assumption, not a cash-savings conversion. No general-purpose unexplained discount applies to all claims. The margin input has a source and rationale. Active labor time is not interchangeable with elapsed cycle time. Negative improvements can produce negative value; no silent floor to zero. The monthly sales calculation and the separate annual SalesHypothesis have different units and horizons and are never added together.

### Inclusion, overlap and cost boundaries

Each included value claim has an overlap group and rationale. At most one included claim per group; alternative claims remain navigable. This enforces the declared grouping, not the truth of financial independence. Cross-workload substitution is recorded qualitatively and needs separate financial reconciliation before aggregation. Gross value claims are never blindly summed. No portfolio total estimated value is presented in the primary UI.

Provider charges are a subset of AI execution cost (model + runtime), which is a subset of total recurring customer delivery cost (including AI-specific review, maintenance and controls). They must not be added together. The synthetic avoided expense pools represent business-as-usual non-AI operating expense; they exclude AI-specific delivery cost to avoid overlap. One-time implementation expense is separate; the monthly value / cost ratio excludes it and is not full lifecycle ROI. The hypothetical next-$2M budget is an additional funding decision, not monthly operating cost.

## Decision lifecycle

1. A baseline assessment compares the included adjusted monthly value / recurring cost with the 1.5x hurdle and requires Strong decision-relevant evidence for the right side. Numeric X positions 0–3 are chart coordinates only. Unknown or missing economics are displayed in a table instead of a misleading quadrant.
2. Independent required control results and untested dependency fallbacks can block expansion. A mandatory service may warrant Sustain, with alternatives evaluated; it does not guarantee AI funding. A Scale candidate still requires marginal economics, capacity, and approval.
3. Proposal purpose may differ from quadrant. No proposal counts as authorization. Only a recorded decision by the specified authority permits an action; the code validates the referenced opportunity and funding ceiling.
4. The subsequent Support review links to the prior authorization and action, records actual fictional one-time spend, and recalculates the decision from its own evidence. Historic evidence is not overwritten by what-if state. Only Support has a subsequent review in the starter.

## Contract validation

The loader checks unique stable IDs, workload-period uniqueness, valid same-review evidence references, source/normalized fact reconciliation when numeric facts are supplied, execution/work population reconciliation, accepted counts, declared formula inputs and units, fraction bounds, declared overlap exclusions, causal attribution compatibility, required gates, decision authority/funding, and prior action/reassessment lineage. The domain tests demonstrate both economic and evidence changes flowing to the assessment. It does not prove the correctness of subjective source ratings, financial allocations, experimental design or real-world causal claims.

## Extension points

Add more evidence kinds and formula methods only when a workload requires them. Keep `contracts.py` and `repository.py` independent of the UI. Future versions might add per-input evidence ratings, source timestamps/hashes, decision policy versions, documented materiality, shared resource allocation, individual work-to-trace lineage, actual decision history, authentication, and immutable storage. Do not implement these just to make the demo look enterprise-ready.

The [Cowork v2.1 evidence profile](cowork/portfolio.md) uses the same claim,
control, decision and reassessment methodology with cohort-period evidence.
It is a separate synthetic portfolio; the v2.0 agent fixtures and default API
behavior remain unchanged.
