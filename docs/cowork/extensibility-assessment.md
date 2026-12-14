---
title: Enterprise AI Economics Extensibility Assessment
description: Repository-grounded assessment of shared architecture, agent coupling, and compatible extension points for a future Cowork evidence profile.
---

## Assessment boundary and recommendation

The architecture can support a Cowork extension without a separate application
or a duplicate domain engine. Its economic methodology is more reusable than its
current input contract. Configuration alone cannot represent missing execution
telemetry, credit consumption, multiple cohorts per period, or incomplete work
and financial evidence honestly.

Retain the shared Python calculation and decision path, branching Evidence Chain,
and five React experiences. Add only the evidence/profile semantics demonstrated
necessary by Cowork discovery. Preserve the existing agent profile and its strict
reconciliation rules rather than weakening them globally.

This is a repository-only assessment on `feature/cowork-economics`, at
`615beb73f34a68c4cb5ab4264ac1810d9bbc93b7`. At assessment time, local `main` and
HEAD referenced that same commit and the worktree was clean. No branch refs,
contracts, implementation files, schemas, datasets, dependencies, API behavior,
or UI were changed. No commit or push was performed.

Cowork product availability, exports, APIs, native measurements, and billing
behavior were not investigated or validated here. All proposed Cowork concepts
below are application design requirements or discovery questions, not native
response schemas or capability claims. The
[discovery roadmap](discovery-plan.md) defines the subsequent evidence gates.

## Current architecture

### Contracts and interchange

[contracts.py](../../src/ai_value_loop/contracts.py) defines strict Pydantic
records. `Record` forbids extra fields and non-finite numeric values.
`WorkloadSpec` holds purpose, owners, work unit, acceptance, quality, system
boundary, gates, and decision context. `Review` holds monthly observations,
claims, controls, a proposal, and optional decision/action/reassessment records.
`Portfolio.schema_version` accepts only `2.0`; currency accepts only USD and
`Review.synthetic` and `EvidenceRecord.synthetic` accept only true.

The [portfolio schema](../../schemas/portfolio.schema.json),
[review schema](../../schemas/review.schema.json), and
[workload specification schema](../../schemas/workload-spec.schema.json) match
the current generated Pydantic schemas. They describe shape, bounds, enums, and
required fields, not every Python validator or relational invariant.
The [evidence contract guide](../evidence-contract.md) correctly distinguishes
claim nature, attribution, source evidence quality, and funding readiness.

Product, business function, use case, and cohort have no explicit identities.
`WorkloadSpec.portfolio` is a label, not a typed business-function key.
`workload_id` and `review_id` are stable keys; the familiar
`<workload>:<YYYY-MM>` convention is a fixture convention, not a Pydantic ID
pattern. Several UI paths nevertheless rely on that convention.

### Loading and evidence normalization

[repository.py](../../src/ai_value_loop/repository.py) loads a local
[manifest](../../data/synthetic/portfolio.json), specs, and complete review
snapshots through `load_portfolio`, then calls `validate_portfolio`.
There are no live adapters, source-specific importers, database, writeback,
incremental ingestion, or production source revision handling.

`validate_portfolio` enforces global node uniqueness, workload-period uniqueness,
same-review source references, required gates, input units, declared overlap,
decision authority/funding, and prior action lineage. Every execution belongs to
exactly one work batch, and its attempts reconcile to attempted work.

Source fact reconciliation is conditional: `reconcile` compares matching numeric
facts when supplied; it does not require the source to expose every normalized
field. Passing validation is not proof of complete coverage or source truth.
`EvidenceRecord.facts` supports arbitrary numeric keys, but not per-fact units,
typed uncertainty, structured population metadata, or explicit missing values.
`resolve_input` accepts numeric source facts, selected outcome fields, or selected
work counts. It cannot resolve typed consumption, effort, or allocation records.

### Economic and decision engines

[economics.py](../../src/ai_value_loop/economics.py) is the common source of
financial calculations. `evaluate_benefit` implements four formulas:
`time_capacity`, `revenue_contribution`, `conversion_contribution`, and
`avoided_cost`. `calculate` sums included adjusted claims and recurring expense,
calculates accepted-work unit cost, and retains one-time expense separately.
It does not derive dollar charges from token counts. Token coupling is primarily
in the required observations and presentation, not the benefit arithmetic.

