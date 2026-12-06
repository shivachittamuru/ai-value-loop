# Build verification

Executed in the build environment (Python 3.13.5, Pydantic 2.13.5, Plotly 6.5.2, pandas 2.2.3):

- Deterministic fixture generation.
- `PYTHONPATH=src python -m evidence_spine validate`: PASS — 5 workload specifications, 6 reviews, 237 navigable nodes, 343 typed links.
- `pytest -q`: 26 passed, 1 skipped. Tests cover economic calculations, workload distribution, claim overlap, source reconciliation, invalid references and units, causal claim validation, scenario isolation, gating/authorization, reassessment, graph traversal in both directions, Plotly chart serialization and the annual sales model.
- `python -m compileall -q app src scripts`: PASS.

## Not verified in this environment

Streamlit was not preinstalled and the package index could not be reached (DNS/network unavailable). No live Streamlit server or browser-rendered UI was tested. The optional `tests/test_ui.py` was skipped for that reason. An actual local `uv sync`, dependency lock creation, UI smoke test and manual interaction test remain required. No uv.lock is bundled. No Azure/Agent 365/Foundry/Power BI integration or live source data was tested.

## Manual local acceptance checklist

- [ ] `uv sync` completes and `uv run pytest -q` includes UI smoke test. If Streamlit changes cause an API issue, capture the exact version and exception.
- [ ] Portfolio opens with five workloads and expected ratio table; both quadrant thresholds align. Selecting a point or the fallback picker opens the correct workload.
- [ ] Navigate from Support assessment to a benefit, input source, and back downstream; correct IDs and period preserved. Inspect outcome → accepted work → execution.
- [ ] Change Support margin only from .60 to .80 in Investment lab; portfolio projected ratio changes to 1.65x; recorded ratio stays 1.425x; approval/evidence unchanged. Reset.
- [ ] Inspect Operations continuity gate; expansion remains blocked despite Scale quadrant.
- [ ] Inspect Knowledge service requirement; Sustain is not an automatic approval to expand AI.
- [ ] Verify budget register: $2M available, $1.7M proposals, $300K unallocated if accepted, $300K recorded fictional authorization.
- [ ] Follow Support's subsequent review back to prior action; display new portfolio review with mixed-period warning and 1.971x Support ratio.
- [ ] Verify sales annual hypothesis is separate from monthly evidence and does not alter the chart.
- [ ] Check visual legibility at the actual event screen resolution; retain existing Power BI as fallback.
