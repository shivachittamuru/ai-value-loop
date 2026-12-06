# React interface — v0.2 starter

The original Streamlit UI is preserved. React is the preferred demo interface going forward. This is an additive UI change: the v2 evidence contract, JSON datasets, lineage graph, financial calculations, decision rules, and authorization records are unchanged.

## Start locally (Windows PowerShell)

Requirements: Python 3.11–3.13 (3.12 recommended), uv, Node.js 22, npm. Use the repository root (the directory with `pyproject.toml`).

### Terminal 1 — Python engine and API

For the complete v0.2 ZIP, dependencies are already declared:

```powershell
uv sync --python 3.12
uv run pytest -q
uv run uvicorn evidence_spine.api:app --host 127.0.0.1 --port 8000
```

For the additive overlay ZIP, copy its contents into your existing repository root, then first run:

```powershell
uv add "fastapi>=0.115,<1" "uvicorn>=0.30,<1"
uv add --dev "httpx>=0.27,<1"
```

Then run the commands above. The overlay intentionally does not replace `pyproject.toml`, your synthetic data, original README, or the domain modules. Review `git diff` before committing. The API can be inspected at http://127.0.0.1:8000/docs.

### Terminal 2 — React

From the repository root:

```powershell
cd frontend
npm install
npm run build
npm run dev
```

Open http://127.0.0.1:5173. Keep the API terminal running. Vite proxies `/api` to port 8000. Both development servers bind only to localhost. If a port is occupied, stop the existing process or update `frontend/vite.config.ts` and the API launch command together. No cloud credentials, database, or Azure provisioning are needed. Commit the generated `frontend/package-lock.json` after the local install/build succeeds; do not commit `node_modules` or `dist`.

## Three-minute Support Agent walkthrough

1. **Portfolio:** select Support (1.43×, Strong, Optimize) and click Explore evidence. The portfolio displays an initial $263K monthly recurring cost, five workloads and $1.7M in proposals. Quadrants are not funding approvals: Operations has a Scale quadrant but unresolved continuity controls.
2. **Evidence spine:** the selected record is centered, direct supporting records are left, downstream implications are right. Click the included **Incremental sales contribution** value card ($54K). Click its revenue/margin inputs to inspect their source, or select its linked outcome (eligible service-to-sales conversion, 11% → 13%). Navigate further upstream to 38,000 accepted cases and 145M tokens. The lower directional buttons follow a prioritized *direct* relationship; side cards let you choose any direct relationship. Previous record returns along your visited path. Stage shortcuts and record selectors provide optional jumps; those jumps are not asserted as graph edges.
3. **Forward navigation:** use downstream cards to traverse work → outcome → value → assessment → proposal → authorized decision → action → subsequent review. The December reassessment is linked across periods to the September action. Use **Cost basis** to see recurring cost components. Source details/JSON are collapsed by default. A selected source may have no upstream link, which is expected.
4. **Investment lab:** select the Support September review. Change Finance contribution margin from 60% to 80%, click Apply to portfolio, then View on matrix. Python returns $132K projected benefit / $80K cost = 1.65× and a hypothetical Scale quadrant; recorded evidence and authorization do not change. Reset hypotheses from the footer before reviewing recorded results.
5. **Reassessment:** compare September and December Support reviews (1.425× → 1.9714×); inspect the original action lineage. Click Show new evidence on matrix. This clears hypotheses, switches to the latest available reviews and selects Support. The other four workloads retain September evidence and the view is explicitly mixed-period. One-time project cost is disclosed separately; the recurring ratio is not project ROI.

## Architecture

```text
frontend/src/main.tsx          Shared UI state; four views
frontend/src/Evidence.tsx      Record-level graph navigation
frontend/src/components.tsx    SVG quadrant + reusable metrics
frontend/src/api.ts            Typed HTTP client
frontend/src/types.ts          UI-facing API shapes
frontend/src/style.css         Responsive compact visual layout
                   |
                   v
src/evidence_spine/api.py       Thin read-only FastAPI adapter
                   |
                   v
contracts / repository / economics / decisions / lineage (unchanged)
                   |
                   v
                  data/synthetic/
```

`GET /api/bootstrap` validates source files and returns policy, review summaries, original graph nodes and edges, input metadata, snapshot IDs and initial funding totals. `POST /api/scenario` accepts scenario multipliers and review/benefit/input-scoped overrides; the existing engine calculates projections and assessments for all reviews. It validates unknown and invalid inputs, leaves source records unchanged, and rejects overrides of excluded claims. The UI never calculates economic benefits or investment recommendations independently. It does perform formatting, simple display aggregates, and SVG layout arithmetic. Reloading evidence resets hypotheses and refreshes the complete graph; do that after editing fixtures. There is no writeback or approval endpoint.

## UI design constraints

- Data/visuals first. One compact synthetic-data indicator; keep necessary scenario and cost-basis distinctions near the relevant data.
- Evidence spine uses a bounded three-column desktop workspace rather than long stacked panels. More relationships scroll *within* the relevant panel. On small screens the layout stacks.
- Actual graph edges, not fabricated linear arrows. Distinguish shortcuts, visited history and direct links.
- The selected evidence node is recorded data; scenario metrics above it are explicitly projected. Scenario edits never upgrade evidence or authorize expansion.
- Evidence rating and attribution are separate; do not invent a numerical confidence score. Unknown evidence is not plotted as a quadrant point in this starter and remains in the portfolio table.
- Preserve Python as the source of truth. Never reproduce economic formulas or funding policy in TypeScript.

## Validation and known limits

- Original domain tests and four new HTTP boundary tests passed: 30 passed, one original Streamlit smoke test skipped (unavailable dependency).
- TypeScript/TSX files passed a syntax transpilation check with the installed TypeScript compiler. This is not a full typecheck or React build. npm registry DNS/network access was unavailable in the creation environment, so dependency install, Vite build, browser rendering, responsiveness and user navigation remain unverified. Run `npm install` and `npm run build` locally and follow the walkthrough above.
- The API is a local demonstration service. Authentication, authorization, database persistence, deployment, production audit trail and multi-user concurrency are deferred.
- The optional separate annual Sales hypothesis from the original Streamlit UI is not yet ported to React. All five workloads' existing monthly inputs and shared scenario calculations are supported.
- The visual design uses React, TypeScript, SVG and CSS with no chart-library dependency. It is a first implementation, not a pixel-perfect replica of the chat visuals. Browser testing and a focused visual polish pass are the next milestone.

## Work handoff

Use the revised `docs/REACT_WORK_HANDOFF.md` alongside the original `docs/WORK_MASTER_PROMPT.md` and Patrick's PDF. The React handoff supersedes the older statement that React is deferred. Prioritize local UI validation and evidence navigation polish before changing the contract or building additional features.