`weakest` and `evidence_rating` conservatively combine ordinal evidence.
Potential/observed claims are capped at Partial for funding readiness; attribution
can further cap the result. `validate_portfolio` prohibits capacity marked
Realized. Consequently, a capacity-only Cowork case cannot achieve a Strong
funding rating under the current policy, even with strong time-study evidence.
That is a policy choice to preserve or explicitly reconsider, not a reason to
relabel capacity as realized cash.

[decisions.py](../../src/ai_value_loop/decisions.py) uses `assess` for quadrants,
independent control/dependency checks, mandatory-service treatment, and candidate
recommendations. These are not agent-specific decisions. However, the monthly
benefit/cost boundary, conservative realized-value policy, single portfolio
policy, and Strong threshold are demo assumptions, not universal economics.
`Policy.evidence_hurdle` is fixed to Strong and `assess` directly checks Strong.
Changing only profile labels or a configuration file would not change that rule.

### Evidence Chain and reassessment

[lineage.py](../../src/ai_value_loop/lineage.py) builds `EvidenceChain`, with
`Node`, `Edge`, upstream/downstream indexes, and ancestor/descendant traversal.
Sources, accepted work, costs, outcomes, formula inputs, controls, proposals,
authorization, actions, and reassessment have explicit directed relationships.
The graph supports branching and cross-review action links. It is aggregate
batch/claim lineage already, not individual execution traces.

Graph traversal is reusable; graph construction presumes the current record
families. Work links require execution IDs, labels assume attempted/accepted
counts, and every review is calculated before graph construction completes.
There is no typed distinction between direct correlation, population association,
allocation, or unavailable linkage. Existing relation strings explain relationships
but do not validate their evidentiary granularity.

`Reassessment` and repository checks already preserve prior review/action,
authority, and actual one-time spending relationships. The domain supports more
than Support; the current UI reassessment presentation does not.

### Scenarios

`Scenario`, `project`, and `Projection` in
[economics.py](../../src/ai_value_loop/economics.py) recalculate included claims
using input overrides and cost/value multipliers. They retain recorded evidence
and cannot authorize expansion. This separation is reusable for Cowork.

The existing model is a sensitivity, not a causal intervention model. There is
no supported connection from extra spend to adoption, accepted deliverables,
review effort, credit demand, or financial realization. Global multipliers affect
every review supplied to the API, not a selected product.

[simulation.py](../../src/ai_value_loop/simulation.py) contains a separate annual
`SalesHypothesis`. Its contract conversion, recognition, ARR, and break-even
assumptions are unsuitable as the default Cowork knowledge-work simulation.
Retain it for Sales; reuse only the separation of annual hypotheses from recorded
monthly evidence.

### Synthetic data and catalog

[data/synthetic](../../data/synthetic) contains five workload specs, six immutable
review fixtures, and one manifest. The December Support review is a separate
fictional follow-up. The
[coding specification](../../data/synthetic/coding/spec.json) describes a custom
engineering agent, not a GitHub Copilot economics profile.

[scripts/generate_data.py](../../scripts/generate_data.py) uses `SPECS` and
`Builder` with mandatory token, call, retry, and attempted-work inputs. `main`
overwrites the starter files and manifest. It is not a profile-neutral ingestion
or schema-generation tool. Do not repurpose its existing workload IDs or rerun it
to introduce Cowork.

[integration_catalog.py](../../src/ai_value_loop/integration_catalog.py) validates
`CapabilityCatalog`, `WorkloadMapping`, `EvidenceMapping`, and
`InterventionMapping` independently of the economic engine.
The [Microsoft catalog](../../data/integrations/microsoft-capabilities.json)
distinguishes primary evidence, agent platform, telemetry, evaluation, integration,
analytics, governance, and workflow roles. This separation is valuable.

Catalog `product` means an illustrative technology or supporting system, not the
AI product whose economics a review measures. Each workload mapping requires one
deployment, governance, evidence mappings, and interventions. These requirements
assume an agent implementation and may not fit a packaged knowledge-work product
without extension. The catalog does not establish that any source is connected.
Its GitHub Copilot entry is an adjacent engineering aid, not runtime evidence for
the current coding workload. There is no Cowork profile or mapping.

### API, React, and preserved Streamlit interface

