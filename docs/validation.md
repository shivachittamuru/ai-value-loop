---
title: AI Value Loop Build Verification
description: M7.1 rebrand validation results and remaining manual acceptance checks.
---

## M7.1 verification

Executed locally on Windows for the AI Value Loop rebrand:

- `uv sync`: PASS; installs the renamed `ai-value-loop` distribution
- `uv run python -m ai_value_loop validate`: PASS; 5 workload specifications, 6 reviews, 237 navigable nodes, 343 typed links
- `uv run pytest -q`: PASS; 31 passed, including Streamlit navigation through all four views
- `npm install` from `frontend`: PASS
- `npm run build` from `frontend`: PASS; TypeScript typecheck and Vite production build
- `uv run python -m ai_value_loop --help`: PASS; AI Value Loop CLI metadata
- `uv run python -m compileall -q app src scripts`: PASS
- FastAPI startup via `uv run uvicorn ai_value_loop.api:app --host 127.0.0.1 --port 8000`: PASS; OpenAPI title and bootstrap endpoint verified
- React startup via `npm run dev`: PASS; HTTP readiness and browser rendering verified

Browser checks confirmed the `Contoso | AI Value Loop` title and visible AI Value Loop brand, portfolio, Evidence spine workspace, Investment lab and reassessment. Changing Support contribution margin from 60% to 80% returned a 1.65x projected ratio while retaining the 1.425x recorded ratio and $300K authorization. Reset restored the initial position. Showing the subsequent review displayed the 1.97x Support position and mixed-period disclosure. Temporary verification servers were stopped afterward.

## Preservation and reference audit

The contract, economics, decisions, lineage, repository, simulation and visuals modules are unchanged apart from their package directory. Synthetic datasets, JSON schemas, the evidence contract documentation and fixture generator were not modified or regenerated.

Before/after fingerprints matched for the bootstrap response, Support margin scenario response, invalid-scenario response and OpenAPI document (excluding the intended application title change). Python and npm dependency locks changed only their project names; dependency versions were preserved.

No stale Python package imports, module launch commands or application branding remain. Evidence Spine references intentionally describe the methodology, evidence navigation or source material. The `ai-evidence-spine` repository/root-directory references remain intentional until a separate rename is approved.

## Warnings and limitations

Pytest emitted one existing Starlette/httpx deprecation warning. npm reported an unapproved esbuild install script; the typecheck and Vite build still succeeded. No dependency upgrades or script approvals were made as part of the rebrand.

No Azure/Agent 365/Foundry/Power BI integration or live source data was tested. Streamlit interaction compatibility was verified with AppTest, not a live Streamlit browser session. A full event-screen acceptance walkthrough remains manual. No commit or push was performed.

## Manual local acceptance checklist

- [x] `uv sync` completes and `uv run pytest -q` includes the Streamlit UI smoke test.
- [ ] Portfolio opens with five workloads and expected ratio table; both quadrant thresholds align. Selecting a point or the fallback picker opens the correct workload.
- [ ] Navigate from Support assessment to a value claim, input source, and back downstream; correct IDs and period preserved. Inspect outcome → accepted work → execution.
- [ ] Change Support margin only from .60 to .80 in Investment lab; portfolio projected ratio changes to 1.65x; recorded ratio stays 1.425x; approval/evidence unchanged. Reset.
- [ ] Inspect Operations continuity gate; expansion remains blocked despite Scale quadrant.
- [ ] Inspect Knowledge service requirement; Sustain is not an automatic approval to expand AI.
- [ ] Verify budget register: $2M available, $1.7M proposals, $300K unallocated if accepted, $300K recorded fictional authorization.
- [ ] Follow Support's subsequent review back to prior action; display new portfolio review with mixed-period warning and 1.971x Support ratio.
- [ ] Verify sales annual hypothesis is separate from monthly evidence and does not alter the chart.
- [ ] Check visual legibility at the actual event screen resolution; retain existing Power BI as fallback.
