---
title: AI Value Loop React Interface
description: Local setup and architecture of the React interface and Python API.
---

The original Streamlit UI is preserved. React is the preferred demo interface going forward. Both interfaces are branded AI Value Loop; Evidence Chain names the methodology and navigation capability. It remains a branching graph with multiple evidence sources and bidirectional navigation, not a strictly linear model. The v2 evidence contract, JSON datasets, lineage graph, financial calculations, decision rules, and authorization records are unchanged.

## Start locally (Windows PowerShell)

Requirements: Python 3.11–3.13 (3.12 recommended), uv, Node.js 22, npm. Use the repository root (the directory with `pyproject.toml`).

### Terminal 1: Python engine and API

Dependencies are already declared in `pyproject.toml`:

```powershell
uv sync --python 3.12
uv run python -m ai_value_loop validate
uv run pytest -q
uv run uvicorn ai_value_loop.api:app --host 127.0.0.1 --port 8000
```

Run `uv sync` again when updating an existing checkout so the renamed `ai-value-loop`
distribution is installed. Use `ai_value_loop` in Python imports and module launch
commands. The GitHub repository and root directory are not renamed in this release.
Inspect the API at <http://127.0.0.1:8000/docs>.

### Terminal 2: React

From the repository root:

```powershell
cd frontend
npm install
npm test
npm run build
npm run dev
```

Open <http://127.0.0.1:5173>. Keep the API terminal running. The React package is `ai-value-loop-ui`. Vite proxies `/api` to port 8000. Both development servers bind only to localhost. If a port is occupied, use an available port and update `frontend/vite.config.ts` and the API launch command together. No cloud credentials, database, or Azure provisioning are needed. Review the generated `frontend/package-lock.json` before committing; do not commit `node_modules` or `dist`.

## Three-minute Support Agent walkthrough

1. **Portfolio:** select Support (1.43×, Strong, Optimize) and click Explore evidence. The portfolio displays an initial $263K monthly recurring cost, five workloads and $1.7M in proposals. Quadrants are not funding approvals: Operations has a Scale quadrant but unresolved continuity controls.
2. **Evidence Chain:** the selected record is centered, direct supporting records are left, downstream implications are right. Click the included **Incremental sales contribution** value card ($54K). Click its revenue/margin inputs to inspect their source, or select its linked outcome (eligible service-to-sales conversion, 11% → 13%). Navigate further upstream to 38,000 accepted cases and 145M tokens. The lower directional buttons follow a prioritized *direct* relationship; side cards let you choose any direct relationship. Previous record returns along your visited path. Stage shortcuts and record selectors provide optional jumps; those jumps are not asserted as graph edges.
3. **Forward navigation:** use downstream cards to traverse work → outcome → value → assessment → proposal → authorized decision → action → subsequent review. The December reassessment is linked across periods to the September action. Use **Cost basis** to see recurring cost components. Source details/JSON are collapsed by default. A selected source may have no upstream link, which is expected.
4. **Investment lab:** select the Support September review. Change Finance contribution margin from 60% to 80%, click Apply to portfolio, then View on matrix. Python returns $132K projected value / $80K cost = 1.65× and a hypothetical Scale quadrant; recorded evidence and authorization do not change. Reset hypotheses from the footer before reviewing recorded results.
5. **Reassessment:** compare September and December Support reviews (1.425× → 1.9714×); inspect the original action lineage. Click Show new evidence on matrix. This clears hypotheses, switches to the latest available reviews and selects Support. The other four workloads retain September evidence and the view is explicitly mixed-period. One-time project cost is disclosed separately; the recurring ratio is not project ROI.

## Architecture

