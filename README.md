---
title: AI Value Loop
description: Synthetic AI investment evidence-to-decision reference application.
---

**From AI consumption to evidence-driven investment decisions.**

A local Python reference application with React/FastAPI and Streamlit interfaces for a fictional five-workload Contoso portfolio. It connects execution, accepted work, business outcomes, economic value, decisions, proposed interventions, recorded authorization and reassessment. It is a learning and partner-event demonstration, not an investment optimizer or a production product.

AI Value Loop uses the Evidence Chain methodology to represent traceable evidence relationships and support bidirectional navigation. The chain is a branching graph, not a strictly linear sequence. The evidence contract, synthetic data, calculations and decision rules are unchanged. The GitHub repository and local root directory are named `ai-value-loop`.

> Every business, operational, financial and decision record is synthetic. No customer data, real experiment, real invoice, actual authorization, or live Microsoft service connection is included. The December follow-up is a fictional subsequent review, not a forecast or an actual result.

## 1. Get started (Windows PowerShell)

Extract the zip, open PowerShell in the extracted `ai-value-loop` directory, and run:

```powershell
uv sync --python 3.12
uv run python -m ai_value_loop validate
uv run pytest -q
uv run streamlit run app/main.py
```

`uv sync` needs internet or a populated dependency cache. It creates the environment and a lock file on first successful resolution. Python 3.11–3.13 is supported by the project configuration. The Python 3.12 command is a convenient default, not a requirement. No API key, Azure resource, database server or Node.js is required. Open the local URL printed by Streamlit (normally `http://localhost:8501`).