[api.py](../../src/ai_value_loop/api.py) loads a fixed synthetic data root.
`GET /api/bootstrap` returns policy, initial/latest snapshot IDs, all review rows,
recorded nodes/edges, and initial proposal/authorization totals.
`POST /api/scenario` validates `ScenarioRequest`, applies included-claim overrides,
and returns recalculated rows. `GET /api/microsoft-capabilities` returns the
independent typed catalog.

The adapter keeps arithmetic in Python. `ScenarioRequest` is typed and bounded;
the catalog has a response model, but bootstrap/scenario return assembled
dictionaries without declared Pydantic response models. Their client contract is
hand-maintained in [types.ts](../../frontend/src/types.ts), and
[api.ts](../../frontend/src/api.ts) trusts successful JSON as those types.
OpenAPI alone therefore does not describe the complete UI payload contract.

[main.tsx](../../frontend/src/main.tsx) owns session-only React state using
`useState` and effects: view, selected review/node, graph history, latest snapshot,
scenario, catalog, and architecture scope. There is no router or persistent state
store. It shares Portfolio, Evidence Chain, Lab, Reassessment, and Architecture.
Generic selection/navigation is reusable, but initial selection, snapshot
prefix matching, Support follow-up, September labels, and the next-$2M story are
fixture-specific. `Reassessment` directly selects two Support IDs.

[EvidenceChain.tsx](../../frontend/src/EvidenceChain.tsx) traverses actual edges
with `neighbors`, while `stageGroups`, `nodeValue`, and `NodeDetail` have fixed
stages and token-first Execution rendering. Human intervention is a count, not
prompting/review/rework duration. Generic numeric facts use name-based formatting
rather than typed observation units.

[components.tsx](../../frontend/src/components.tsx) provides reusable metrics and
the evidence/ratio `Quadrant`, but labels assume monthly USD economics.
[format.ts](../../frontend/src/format.ts) has five-workload short names.
[capabilities.ts](../../frontend/src/capabilities.ts) resolves pathways by
workload, stage, source kind, and cost category; `roleLabels` calls platform an
Agent platform. These are reusable with bounded profile-aware mappings.

[Architecture.tsx](../../frontend/src/Architecture.tsx) has agent-centric section
titles and category matching. The separate
[architectureTopology.ts](../../frontend/src/architectureTopology.ts),
[technicalLayout.ts](../../frontend/src/technicalLayout.ts), and
[TechnicalArchitecture.tsx](../../frontend/src/TechnicalArchitecture.tsx) supply
declarative connections, fixed layout/routes, and interactive selection/pan/zoom.
The common source-to-contract-to-engine-to-experience loop is reusable; adding a
catalog entry alone will not update all diagram nodes, routes, or headings.
Governance, telemetry, billing, and business acceptance must remain distinct.

[app/main.py](../../app/main.py) retains Streamlit with the same Python domain
engine, session-only hypotheses, and Support-specific reassessment. Keep its
agent behavior working when the shared contract evolves; a second Cowork
Streamlit application is not required.

## Reuse classification

Classes can overlap: a reusable methodology can have a coupled input boundary.

1. Already product-independent: source/claim dimensions, typed input references,
   non-overlap intent, owners, authority, gates, action/reassessment lifecycle,
   graph traversal, and hypothesis/evidence separation
2. Implicitly agent/token coupled: required Execution counters, exact
   execution/work mapping, generator Builder, token-first detail rendering,
   deployment/governance catalog shape, and fixed agent architecture labels
3. Reusable with a profile/configuration: work units and acceptance rubrics,
   required gate names, source-kind mappings, intervention content, supported
   formulas, shared view shells, and capability resolver
4. Needs compatible extension: product/scope identity, consumption and expense
   separation, effort/value semantics, missingness/coverage/allocation, review
   grain, lineage construction, API payloads, and selection state
5. Unsuitable without a different semantic basis: token proxies for credits,
   intervention counts as labor hours, assisted hours as validated savings,
   capacity as realized cash, SalesHypothesis as generic Cowork ROI, and
   full-trace requirements for aggregate-only evidence

## Cowork economic evidence requirements

### Consumption, scope, and allocation

Represent Copilot Credits as a named meter with a quantity, unit, product context,
source scope, and observation period when verified available. Preserve monetary
charges separately, with valuation/allocation evidence and applicable billing
basis. Do not infer price from a universal credit conversion or count prepaid
purchases and allocated consumption expense twice.

