---
title: Cowork Economics Discovery and Implementation Roadmap
description: Evidence-led milestones for extending AI Value Loop to Microsoft Copilot Cowork without replacing the agent reference implementation.
---

## Direction and current status

Extend AI Value Loop toward Enterprise AI Economics and Value Realization through
one common evidence contract, product-specific evidence profiles, and a shared
economic and decision methodology. Microsoft Copilot Cowork is the next profile.
GitHub Copilot remains a possible later profile, not an implementation target.

C0 is the repository assessment and validation baseline recorded in the
[extensibility assessment](extensibility-assessment.md). C1 is the next discovery
gate. C2 through C7 are proposed implementation milestones, not authorized changes
or completed product capability discovery.

Work remains on `feature/cowork-economics`. Preserve `main` and the existing agent
fixtures, contracts, API behavior, and experiences as the reference baseline.
This assessment changes documentation only; it does not commit or push changes.

## Non-negotiable evidence principles

* Treat Copilot Credits as a candidate consumption unit, not tokens, dollars,
  accepted tasks, or evidence of value. Verify applicable billing semantics.
* Separate product-reported assisted hours, independently validated hours returned,
  usable capacity, productive redeployment, and realized financial impact.
* Measure prompting, review, and rework effort without counting the same labor
  deduction in both net time returned and delivery cost.
* Preserve source grain. Product-period consumption and cohort-level acceptance
  do not imply execution-level correlation.
* Disclose missing evidence, coverage, and unallocated consumption. Unavailable
  measurements must not become zero, fabricated traces, or invented precision.
* Compare value and cost for the same population, period, currency, and boundary.
  Keep full and incremental cost views distinct.
* Keep hypotheses, recorded observations, proposals, human authorization, and
  spending enforcement separate.
* Reuse the current capacity, contribution, avoided-cost, attribution, overlap,
  control, and reassessment semantics where their prerequisites hold.

No milestone assumes a native Cowork API, particular export field, assisted-hours
metric, execution identifier, spending-control API, or finance integration.
Unavailable product measurements may require reviewed manual evidence or may
remain unknown.

## Milestone dependencies

1. C1 validates the measurement opportunity and selects a bounded use case.
2. C2 establishes the smallest compatible contract extension required by C1.
3. C3 proves a complete slice using clearly synthetic or reviewed manual inputs.
4. C4 automates only the source mappings demonstrated to be available.
5. C5 generalizes the shared experiences after the slice establishes semantics.
6. C6 expands the portfolio after allocation and comparability rules hold.
7. C7 packages the verified method and limitations for partner use.

Minimal API and shared-view support needed to demonstrate C3 belongs in that
slice. C5 completes consistent product-aware selection and presentation; it must
not become a prerequisite for proving the economics.

## C1: Cowork FinOps discovery

### Learning scope

Establish what an authorized organization can actually observe, export, reconcile,
and validate for Cowork. Identify the product offering, licensing context,
availability, and observation date before treating any capability as applicable.
Review official documentation and permitted sample artifacts separately from this
repository-only assessment.

### Questions and required evidence

* What does a Copilot Credit represent for the applicable offer? Determine
  included allowances, prepaid capacity, overage, adjustments, billing windows,
  and whether consumption and cash expense occur in different periods.
* Which supported report, export, API, invoice, or administrative view supplies
  each required observation? Record access requirements, units, grain, retention,
  latency, revisions, availability, and documented limitations.
* Can consumption identify product, business function, use case, cohort, and
  reporting period? Which joins are direct, allocated, or unavailable?
* Does the product expose assisted hours or another productivity estimate?
  If so, obtain its documented definition and methodology. Do not equate it with
  a time study or a financial result.
* What delegated task and accepted deliverable can business owners define?
  Obtain a quality rubric, eligible population, observation window, and rejection
  or reopening treatment. Count deliverables without duplicate versions.
* What non-product evidence can establish active baseline effort, assisted
  effort, prompting, review, rework, and downstream acceptance?
* Who can validate productive redeployment and incremental financial impact?
  Obtain workforce or operational evidence and finance-approved valuation and
  counterfactual methods, rather than assuming reduced payroll.
* Which costs are full delivery costs and which are incremental to the decision?
  Identify license allocation, credit expense, labor, integration, controls,
  training, and one-time change costs without overlapping expense pools.
* What spending controls, alerts, or administrative restrictions actually exist?
  Record their scopes, enforcement behavior, delay, permissions, and any manual
  processes. A monitoring alert is not necessarily a hard spending cap.