```text
frontend/src/main.tsx          Shared UI state; five views
frontend/src/EvidenceChain.tsx Record-level graph navigation
frontend/src/Technology.tsx    Optional contextual capability pathways
frontend/src/capabilities.ts   Shared role-aware capability resolution
frontend/src/Architecture.tsx  Interactive partner reference architecture
frontend/src/components.tsx    SVG quadrant + reusable metrics
frontend/src/api.ts            Typed HTTP client
frontend/src/types.ts          UI-facing API shapes
frontend/src/style.css         Responsive compact visual layout
                   |
                   v
src/ai_value_loop/api.py       Thin read-only FastAPI adapter
                   |
                   v
contracts / repository / economics / decisions / lineage (unchanged)
                   |
                   v
                  data/synthetic/
```

`GET /api/bootstrap` validates source files and returns policy, review summaries, original graph nodes and edges, input metadata, snapshot IDs and initial funding totals. `POST /api/scenario` accepts scenario multipliers and review/benefit/input-scoped overrides; the existing engine calculates projections and assessments for all reviews. It validates unknown and invalid inputs, leaves source records unchanged, and rejects overrides of excluded claims. The UI never calculates economic value or investment recommendations independently. It does perform formatting, simple display aggregates, and SVG layout arithmetic. Reloading evidence resets hypotheses and refreshes the complete graph; do that after editing fixtures. There is no writeback or approval endpoint.

`GET /api/microsoft-capabilities` exposes the separate
[illustrative catalog](../data/integrations/microsoft-capabilities.json). Its
native, configurable and custom classifications describe potential capabilities
and mapping effort, not live integrations. Governance depends on supported agent
types, configuration and licensing. Technical evaluations are not accepted work;
cloud charges do not cover all workload costs. Business outcomes do not establish
causality or realized financial value on their own. The catalog is not part of the
bootstrap, scenario response, evidence graph or financial engine.

The portfolio recurring cost sums the displayed reviews. When those reviews span
periods, the metric identifies the latest-workload-review basis and the table shows
each review period.

The React interface loads the catalog separately. Portfolio, Evidence Chain,
Investment Lab and reassessment show compact illustrative pathways with details
on demand. Evidence matching uses the workload, stage, source kind and, for cloud
cost pathways, cost category. A source kind without an explicit catalog mapping
has no pathway shown. Catalog context is not recorded provenance, deployment,
registration or approval. If the optional catalog request fails, the core UI
remains available and the browser console reports the failure.

All applicable products appear as wrapping indicators. Catalog mapping roles
distinguish potential evidence sources, agent platforms, complementary telemetry
and evaluation, data integration, analytics, governance and workflow. Roles are
available in indicator tooltips and accessible labels; expanded details show each
role, mapping contribution and product limitations. Ordering follows these roles
and catalog mapping order, with duplicate IDs removed. Exporting outputs to Foundry
Evaluations from another platform requires a partner adapter; evaluation and
telemetry do not establish business acceptance. Attribution records without a
defensible mapping remain unmapped.

## Reference Architecture

The fifth navigation destination is an illustrative implementation blueprint.
Select a diagram component, then a capability to inspect its catalog contribution,
partner opportunity, limitations and official documentation. The four evidence
inputs feed an optional Fabric integration layer and the common evidence contract.
Governance spans the lifecycle, not the telemetry route. The feedback connector
returns updated evidence from authorized interventions to subsequent decisions.

The workload selector highlights capabilities from the existing catalog mappings,
including intervention capabilities. Selecting a workload also selects its review
in the application; Explore workload evidence opens that review's assessment.
Product details scroll inside the desktop side panel. On small screens, the panel
stacks below the diagram. If the optional catalog is unavailable, the structural
blueprint remains visible with an explicit status and no product pathways.
Tiles retain compact previews; the side panel exposes all relevant products.
Workload mapping notes are collapsed by default to keep the diagram prominent.
Microsoft IQ appears as a separate optional enterprise context band. Work IQ,
Fabric IQ, Foundry IQ and Web IQ can be selected in the product details; these
context capabilities are not added to workload evidence mappings or represented
as an automatic data-routing, validation or financial-attribution service.

