---
title: AI Value Loop Project Design and Implementation Plan
description: Design principles, architecture and scope for the synthetic AI investment demo.
---

## Purpose

The partner-event presentation **Beyond AI Consumption: Turning AI Investments into Measurable Business Value** culminates in an executive question: where should fictional Contoso allocate its next $2M? The previous Power BI prototype demonstrated cost per accepted work, value claims, a four-quadrant assessment, what-if multipliers and drill-through. It also revealed that analytical pages alone do not make the connections from source evidence to decisions explicit.

AI Value Loop demonstrates the connective tissue: a workload produces evidence; evidence supports or challenges an investment decision; authorized resources lead to interventions; subsequent evidence supports reassessment. Navigation must work in both directions, and the same economics must drive workload and portfolio views. Evidence Chain names the underlying methodology and navigation capability, not the application. It is implemented as a branching graph with multiple evidence sources, rather than a strictly linear sequence.

## Design sources and fidelity

- Patrick's source file `EvidenceSpine_Value2Action.pdf` (title retained for accurate reference), chapters on evidence relationships and navigation (pp. 1–10) and Chapter 27 (pp. 11–16): stable workload identity, execution/work linkage, contract-first implementation, decision and reassessment, evidence ratings, control gates, dependency exposure, accountability, and appropriately scoped first reviews.
- Page 4 lists twelve contract categories. Page 9 depicts shared evidence flowing upward and resource decisions flowing downward/across enterprise, portfolio and workload levels. Page 10 explains evidence navigation from either end. These inform our contract and UI.
- `Beyond_AI_Consumption_v0.1.pptx`, slides 6–8, 12–17: the economic chain, platform/evidence separation, repeatable loop, and decision matrix.
- `AI Economics Impact Measurement Specification v0.1.md`: separate declarative specification, observed evidence, derived impact and published views. Preserve Accepted Work, cost attribution, outcome/value traceability and unknown-not-zero semantics.
- The prior project discussion and Power BI validation summaries supply the five workload identities, volumes, cost totals and proposal amounts. The exact live FinOps fork was not cloned or audited for this starter; see migration notes.

This is an independently implemented, demo-oriented interpretation, not Patrick's official appendices or a complete implementation of his broader framework. The PDF and presentation are intentionally not copied into the repo. Keep the repository private until internal content and IP requirements are reviewed.

## Design principles

1. **Standardize the evidence structure and questions, not business metrics.** A resolved case is not an engineering task; accepted-work unit costs are meaningful within the relevant workload, not directly comparable across arbitrary units.
2. **Separate definitions from observations and derived decisions.** Each workload has a stable specification and period-specific review records. Source evidence is linked using identifiers, not page labels.
3. **Use explicit economic inputs.** A value formula resolves numeric values from a source record or outcome; no primary-value haircut detached from the evidence. Revenue is translated into economic contribution. Capacity remains potential value unless financial realization is independently established.
4. **Separate claim nature, causal attribution and evidence rating.** Strong evidence of observation is not automatically strong evidence of causality. Ratings are ordinal categories, not probabilities or a weighted score.
5. **Do not double-count.** Included value claims must have distinct overlap groups; explicit rationale is still required. Shared costs and value across different workloads require business reconciliation, not a label alone.
6. **A quadrant is a starting point.** Controls, dependency and mandatory purpose can override candidate expansion. The calculation does not authorize action or spend.
7. **Keep actual records distinct from hypotheses.** UI assumptions affect projections only; review snapshots are separate from session state. No slider can upgrade recorded evidence.
8. **Use consistent boundaries and horizons.** Monthly value compared to monthly recurring customer cost; implementation cost and annual investment hypotheses shown separately. Latest-available mixed-period views do not claim a current monthly portfolio total.
9. **Build the flagship end to end, then generalize.** Support has the complete decision/action/reassessment path. Other workloads intentionally expose different investment problems; the absence of a recorded decision is visible, not synthesized.

## Architecture

```mermaid
flowchart TD
  A[Workload specification] --> B[Period review: synthetic source records]
  B --> C[Validation and evidence links]
  C --> D[Python economic engine]
  C --> E[Typed lineage graph]
  D --> F[Decision assessment: evidence, gates, obligations]
  F --> G[Streamlit portfolio and workload views]
  E --> G
  G --> H[Session-only business hypotheses]
  H --> D
  B --> I[Proposal / recorded authorization / action]
  I --> J[Separate subsequent review]
  J --> C
```