The discovery evidence inventory should associate each desired measure with a
source owner, definition, population, period, unit, provenance, coverage,
correlation method, and status: verified available, manually obtainable,
unavailable, or not yet verified. Retain dated source references and permitted,
redacted samples outside committed synthetic datasets as appropriate.

### Acceptance criteria

* Business, evidence, technical, control, decision, and finance owners review the
  inventory and the unresolved gaps.
* Every required measure has an availability status and collection or explicit
  omission plan; no unverified field is presented as native.
* An allocation example reconciles source consumption to allocated plus
  unallocated quantities. Any non-additive or overlapping scope is identified.
* One use case has a defined product/function/use-case/cohort/period scope,
  acceptance rubric, baseline, cost boundary, and feasible comparison method.
* The team records a go, narrow-scope, or stop decision. If finance evidence is
  missing, the first slice is explicitly capacity economics, not realized ROI.

## C2: Product-aware evidence contract

### Implementation scope

Use the C1 evidence inventory to design the minimum common-contract extension.
Start from [WorkloadSpec, Review, and Record](../../src/ai_value_loop/contracts.py)
and the validation invariants in
[validate_portfolio](../../src/ai_value_loop/repository.py). Do not build a generic
plugin framework or a separate Cowork domain engine.

Define product/profile identity separately from illustrative catalog products.
Retain stable workload identity; explicitly represent business function, use case,
cohort, reporting scope, and evidence grain where required. Decide which
dimensions define review uniqueness before allowing multiple cohorts.