The Reference Architecture also includes a Technical Architecture view. Four
boundaries group evidence sources, the optional Fabric data platform, the custom
value engine, and experience and action. Governance spans the diagram, and a
feedback path returns updated evidence to source systems. The separate declarative
topology distinguishes documented, configurable and partner-built connections.
Microsoft IQ is shown in a separate shared-context band above those pathways, not
as a mandatory dependency or data-flow hop. Its four component capabilities are
available in the Evidence Flow product details.
Select a product or connection to open its collapsible details panel; its
connection list provides access to paths not shown on the simplified diagram.
Use the zoom and fit controls, drag the diagram background, or focus it and use
arrow keys to pan. Workload highlighting comes
from the same capability catalog; it does not assert an integration is deployed.
Fabric is optional, cloud exports can include FOCUS-compatible cost data, and
non-cloud costs and authoritative business records require separate integration.
The custom AI Value Loop contract, Python engine, FastAPI and React experience are
not Microsoft products.

The local, unmodified SVG assets come from Microsoft's
[Azure architecture icons](https://learn.microsoft.com/en-us/azure/architecture/icons/)
and [Power Platform icons](https://learn.microsoft.com/en-us/power-platform/guidance/icons).
The Azure pack supplies Foundry, Application Insights, Azure Monitor and Cost
Management; the Power Platform pack supplies Copilot Studio, Agent 365, Dataverse
and Power Automate. Microsoft permits copying, distributing and displaying these
icons in architecture diagrams, training and documentation. Do not crop, rotate,
distort or use them as a logo for a custom product. Other components use neutral
generic symbols. The icons are served locally and do not require external image
requests.

## UI design constraints

- Data/visuals first. One compact synthetic-data indicator; keep necessary scenario and cost-basis distinctions near the relevant data.
- Evidence Chain uses a bounded three-column desktop workspace rather than long stacked panels. Multiple branches and relationships scroll *within* the relevant panel. On small screens the layout stacks.
- Actual graph edges, not fabricated linear arrows. Distinguish shortcuts, visited history and direct links.
- The selected evidence node is recorded data; scenario metrics above it are explicitly projected. Scenario edits never upgrade evidence or authorize expansion.
- Evidence rating and attribution are separate; do not invent a numerical confidence score. Unknown evidence is not plotted as a quadrant point in this starter and remains in the portfolio table.
- Preserve Python as the source of truth. Never reproduce economic formulas or funding policy in TypeScript.

## Validation and known limits

- M7.1 verification: `uv sync`, `uv run python -m ai_value_loop validate` and `uv run pytest -q` passed. All 31 Python tests ran, including the Streamlit navigation test.
- `npm install` and `npm run build` passed, including TypeScript typechecking and the Vite production build. FastAPI and React development servers started successfully. Browser checks confirmed the AI Value Loop title/branding, portfolio, evidence workspace, Investment lab, reassessment, Support margin hypothesis (1.65x projected vs 1.425x recorded) and reset. See [validation notes](validation.md) for preserved invariants and warnings. Event-screen legibility and a full manual walkthrough remain acceptance tasks.
- The API is a local demonstration service. Authentication, authorization, database persistence, deployment, production audit trail and multi-user concurrency are deferred.
- The optional separate annual Sales hypothesis from the original Streamlit UI is not yet ported to React. All five workloads' existing monthly inputs and shared scenario calculations are supported.
- The visual design uses React, TypeScript, SVG and CSS with no chart-library dependency. It is a first implementation, not a pixel-perfect replica of the chat visuals. Browser testing and a focused visual polish pass are the next milestone.

## Work handoff

Use the revised `docs/REACT_WORK_HANDOFF.md` alongside the original `docs/WORK_MASTER_PROMPT.md` and Patrick's PDF. The React handoff supersedes the older statement that React is deferred. Prioritize local UI validation and evidence navigation polish before changing the contract or building additional features.