If you prefer standard Python:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e . pytest
.\.venv\Scripts\python.exe -m ai_value_loop validate
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app/main.py
```

If your machine has a port conflict, add `--server.port 8502` to the Streamlit command.

For the preferred React interface, follow [the React setup guide](docs/react-ui.md).
After `uv sync`, start `uv run uvicorn ai_value_loop.api:app --host 127.0.0.1 --port 8000`
in one terminal. In another, run `cd frontend`, `npm install`, `npm run build` and
`npm run dev`. Open <http://127.0.0.1:5173> while the API is running.

### Docker quickstart

With Docker running, build and start the single-container React + FastAPI app
from the repository root:

```powershell
docker build -t ai-value-loop:local .
docker run --rm -p 8080:8000 ai-value-loop:local
```

Open <http://localhost:8080>. See [containerization instructions](docs/containerization.md)
for health checks, troubleshooting and the offline event-demo fallback.

The separate [Microsoft capability catalog](data/integrations/microsoft-capabilities.json)
and `GET /api/microsoft-capabilities` describe illustrative platform and workload
mappings, with Microsoft Learn references and implementation limitations. They do
not assert deployment, registration or integration, and do not change evidence or
economic calculations.

## 2. Explore the demo before reading the code

1. **Portfolio decision:** compare five workloads in the four-quadrant matrix; click/select a bubble and open its evidence, or use the workload picker.
2. **Evidence Chain:** start at the Support decision, follow incoming links to its included financial claims, then to a formula input, outcome or source record. Navigate downstream again using the right-hand links. The stage buttons and record picker are shortcuts; the links represent actual relationships.
3. **Investment lab:** inspect the proposal and adjust a workload-specific assumption (e.g., Support contribution margin). Return to the portfolio and see the changed projected ratio. Reset all hypotheses in the sidebar.
4. **Decision & reassessment:** review $1.7M in proposed funding vs the $2M budget and the separate fictional $300K authorization. Inspect the Support action and subsequent review, then select **Show new evidence in portfolio**. The recorded Support position moves from Optimize to Scale candidate. Other workloads explicitly retain their September reviews.

Read [the guided demo script](docs/demo-storyline.md) for the precise sequence and expected values. The app uses session-only what-if state; it does not write approvals or source evidence back to disk.

## 3. What the initial portfolio teaches

| Workload | Monthly cost | Included economic value | Value / cost | Evidence | Quadrant | Decision implication |
|---|---:|---:|---:|---|---|---|
| Support | $80K | $114K | 1.425x | Strong | Optimize | Improve economics; review after intervention |
| Developer | $45K | $90K | 2.00x | Partial | Investigate | Prove usable engineering capacity, not payroll savings |
| Sales | $48K | $54K | 1.125x | Weak | Reconsider | Bounded proof can still be worthwhile |
| Operations | $30K | $48K | 1.60x | Strong | Scale | Continuity gate blocks expansion pending review |
| Knowledge | $60K | $40K | 0.667x | Partial | Reconsider | Sustain required knowledge service, compare alternatives |

Support follow-up: $70K recurring cost, $138K included economic value, 1.971x, Strong; Scale candidate, **not authorized expansion**. $240K in fictional one-time optimization expense is separately disclosed. See `docs/legacy-migration.md` for changes from the Power BI prototype.

## 4. How the repository is organized

```text
ai-value-loop/
├── README.md
├── pyproject.toml
├── app/main.py                   # Streamlit UI, no core financial rules
├── src/ai_value_loop/
│   ├── api.py                    # FastAPI adapter for the React interface
│   ├── contracts.py              # Pydantic types and local field rules
│   ├── repository.py             # loading, referential and reconciliation checks
│   ├── economics.py              # single source of truth for value calculations
│   ├── decisions.py              # quadrant + gates + candidate recommendation
│   ├── lineage.py                # typed forward and reverse evidence links
│   ├── integration_catalog.py    # independent illustrative capability catalog
│   ├── simulation.py             # separate annual commercial hypothesis
│   ├── visuals.py                # Plotly portfolio matrix
│   └── __main__.py               # validate / export commands
├── frontend/                     # React interface; Python supplies domain outputs
├── data/integrations/            # illustrative Microsoft capability mappings
├── data/synthetic/
│   ├── portfolio.json            # policy and file manifest
│   └── <workload>/               # stable spec + immutable review snapshots
├── schemas/                      # generated JSON Schema for interchange
├── scripts/generate_data.py      # deterministic fixture generator (overwrites fixtures)
├── tests/                        # domain tests + optional local UI smoke test
└── docs/                         # design, contract, demo, migration, next Work prompt
```

**Read in this order:** `docs/project-design.md` → `docs/evidence-contract.md` → `data/synthetic/support/review-2026-09.json` → `economics.py` → `lineage.py`. The UI is replaceable; the contract and domain engine are the enduring artifacts.

## 5. Extend or inspect the data

- Edit a copy of a JSON review or add a new review file and register it in `data/synthetic/portfolio.json`. Keep `workload_id` stable; use a new unique `review_id` and node IDs for a new period. Prefer new snapshots over changing historical evidence.
- Re-run `uv run python -m ai_value_loop validate` and `uv run pytest -q`. The tests include fixture-specific expectations; update expectations only if the corresponding change is deliberate and documented.
- Refresh the Streamlit app. The source records are loaded on each rerun. Changes to evidence can change the baseline decision; changes in the UI are only hypotheses.
- `uv run python scripts/generate_data.py` **overwrites the starter fixture files**. Do not run it after editing evidence unless you intend to reset the data.

### Optional Power BI reuse

```powershell
uv run python -m ai_value_loop export --out exports
```

Import `reviews.csv`, `benefits.csv`, `nodes.csv`, and `links.csv` if you want a Power BI view of the same domain engine. The export is a simple interchange surface, **not** a preconfigured Power BI report or a live connector. Do not sum ratios or mix periods. No `.pbix` is included; preserve the existing report as the fallback.

## 6. Verification and limitations

See [validation notes](docs/validation.md) for the M7.1 rebrand checks. Dependency sync, CLI validation, all 31 Python tests (including Streamlit navigation), and the React typecheck/production build passed. FastAPI and React started successfully; browser checks covered branding, all four React views, a Support margin hypothesis, reset and reassessment. The repository includes Python and frontend dependency lock files.

This is a small reference app: one currency, monthly recurring economics, synthetic batch-level lineage, one fully linked reassessment, manually defined ratings, conservative gate rules, no actual approvals/writeback, no enterprise access controls, no provider integrations, no portfolio optimizer. It deliberately does not claim to reproduce Patrick's full unpublished contract or all Value-to-Action decision rules.
