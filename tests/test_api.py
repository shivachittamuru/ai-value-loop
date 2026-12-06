"""HTTP boundary tests: React consumes existing domain outputs, never recalculates them."""
from fastapi.testclient import TestClient
from evidence_spine.api import app

client = TestClient(app)

def test_bootstrap_contract():
    res = client.get('/api/bootstrap')
    assert res.status_code == 200
    d = res.json()
    assert len(d['initial_ids']) == len(d['latest_ids']) == 5
    assert len(d['reviews']) == 6
    nodes = {n['id']:n for n in d['nodes']}
    assert len(nodes) == 237 and len(d['edges']) == 343
    assert all(e['source'] in nodes and e['target'] in nodes for e in d['edges'])
    assert d['funding'] == {'proposed':1700000,'authorized':300000}
    for r in d['reviews']:
        assert nodes[r['review_id']+':assessment']['detail']['benefit_to_cost'] == r['economics']['benefit_to_cost']
        assert r['projection']['ratio'] == r['economics']['benefit_to_cost']

def test_workload_scenario_round_trip():
    initial=client.get('/api/bootstrap').json()
    target='support:2026-09'
    claim='support:2026-09:benefit-contribution'
    res=client.post('/api/scenario',json={'overrides':{target:{claim:{'margin':.8}}}})
    assert res.status_code == 200
    by_id={r['review_id']:r for r in res.json()['reviews']}
    r=by_id[target]
    assert r['projection']['benefit']==132000
    assert r['projection']['ratio']==1.65
    assert r['economics']['benefit_to_cost']==1.425
    assert r['economics']['evidence_rating']=='Strong'
    assert r['projected_assessment']['quadrant']=='Scale'
    assert r['projected_assessment']['expansion_eligible'] is False
    assert r['decision']['authorized_funding']==300000
    assert all(not x['projection']['active'] for k,x in by_id.items() if k!=target)
    assert client.get('/api/bootstrap').json()==initial

def test_invalid_scenarios_rejected():
    for body in [{'cost_multiplier':0},{'overrides':{'bad':{}}},{'overrides':{'support:2026-09':{'support:2026-09:benefit-contribution':{'margin':2}}}}]:
        assert client.post('/api/scenario',json=body).status_code==422

def test_reassessment_and_control_are_preserved():
    d=client.get('/api/bootstrap').json(); by_id={r['review_id']:r for r in d['reviews']}
    old=by_id['support:2026-09']; new=by_id['support:2026-12']
    assert new['reassessment']['previous_review_id']==old['review_id']
    assert any(e['source']==new['reassessment']['action_id'] and e['target']==new['reassessment']['id'] for e in d['edges'])
    assert new['assessment']['recommended_action']=='Scale candidate'
    ops=by_id['operations:2026-09']; assert ops['assessment']['quadrant']=='Scale' and not ops['assessment']['expansion_eligible']