Product, business function, use case, cohort, and reporting period need stable
identities and explicit scope relationships. A cohort can cross functions and a
shared credit pool can cover multiple use cases; neither should imply a direct
join. Do not overload display names, `portfolio`, or catalog capability IDs.

For additive, non-overlapping scopes, require source consumption to reconcile to
allocated consumption plus an unallocated residual, with a stated tolerance.
Preserve method and evidence for inferred allocations. Apply a separate monetary
reconciliation to eligible expense; never add quantities to dollars.

Coverage needs a denominator, population, time window, and reason for missingness.
Keep consumption, acceptance, effort, and financial-evidence coverage separate.
A single percentage or Weak rating cannot describe all four. An aggregate total
must not be repeated in every cohort review. Residual usage is not automatically
attributable to accepted deliverables, and unknown usage is not zero.

### Delegated work and human effort

`WorkloadSpec.work_unit`, acceptance, quality, and ownership are suitable starting
points for delegated tasks and accepted deliverables. The relationship between
delegated tasks, attempts, revisions, and accepted artifacts must be defined by
the use case; do not assume one credit event equals one task or one artifact.

Keep reported assisted hours as a source-defined observation, if exposed.
Validate hours returned through a comparable active-effort measurement protocol.
An illustrative business method is baseline active effort minus assisted
execution effort, prompting, review, and rework for the same eligible accepted
population. Agree whether each effort component is already included before
subtracting it. Do not subtract overlapping components or substitute elapsed
waiting time for labor. Preserve negative net time rather than clamping it away.

The existing `time_capacity` formula can value a measured net per-unit reduction
when its units and eligible volume match. It cannot safely accept aggregate
assisted hours as per-unit savings: multiplying those hours by volume again
would overstate value. Typed aggregate-hours valuation or a justified per-unit
normalization may be needed after discovery. Do not route a negative observation
through an arbitrary source fact that current validation requires nonnegative.

### Capacity, redeployment, and financial realization

Maintain a chain of distinct claims:

1. Reported assistance, with the source's definition and limitations
2. Validated net hours returned, with baseline, sample, and attribution method
3. Potential capacity value, with eligible volume and loaded rate
4. Productive redeployment, supported by evidence of additional useful work
5. Realized financial impact, independently supported by avoided expenditure or
   recognized incremental contribution and a credible counterfactual

The existing `realization` input means usable-capacity fraction, not a conversion
to cash. It is not proof of redeployment. Keep capacity and downstream financial
claims in the same economic overlap boundary where appropriate; do not sum them
because they have different labels. Current overlap validation is review-local,
so shared value across products/cohorts needs additional reconciliation before
portfolio aggregation.

### Full and incremental costs

`CostItem` supports recurring/one-time cadence, amount, evidence, and a textual
allocation explanation. It lacks typed full/incremental boundaries, licensed
product expense categories, allocation pools, and completeness status.
`calculate` treats model charges as provider expense and model plus
infrastructure as execution expense. Categorizing Cowork credits as model expense
would create misleading provider/execution subtotals.

Specify the decision baseline, population, period, and included cost pools before
comparing full delivery cost with incremental intervention cost. Incremental does
not mean provider-only. Shared licenses and existing labor can have different
economic treatments across these views; they must not be summed together.
Prompting/review/rework must not be deducted from capacity and charged again in a
way that subtracts the same economic effect twice. Finance must approve the chosen
value/cost convention.

Preserve the existing monthly recurring ratio for agent reviews. A future
first-year incremental investment case must show its own horizon and one-time
expense rather than silently changing that ratio into lifecycle ROI.

### Controls and interventions

Reuse `Opportunity`, `DecisionRecord`, `ActionRecord`, `Gate`, `Dependency`, and
`Reassessment` for bounded proof, workflow redesign, better delegation,
acceptance/review improvements, and evidence validation. Adoption targeting or
administrative consumption restrictions are candidate interventions only where
product discovery confirms feasibility.

The application records authority and checks recorded spending ceilings; it
does not enforce limits in a Microsoft product. A scenario, budget, approval,
alert, and native hard spending cap are different concepts. Do not add a control
claim or an enforcement integration based on a catalog possibility.

## Candidate contract changes

These are semantic candidates for C2, not approved field names or a proposed
Cowork API schema. Keep one contract with a small explicit profile distinction;
do not implement a provider registry, arbitrary formula language, or generic
future-product plugin system.

### Identity and profile selection

