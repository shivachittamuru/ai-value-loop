"""Read-only HTTP adapter for the React demo; all domain rules stay in Python."""
from dataclasses import asdict
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field
from .repository import load_portfolio, snapshot, resolve_input
from .economics import calculate, project, Scenario, RANK
from .decisions import assess
from .lineage import EvidenceChain
from .integration_catalog import CapabilityCatalog, load_catalog

DATA = Path(__file__).resolve().parents[2] / 'data' / 'synthetic'
app = FastAPI(title='AI Value Loop', version='0.2.0')
app.add_middleware(CORSMiddleware, allow_origins=['http://localhost:5173','http://127.0.0.1:5173'], allow_methods=['GET','POST'], allow_headers=['Content-Type'])

@app.get('/api/microsoft-capabilities', response_model=CapabilityCatalog)
def microsoft_capabilities():
    return load_catalog()

class ScenarioRequest(BaseModel):
    model_config = ConfigDict(extra='forbid', allow_inf_nan=False)
    cost_multiplier: float = Field(default=1, ge=.5, le=1.5)
    benefit_multiplier: float = Field(default=1, ge=.5, le=2)
    overrides: dict[str, dict[str, dict[str, float]]] = Field(default_factory=dict)


def rows(p, request):
    specs = {s.workload_id:s for s in p.specs}
    if not set(request.overrides) <= {r.review_id for r in p.reviews}:
        raise ValueError('Unknown review override')
    result = []
    for r in p.reviews:
        s = specs[r.workload_id]
        e = calculate(r)
        overrides = request.overrides.get(r.review_id, {})
        if not set(overrides) <= {b.id for b in r.benefits if b.included}:
            raise ValueError('Override must target an included benefit')
        projected = project(r, Scenario(request.cost_multiplier, request.benefit_multiplier, overrides))
        result.append({'review_id': r.review_id, 'workload_id': r.workload_id, 'name':s.name, 'period':r.period,
            'economics':asdict(e), 'assessment':asdict(assess(s,r,p.policy)), 'projection':asdict(projected),
            'projected_assessment':asdict(assess(s,r,p.policy,projected)), 'rating_position':RANK[e.evidence_rating],
            'opportunity':r.opportunity.model_dump(mode='json'), 'decision':r.decision.model_dump(mode='json') if r.decision else None,
            'reassessment':r.reassessment.model_dump(mode='json') if r.reassessment else None,
            'inputs':[{'benefit_id':b.id,'label':b.label,'formula':next(x.formula for x in e.benefits if x.benefit_id==b.id),
                'fields':[{'key':k,'label':v.label,'unit':v.unit,'source_id':v.source_id,'value':resolve_input(r,v)} for k,v in b.inputs.items()]} for b in r.benefits if b.included]})
    return result

@app.get('/api/bootstrap')
def bootstrap():
    p = load_portfolio(DATA)
    evidence_chain = EvidenceChain(p)
    initial = snapshot(p, False)
    return {'policy':p.policy.model_dump(mode='json'), 'initial_ids':[r.review_id for r in initial], 'latest_ids':[r.review_id for r in snapshot(p,True)],
        'reviews':rows(p,ScenarioRequest()), 'nodes':[asdict(n) for n in evidence_chain.nodes.values()], 'edges':[asdict(e) for e in evidence_chain.edges],
        'funding':{'proposed':sum(r.opportunity.proposed_funding for r in initial), 'authorized':sum(r.decision.authorized_funding for r in initial if r.decision and r.decision.status=='Authorized')}}

@app.post('/api/scenario')
def scenario(request:ScenarioRequest):
    try:
        p = load_portfolio(DATA)
        return {'reviews':rows(p,request)}
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
