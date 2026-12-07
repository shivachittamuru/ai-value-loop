---
title: From the Power BI Discovery Prototype to the Evidence Chain
description: Migration context for the synthetic portfolio and economic claims.
---

## What was retained

The five Contoso workload identities, their initial attempted/accepted work counts, monthly cost totals and initial proposed funding amounts come from the project discussion and report screenshots. The first review has the same $263K total monthly cost and $1.7M total proposed funding as the prior prototype. Support, Developer, Sales, Operations and Knowledge retain their core business purposes. We retain the 1.5x illustrative decision hurdle, but the horizontal axis now represents decision-relevant evidence rating (Unknown/Weak/Partial/Strong), not the previous 0–4 maturity coordinate.

| Workload | Attempted | Accepted | Monthly cost | Proposed funding |
|---|---:|---:|---:|---:|
| Support | 50,000 | 38,000 | $80,000 | $300,000 |
| Developer | 1,200 | 900 | $45,000 | $400,000 |
| Sales | 10,000 | 8,000 | $48,000 | $500,000 |
| Operations | 2,000 | 1,800 | $30,000 | $300,000 |
| Knowledge | 20,000 | 15,000 | $60,000 | $200,000 |

The starter reinterprets these synthetic cost totals as recurring customer delivery costs and supplies a new non-overlapping itemization. It does not assert that the older Power BI EffectiveCost had the same cost boundary. The exact current branch and PBIX were not inspected; this is a deliberate reconstruction from the known prototype, not a byte-for-byte migration.

## Deliberate changes in economic claims

| Workload | Prior Power BI decision basis | New included value | Why |
|---|---|---|---|
| Support | $90K revenue × 60% = $54K | $60K fictional contractor expense reduction + $54K contribution = $114K | Multiple justified independent pathways; capacity excluded as overlap |
| Developer | $180K capacity × 50% = $90K | $90K, reproduced from active labor sample | Explicit 450 comparable tasks, 4 active hours saved, $100 loaded rate and 50% usable fraction; not elapsed cycle time |
| Sales | $80K capacity × 60% = $48K | $54K modeled commercial contribution | $90K potential recognized revenue from explicit eligible cohort assumptions; margin applied, capacity excluded |
| Operations | $30K avoided vendor cost | $48K: vendor $30K + separately evidenced fictional overtime $18K | Separate business-as-usual expense pools, not capacity proxy; attractive economics with continuity gap |
| Knowledge | $200K productivity × 30% = $60K | $40K usable capacity hypothesis | Rebuilt from accepted work population, active time reduction, rate and usable fraction; fictional required service and fallback |

The original total gross value claims are **not** imported as unexplained facts. Some alternative legacy claims were omitted or replaced because their formulas or independent value boundaries were unavailable. New inputs and invoice/experiment/control records are intentionally fictional designs, not a retrospective audit or evidence that these improvements actually occurred. The synthetic assumptions are documented in the source record and the generator. The operations continuity condition, mandatory knowledge-service obligation and follow-up Support decision/authorization are new scenario choices to diversify learning. The old Power BI report should be preserved unchanged as a fallback, not expected to numerically match the revised contract without importing new exports.

## Migration guidance

Do not copy DAX into Python mechanically. `calculate` is the source of truth for the new application; the optional CSV export enables the existing Power BI report to consume derived review/claim rows later. If you want exact source continuity, review the actual old workload files, retain the original snapshots, map the identifiers and reconcile each changed definition before comparing historical metrics. Never overwrite prior evidence silently. Do not include the internal source PDF or presentation in a public repository.