Extend specification/review context with an explicit AI product and evidence
profile identifier plus stable business-function/use-case/cohort scope where
required. Keep `workload_id` as the existing durable economic subject unless C1
demonstrates a different grain is needed. A profile identifies application
semantics; a catalog can still list many supporting technologies.

Choose either a separate economic subject per cohort or an expanded review
uniqueness key. Do not merely remove the workload-period uniqueness check.
Resolve snapshot selection per comparable subject/cohort before exposing multiple
reviews for the same workload-period. Preserve old IDs and prior-action links.

### Measurements, provenance, and partial reviews

Introduce only required typed consumption and effort observations, with units,
measurement meaning, grain, source/population/period, and availability reasons.
Attach allocation and coverage to the relevant source scope, not an unexplained
review-wide confidence number. Decide whether observation and extraction dates,
method version, and source revision are necessary for the first verified adapter.

Allow a declared aggregate profile to describe work and consumption without
invented executions or correlations. Validate references that exist and the
declared allocation reconciliation; preserve exact execution reconciliation for
the existing agent profile. Distinguish direct, aggregate-associated, and
allocated relationships when building lineage. An absent edge is preferable to
a fabricated causal connection.

`Review` currently requires nonempty executions, work, outcomes, benefits, gates,
dependencies, and opportunity; validation also requires an included benefit.
An evidence-poor or consumption-only review cannot honestly satisfy that shape.
Define explicit partial-review eligibility and unavailable derived results with
reasons. Do not create a zero-value included benefit or a fictional proposal to
pass validation. Unknown benefit is not a measured zero benefit.

### Costs, claims, and derived results

Extend cost semantics for product consumption expense, licenses, scope, cost
boundary, allocation method/residual, and completeness only as C1 requires.
Retain legacy subtotal meanings for agent reviews; expose applicable product
cost views explicitly instead of recategorizing credit expense as model expense.

Keep validated time, capacity, redeployment, and financial impact distinguishable
through typed observations/claim meaning and supporting links. Reuse existing
formulas where units and boundaries match. Add an aggregate-hours calculation
only if the first use case needs it. Shared missing-input and eligibility checks
must prevent incomplete evidence from producing success-shaped ratios.

### Versioning, API, and presentation

Prefer version-aware loading into the common model with explicit legacy agent
semantics, rather than editing v2 fixtures or admitting arbitrary extra fields.
Decide the new contract version after the actual change set is known. A new
reader can preserve v2 compatibility; an old strict v2 reader cannot be expected
to accept new profile fields.

Update all three schemas from the approved Pydantic definitions together.
Preserve default agent API behavior or introduce an explicit opt-in/versioned
surface for new response shapes. Define typed bootstrap/scenario responses and
keep [TypeScript types](../../frontend/src/types.ts) consistent when extending
them. No API changes are made during this assessment.

Expose product/profile, scope, units, eligibility, and coverage from Python so
the UI does not infer economic meaning. Make filtering consistent across review
rows, snapshot IDs, graph selection, funding, scenarios, and architecture context.
Retain one set of shared views and no TypeScript financial formulas.

## Product-specific and shared responsibilities

### Product-specific evidence profile and adapters

* Define supported meter units, source mappings, source grain, and verified
  product measurement/control limitations
* Supply work definitions, acceptance rubrics, source identity correlation,
  population coverage, and allocation evidence for the use case
* Identify applicable intervention levers, cost categories, and display labels
* Collect and normalize product and business observations without declaring
  causality, authorization, or financial realization from usage alone

### Shared contract and domain engine

* Validate identity, units, references, reconciliation, evidence completeness,
  claim attribution, overlap, and applicable profile invariants
* Calculate comparable economics and preserve unknown-not-zero semantics
* Apply transparent policy, controls, dependencies, authority, and funding checks
* Build truthful bidirectional lineage and prior-action reassessment relationships
* Keep recorded evidence, derived results, and hypothetical projections distinct

### Shared API and experiences

* Serve product-aware views of the same domain outputs
* Coordinate portfolio selection, scope, period, navigation, and scenario state
* Present credit usage, cost, accepted work, time evidence, and value at their
  declared grains, with coverage and limitations
* Treat capability catalog and architecture mappings as optional illustrative
  context, never recorded provenance or authorization

Business and finance owners remain responsible for acceptance, counterfactuals,
valuation, allocation, and realization. Product adapters do not replace them.