The app is a thin local presentation layer. The `ai_value_loop` domain engine can be used without Streamlit. The React/FastAPI interface and optional Power BI export use the same model instead of independently implementing the economic rules. There is no database or live Azure integration in this starter. JSON is sufficient for a small, version-controlled synthetic dataset.

## Four input categories

| Input | Source categories in this demonstration | Production integration concept (not implemented) |
|---|---|---|
| Tokenomics | aggregate execution, model calls, retries, tokens and model charges | Foundry or application traces, provider metering, Agent 365 where supported |
| FinOps | provider, execution and total recurring cost; separately one-time expenditure | Cost Management / FOCUS, FinOps Toolkit, finance allocation |
| Operations | work attempts, accepted work, human interventions, quality and fallback evidence | Business workflows, evaluation, workforce systems |
| Business outcomes | measured comparisons, attribution, rates, margin, realized/potential value | CRM, ERP, finance, experiments, accountable business owners |

The platform mappings are conceptual. Verify exact native capability, availability, identity and export surfaces before claiming real integration.

## Workload archetypes

- Support: questionable current economics with Strong fictional financial evidence. A bounded optimization is authorized, implemented and reassessed. This is the full vertical slice.
- Developer: favorable modeled capacity economics, incomplete proof of realization. Fund proof only after a deliberate decision.
- Sales: promising commercial hypothesis but weak causal evidence. Bounded discovery can be rational even if the current quadrant says Reconsider.
- Operations: strong recurring economics but unresolved fallback exercise. The attractive quadrant is not sufficient for expansion.
- Knowledge: mandatory *business service* in this fictional scenario, not mandatory use of AI. Required access/continuity and alternatives matter alongside economics. Potential substitution with Support demand is documented, not numerically modeled.

## Economic and decision rules

`economics.calculate(review)` returns provider charge, AI execution cost, recurring customer cost, one-time cost, accepted work, acceptance rate, cost per accepted unit, included adjusted value, evidence-backed value and decision-relevant rating. The workload and portfolio views call this same function. `economics.project(review, scenario)` recalculates included value formulas with session overrides then applies global multipliers; it never changes recorded evidence or authorization.

`decisions.assess` compares estimated included adjusted value / recurring cost to an illustrative 1.5x hurdle and the Strong decision-relevant rating hurdle. Candidate quadrants are Scale, Optimize, Investigate, Reconsider (or Insufficient data). Gate and dependency checks, mandatory service and hypothetical status then determine the recommendation. This is a conservative demo policy, not a universal scoring model. It is not the seven-action framework in full. See `evidence-contract.md`.

## Release milestones and scope

| Milestone | Starter status | Next verification |
|---|---|---|
| M1–M5.2: Power BI discovery prototype | Preserved conceptually; existing PBIX remains separate | Keep it as event fallback |
| M5.3.0: standalone repository | Packaged | Create private repository; establish version lock |
| M5.3.1: contract v2 | Implemented starter | Review with Patrick; adjust minimum fields, especially gate policy |
| M5.3.2: connected synthetic evidence | Five workload specs, six reviews | Inspect finance input assumptions and provenance |
| M5.3.3: Python engine | Domain tests pass | Review formulas and edge cases; keep logic outside UI |
| M5.3.4: evidence navigation | App code and UI smoke test supplied | Run local UI test and manually verify both directions |
| M5.3.5: other workloads | Basic coverage of all five | Expand only where needed for the live narrative |
| M5.4: hypothesis | Uniform and per-claim sensitivity + one annual sales model | Validate usability, labels and assumptions |
| M5.5: reassessment | One complete fictional Support follow-up | Walk previous action → new evidence → decision |
| M6: funding | $2M budget, $1.7M proposals, explicit authorization | Human-led alternative funding scenarios, not optimization |
| M7: readiness | Demo script included | Polish UI, rehearse, verify event disclosure and fallback |

The fastest remaining path is to launch locally, validate navigation, review contract choices with Patrick, and improve the demo rather than building a large application. No dependency solver, writeback service, automatic approval, causal inference engine, enterprise governance stack or live service provisioning is required for the event.