Represent product-specific metering, nullable observations with reasons, typed
time/effort meaning, allocation and coverage, and cost-basis eligibility. Keep
actual input schemas dependent on verified source availability. See the
[candidate contract changes](extensibility-assessment.md#candidate-contract-changes)
for design boundaries, not an approved schema.

### Acceptance criteria

* Approve a versioning and normalization decision covering Pydantic, all three
  [JSON schemas](../../schemas), source manifests, API responses, and TypeScript.
  Existing v2 fixtures continue to load without editing or reinterpreting them.
* Preserve agent execution/work reconciliation. A declared aggregate profile may
  omit unavailable execution correlations without creating dummy executions.
* Test unknown versus zero, no included monetary claim, unavailable acceptance,
  zero denominator, incomplete coverage, unallocated credits, negative net time,
  scope mismatch, and duplicate identity rejection.
* Prove that credits cannot be passed as tokens or USD, and assisted hours cannot
  satisfy validated-hours or realized-financial evidence requirements.
* Existing agent calculations, graph relationships, decisions, API defaults,
  authorization ceilings, and Streamlit behavior pass regression checks.

## C3: First end-to-end Cowork use case

### Implementation scope

Select one business function and delegated knowledge-work task from C1. A
preparation task ending in an owner-accepted briefing is a candidate, not an
assertion of a specific Cowork capability. Fix one cohort and comparable baseline
and assisted reporting windows.

Build a separate, explicitly synthetic fixture slice if real evidence is not
available. Demonstrate consumption, expense allocation, attempted/accepted work
where known, human effort, a defensible capacity or financial claim, a proposed
intervention, recorded fictional human decision, action, and a later reassessment.
Do not manufacture financial realization merely to reach the Scale quadrant.

Use the shared engine, Evidence Chain, API, and existing experiences. Prefer
reviewed manual inputs before source automation. Include at least one incomplete
correlation or coverage case; a perfect fictional trace is not enough.

### Acceptance criteria

* A reviewer can trace each monetary input to its evidence and method, in both
  directions, without an invented execution-to-deliverable link.
* Consumption allocation reconciles, and allocated versus unallocated quantities
  remain visible. Missing work coverage prevents an unsupported unit-cost claim.
* Net validated time distinguishes baseline effort, assisted effort, prompting,
  review, and rework. Product estimates are shown separately if available.
* Capacity value remains non-cash; redeployment has separate support; realized
  financial claims require independent finance and attribution evidence.
* Full and incremental cost views identify their boundaries and horizons.
  One-time expense is disclosed separately from the recurring ratio.
* A scenario changes projections, not recorded evidence, ratings, or authority.
  A subsequent review links to the original action and uses new evidence.
* The five-workload agent demonstration still produces its baseline results.

## C4: Evidence adapters

### Implementation scope

Automate only verified sources. Candidate source families are product usage or
billing records, business acceptance records, time studies, and finance evidence.
They are not promises of Cowork APIs. Keep extraction and normalization outside
[economics](../../src/ai_value_loop/economics.py) and
[decisions](../../src/ai_value_loop/decisions.py).

Start with a supported export or reviewed file import if that is the available
surface. Preserve source references, units, observation and extraction periods,
correlation basis, revision handling, and allocation residuals. Define explicit
validation failures rather than silently accepting missing columns.

### Acceptance criteria

* Each mapping has a dated capability reference, authorized sample, owner, unit
  transformation, scope, coverage, and reconciliation example.
* Repeated imports do not duplicate observations. Corrections can be traced
  without silently rewriting historical review snapshots.
* Tests cover missing and malformed inputs, unknown units, duplicate records,
  partial files, late adjustments, and mismatched reporting windows.
* No adapter estimates unavailable native metrics or upgrades source evidence
  reliability merely because ingestion succeeded.
* Access, data minimization, retention, and review responsibilities are agreed
  before any non-synthetic ingestion is enabled.

## C5: Product-aware UI

### Implementation scope

Add a product-aware portfolio selector to the existing shared Portfolio,
Evidence Chain, Investment Lab, Reassessment, and Reference Architecture
experiences. Use API-provided identity and profile semantics rather than parsing
IDs or inferring the primary product from the capability catalog.

Remove Support-only selection and reassessment assumptions where needed. Scope
review selection, graph navigation, history, architecture highlighting, funding
totals, and hypothesis state consistently. Preserve the existing agent experience.
Do not create a separate Cowork application.

### Acceptance criteria

* Switching products cannot leave a hidden product's selected node, review, draft
  scenario, reassessment pair, or architecture context active.
* Credit units, work units, assisted versus validated time, value type, cost
  boundary, period, coverage, and residual consumption are legible.
* Missing data appears with a reason; the UI does not replace it with zero or a
  misleading matrix point.
* Aggregate lineage is navigable and labeled as aggregate or allocated, not
  rendered as a confirmed execution relationship.
* Product and all-product totals respect common scope and allocation rules.
  Incomparable work units and mixed reporting periods are disclosed.
* All five views support keyboard navigation and a browser walkthrough for both
  profiles, including catalog failure, scenario reset, and reassessment.

## C6: Expanded Cowork portfolio

### Implementation scope

Add use cases or cohorts only after C3 validates the first one. Prefer different
business-work definitions and evidence strengths over many near-identical rows.
Retain one common engine and contract with bounded profile configuration.

### Acceptance criteria

* Multiple use cases/cohorts have stable identities, independent acceptance
  definitions, comparable reporting scopes, and reviewed financial boundaries.
* Shared consumption, licenses, labor, and claimed value reconcile without
  double-counting across cohorts, products, or use cases.
* Unknown acceptance or partial evidence can coexist with complete reviews
  without claiming a complete current-period portfolio.
* Interventions target product-relevant levers supported by C1/C4 findings, such
  as workflow design, review effort, adoption targeting, or verified controls.
* At least one reassessment weakens a hypothesis or blocks expansion, showing
  that higher usage and a favorable modeled ratio do not establish realized value.

## C7: Partner enablement

### Implementation scope

Package the verified measurement method, source mapping guidance, reviewed
examples, and shared reference architecture. Distinguish product capabilities,
configuration, partner-built integration, and customer-owned business evidence.
Do not market a synthetic demonstration as a deployed integration.

### Acceptance criteria

* Partners can reproduce a permitted sample import, reconciliation, claim,
  scenario, human decision, and reassessment using documented steps.
* The enablement material explains credits versus expense, assisted versus
  validated hours, capacity versus financial impact, and full versus incremental
  cost, with examples of prohibited double-counting.
* Every integration or control claim has verified scope, prerequisites,
  limitations, and a validation date. Unsupported measurements remain explicit.
* The architecture shows one common contract and shared experiences, with
  product-specific sources and work definitions.
* The agent reference demo and baseline checks remain reproducible. Product,
  finance, control, and partner owners approve the stated limitations.

## Cross-milestone decisions and stop conditions

Resolve identity grain, versioning, unknown-value semantics, and cost-boundary
rules before C2 implementation. Resolve the first use case and its measurement
protocol before C3. Resolve source availability before C4. Resolve mixed-product
funding and aggregation semantics before C5/C6.

Pause or narrow scope when credit expense cannot be reconciled, eligible
populations cannot be identified, acceptance is undefined, time estimates cannot
be validated, or claimed financial impact has no accountable finance owner.
Consumption-only visibility can be a valid learning result; it is not permission
to fabricate an economic return.

## Validation gate for future changes

Use the [recorded baseline](extensibility-assessment.md#validation-baseline)
before and after each implementation milestone. Add focused tests for the new
behavior, not replacements for the agent expectations. Regenerate schemas only
when an approved contract change requires it. Do not run the
[fixture generator](../../scripts/generate_data.py) against the reference data
as a validation step.