## Backward-compatibility and architectural risks

### High-priority risks

* Strict v2 readers reject new fields. Unversioned shape changes can break JSON
  consumers, the API's assembled dictionaries, hand-maintained frontend types,
  and optional CLI CSV consumers in [__main__.py](../../src/ai_value_loop/__main__.py).
  Preserve old inputs/default responses and make extensions explicit.
* Relaxing execution/work checks globally would weaken the existing evidence
  contract. Make aggregate rules explicit and profile-scoped, not a bypass based
  on whether data happens to be missing.
* Treating unknown as zero can create false ratios, acceptance rates, or eligible
  matrix points. Required input validation currently fails early; a partial-review
  path must return explicit unavailability without weakening valid agent results.
* Reusing one aggregate credit pool across cohorts or counting capacity alongside
  downstream savings overstates value. Current review-local overlap checks and
  textual allocation are insufficient for shared portfolio reconciliation.
* A profile label must not silently change the funding hurdle or upgrade capacity
  to realized value. Separate measurement strength from funding readiness in
  explanation, while preserving the existing rule until explicitly approved.

### Integration and experience risks

* Current snapshots choose earliest/latest per workload, not a common as-of date.
  Added products/cohorts could silently mix periods or drop rows. Preserve
  mixed-period disclosure and define comparable-scope snapshots.
* Global scenarios affect all reviews; product filtering alone would hide their
  effects rather than scope them. Define whether hypotheses are product-scoped
  and clear or isolate hidden-product drafts and navigation state.
* Support-specific reassessment and ID prefix parsing can select the wrong review
  after product switching. Use explicit identity and action links.
* Catalog mappings require agent deployment/governance and architecture diagrams
  hard-code agent platforms. Adding Cowork as a label could imply unsupported
  telemetry, Agent 365 coverage, or Cost Management billing integration.
* Both interfaces use the same domain engine. A React-first extension can still
  break Streamlit import, formatting, iteration, or the Support story.
* `synthetic=true` is a contract restriction, not a toggle for real ingestion.
  C4 must decide non-synthetic handling explicitly; do not relax it in anticipation
  of APIs or customer data.

## Open architectural decisions

1. Does a workload remain the complete product/use-case/cohort economic subject,
   or do review keys need an additional cohort dimension? Prefer the smallest
   grain that avoids duplicate or incomparable snapshots.
2. Which required fields belong to the common record versus a bounded profile
   section? Decide using the agent and first Cowork evidence shapes, not a
   hypothetical GitHub Copilot model.
3. How will partial reviews describe unavailable inputs and derived results
   without optionalizing every invariant? Decide before adapting `calculate`,
   `assess`, graph construction, and API responses.
4. Can verified consumption and expense be reconciled at use-case level? If not,
   where will shared pools and residuals be displayed without fabricated joins?
5. Is first-slice time evidence per-unit or aggregate, and does it already include
   prompting/review/rework? This determines whether `time_capacity` is sufficient.
6. What is the approved full/incremental cost convention, including treatment of
   existing licenses, salaried labor, unused prepaid credits, and one-time cost?
7. Should the conservative funding policy remain identical for both profiles?
   Default to preserving it. Any alternative needs explicit policy semantics and
   evidence, not a product-specific formula fork to improve recommendations.
8. Will new API shapes be opt-in or versioned, and how will legacy responses and
   exports be regression-tested? Decide before exposing profile fields.
9. Does the first adapter remain synthetic/file-based? Source revision, privacy,
   access, and real-data contract decisions depend on actual permitted inputs.

## Recommended incremental implementation sequence

1. Complete C1 discovery and record available versus manual versus unavailable
   measurements. Approve one bounded use case and its economic boundary.
2. Capture regression expectations for agent loading, numerical outputs, graph,
   default API responses, scenarios, authorization, and Streamlit behavior.
3. Approve C2 identity, versioning, typed measurements, partial-review semantics,
   and conditional reconciliation. Extend schemas and dependent consumers
   together; retain legacy fixture files unchanged.
4. Build C3 with one separate synthetic/manual Cowork slice using the same engine.
   Include aggregate-only lineage, residual consumption, honest capacity value,
   a bounded intervention, and reassessment.
5. Implement C4 adapters only for verified data. Validate units, grain,
   idempotence, revisions, missingness, and source-to-allocation reconciliation.
