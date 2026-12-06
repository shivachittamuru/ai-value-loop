# AI Evidence Spine

**From AI consumption to evidence-driven investment decisions.**

A local Python + Streamlit reference application for a fictional five-workload Contoso portfolio. It connects execution, accepted work, business outcomes, economic benefits, decisions, proposed interventions, recorded authorization and reassessment. It is a learning and partner-event demonstration, not an investment optimizer or a production product.

> Every business, operational, financial and decision record is synthetic. No customer data, real experiment, real invoice, actual authorization, or live Microsoft service connection is included. The December follow-up is a fictional subsequent review, not a forecast or an actual result.

## 1. Get started (Windows PowerShell)

Extract the zip, open PowerShell in the extracted `ai-evidence-spine` directory, and run:

```powershell
uv sync --python 3.12
uv run python -m evidence_spine validate
uv run pytest -q
uv run streamlit run app/main.py
```

`uv sync` needs internet or a populated dependency cache. It creates the environment and a lock file on first successful resolution. Python 3.11–3.13 is supported by the project configuration. The Python 3.12 command is a convenient default, not a requirement. No API key, Azure resource, database server or Node.js is required. Open the local URL printed by Streamlit (normally `http://localhost:8501`).

If you prefer standard Python:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e . pytest
.\.venv\Scripts\python.exe -m evidence_spine validate
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app/main.py
```

If your machine has a port conflict, add `--server.port 8502` to the Streamlit command.

## 2. Explore the demo before reading the code

1. **Portfolio decision:** compare five workloads in the four-quadrant matrix; click/select a bubble and open its evidence, or use the workload picker.
2. **Evidence spine:** start at the Support decision, follow incoming links to its included financial claims, then to a formula input, outcome or source record. Navigate downstream again using the right-hand links. The stage buttons and record picker are shortcuts; the links represent actual relationships.
3. **Investment lab:** inspect the proposal and adjust a workload-specific assumption (e.g., Support contribution margin). Return to the portfolio and see the changed projected ratio. Reset all hypotheses in the sidebar.
4. **Decision & reassessment:** review $1.7M in proposed funding vs the $2M budget and the separate fictional $300K authorization. Inspect the Support action and subsequent review, then select **Show new evidence in portfolio**. The recorded Support position moves from Optimize to Scale candidate. Other workloads explicitly retain their September reviews.

Read [the guided demo script](docs/demo-storyline.md) for the precise sequence and expected values. The app uses session-only what-if state; it does not write approvals or source evidence back to disk.

## 3. What the initial portfolio teaches

| Workload | Monthly cost | Included benefit | Ratio | Evidence | Quadrant | Decision implication |
|---|---:|---:|---:|---|---|---|
| Support | $80K | $114K | 1.425x | Strong | Optimize | Improve economics; review after intervention |
| Developer | $45K | $90K | 2.00x | Partial | Investigate | Prove usable engineering capacity, not payroll savings |
| Sales | $48K | $54K | 1.125x | Weak | Reconsider | Bounded proof can still be worthwhile |
| Operations | $30K | $48K | 1.60x | Strong | Scale | Continuity gate blocks expansion pending review |
| Knowledge | $60K | $40K | 0.667x | Partial | Reconsider | Sustain required knowledge service, compare alternatives |

Support follow-up: $70K recurring cost, $138K included benefit, 1.971x, Strong; Scale candidate, **not authorized expansion**. $240K in fictional one-time optimization expense is separately disclosed. See `docs/legacy-migration.md` for changes from the Power BI prototype.

## 4. How the repository is organized

```text
ai-evidence-spine/
├── README.md
├── pyproject.toml
├── app/main.py                   # Streamlit UI, no core financial rules
├── src/evidence_spine/
│   ├── contracts.py              # Pydantic types and local field rules
│   ├── repository.py             # loading, referential and reconciliation checks
│   ├── economics.py              # single source of truth for benefit calculations
│   ├── decisions.py              # quadrant + gates + candidate recommendation
│   ├── lineage.py                # typed forward and reverse evidence links
│   ├── simulation.py             # separate annual commercial hypothesis
│   ├── visuals.py                # Plotly portfolio matrix
│   └── __main__.py               # validate / export commands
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
- Re-run `uv run python -m evidence_spine validate` and `uv run pytest -q`. The tests include fixture-specific expectations; update expectations only if the corresponding change is deliberate and documented.
- Refresh the Streamlit app. The source records are loaded on each rerun. Changes to evidence can change the baseline decision; changes in the UI are only hypotheses.
- `uv run python scripts/generate_data.py` **overwrites the starter fixture files**. Do not run it after editing evidence unless you intend to reset the data.

### Optional Power BI reuse

```powershell
uv run python -m evidence_spine export --out exports
```

Import `reviews.csv`, `benefits.csv`, `nodes.csv`, and `links.csv` if you want a Power BI view of the same domain engine. The export is a simple interchange surface, **not** a preconfigured Power BI report or a live connector. Do not sum ratios or mix periods. No `.pbix` is included; preserve the existing report as the fallback.

### Create your own private GitHub repo

After testing locally, with GitHub CLI authenticated as the intended account:

```powershell
git init -b main
git add .
git commit -m "Initialize AI evidence spine reference application"
gh auth status
gh repo create ai-evidence-spine --private --source=. --remote=origin --push
```

The zip is not a clone and does not contain `.git` history. Keep it private initially and confirm organizational IP / publication requirements. Do not commit internal PDFs or presentation decks without appropriate permission.

## 6. Verification and limitations

See [validation notes](docs/validation.md). The domain engine, graph, Plotly figure serialization and Python syntax were tested in the build environment. Streamlit could not be installed there because package-network access was unavailable, so live browser rendering and Streamlit interaction tests still need to be verified locally. The included UI smoke test runs when Streamlit is installed. No `uv.lock` is included for the same reason.

This is a small reference app: one currency, monthly recurring economics, synthetic batch-level lineage, one fully linked reassessment, manually defined ratings, conservative gate rules, no actual approvals/writeback, no enterprise access controls, no provider integrations, no portfolio optimizer. It deliberately does not claim to reproduce Patrick's full unpublished contract or all Value-to-Action decision rules.
