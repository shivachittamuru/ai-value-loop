"""HTTP boundary tests: React consumes existing domain outputs, never recalculates them."""
from pathlib import Path
from fastapi.testclient import TestClient
from ai_value_loop import api
from ai_value_loop.api import app

client = TestClient(app)


def frontend_build(path: Path):
    assets = path / 'assets'
    icons = path / 'architecture-icons'
    assets.mkdir(parents=True)
    icons.mkdir()
    (path / 'index.html').write_text(
        '<script type="module" src="/assets/app.js"></script><link rel="stylesheet" href="/assets/app.css">',
        encoding='utf-8',
    )
    (assets / 'app.js').write_text('app', encoding='utf-8')
    (assets / 'app.css').write_text('style', encoding='utf-8')
    (icons / 'foundry.svg').write_text('<svg/>', encoding='utf-8')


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


def test_frontend_assets_and_spa_routes_do_not_shadow_api(monkeypatch, tmp_path):
    frontend_build(tmp_path)
    monkeypatch.setattr(api, 'FRONTEND_DIST', tmp_path)

    assert client.get('/').text == (tmp_path / 'index.html').read_text(encoding='utf-8')
    assert client.get('/assets/app.js').text == 'app'
    assert client.get('/architecture-icons/foundry.svg').text == '<svg/>'
    assert client.get('/portfolio/support').text == (tmp_path / 'index.html').read_text(encoding='utf-8')
    assert client.get('/api/unknown').status_code == 404
    assert client.get('/api/unknown').headers['content-type'].startswith('application/json')
    assert client.post('/api/bootstrap').status_code == 405
    assert client.get('/api/bootstrap').status_code == 200
    assert client.get('/api/microsoft-capabilities').status_code == 200


def test_health_endpoints_require_frontend_assets_and_evidence_but_not_optional_catalog(monkeypatch, tmp_path):
    frontend_build(tmp_path)
    monkeypatch.setattr(api, 'FRONTEND_DIST', tmp_path)

    def unavailable_catalog():
        raise FileNotFoundError('optional catalog is absent')

    monkeypatch.setattr(api, 'load_catalog', unavailable_catalog)
    assert client.get('/health/live').json() == {'status':'ok'}
    assert client.get('/health/ready').json() == {'status':'ready'}

    monkeypatch.setattr(api, 'DATA', tmp_path / 'missing-data')
    not_ready = client.get('/health/ready')
    assert not_ready.status_code == 503
    assert str(tmp_path) not in not_ready.text


def test_missing_frontend_build_does_not_break_local_api(monkeypatch, tmp_path):
    monkeypatch.setattr(api, 'FRONTEND_DIST', tmp_path / 'missing-build')

    assert client.get('/').status_code == 404
    assert client.get('/health/live').status_code == 200
    assert client.get('/api/bootstrap').status_code == 200
    not_ready = client.get('/health/ready')
    assert not_ready.status_code == 503
    assert str(tmp_path) not in not_ready.text