6. Complete C5 product-aware state and selector behavior across all five shared
   experiences, including profile-specific meter/effort presentation and
   discovery-verified catalog/topology updates.
7. Expand to C6 only after cross-use-case cost/value overlap is resolved. Complete
   C7 reproducible partner guidance with explicit source and capability limits.

Do not start with a second UI, an abstraction framework, a token-to-credit
conversion, or a portfolio optimizer. Detailed milestone evidence requirements
and acceptance criteria are in the [discovery plan](discovery-plan.md).

## Tests and documentation assessment

[test_domain.py](../../tests/test_domain.py) checks fixture economics,
reconciliation, invalid references, units, overlap, evidence-driven decisions,
scenario immutability, zero denominators, authorization, graph directionality,
reassessment, and the annual Sales model.
[test_api.py](../../tests/test_api.py) checks bootstrap shape and graph counts,
scenario round-trip/rejection, unchanged baseline state, and preserved control
and reassessment outcomes.

[test_integration_catalog.py](../../tests/test_integration_catalog.py) validates
catalog references and isolation from bootstrap.
[test_ui.py](../../tests/test_ui.py) uses Streamlit AppTest for navigation and
legacy session-name migration.
[capabilities.test.cjs](../../frontend/tests/capabilities.test.cjs) tests pathway
roles, source/cost guards, topology/layout references, applicability, and optional
catalog failure. It is not a browser-based React navigation/state regression suite.

The existing tests do not establish Cowork billing semantics, partial-review
eligibility, cohort identity, typed effort measurement, shared consumption
allocation, full/incremental boundaries, or cross-product UI state isolation.
Add focused coverage during the relevant milestone.

[README](../../README.md), [project design](../project-design.md),
[evidence contract](../evidence-contract.md), [React guide](../react-ui.md),
[demo storyline](../demo-storyline.md), and
[migration guide](../legacy-migration.md) establish the synthetic-only reference
intent and shared engine. Their five-workload examples remain valid reference
material. The historical [validation notes](../validation.md) report 31 Python
tests; the current executed baseline is 45. Do not interpret historical results
as current capability certification. Only the two requested design documents
were added in this task.

## Validation baseline

Executed locally on Windows on 2026-12-13 using existing dependencies.
The documented standard-Python virtual-environment form was used instead of
`uv run`; no sync, installation, dependency update, or fixture regeneration was
needed.

From the repository root:

```powershell
.\.venv\Scripts\python.exe -m ai_value_loop validate
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m ai_value_loop --help
.\.venv\Scripts\python.exe -m compileall -q app src scripts
```

From the frontend directory:

```powershell
npm test
npm run build
```

All commands passed:

* CLI validation: 5 workloads, 6 reviews, 237 navigable nodes, 343 typed links
* Python tests: 45 passed in 17.55 seconds, including FastAPI and Streamlit AppTest
* CLI help and Python compilation: passed
* Frontend tests: 10 passed, none failed or skipped
* Frontend build: TypeScript `tsc --noEmit` and Vite production build passed

Recorded economic results remain:

| Review             | Recurring cost | Included value | Ratio    | Rating  | Candidate action            |
|--------------------|----------------|----------------|----------|---------|-----------------------------|
| support:2026-09    | $80,000        | $114,000       | 1.425x   | Strong  | Optimize                    |
| coding:2026-09     | $45,000        | $90,000        | 2.000x   | Partial | Prove                       |
| sales:2026-09      | $48,000        | $54,000        | 1.125x   | Weak    | Reconsider / bounded proof  |
| operations:2026-09 | $30,000        | $48,000        | 1.600x   | Strong  | Review required             |
| knowledge:2026-09  | $60,000        | $40,000        | 0.667x   | Partial | Sustain                     |
| support:2026-12    | $70,000        | $138,000       | 1.971x   | Strong  | Scale candidate             |

Supplemental read-only checks confirmed all three checked-in JSON schemas equal
their current `model_json_schema()` output and `/openapi.json` returns the
AI Value Loop title and the three expected API routes through FastAPI TestClient.

No failures or warnings appeared in the captured baseline outputs. No live
Microsoft service, billing source, Cowork capability, native API, or product
spending control was tested. No development servers or browser walkthrough were
run; frontend validation covers tests, typechecking, and production compilation,
not end-to-end React interaction. Build/cache output is ignored; the final tracked
change scope is the two requested documentation files.
