"""Validate illustrative mappings independently of the domain contract."""
from copy import deepcopy

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from ai_value_loop.api import app
from ai_value_loop.integration_catalog import CapabilityCatalog, load_catalog


client = TestClient(app)


def test_catalog_endpoint_and_evidence_references():
    before = client.get('/api/bootstrap').json()
    response = client.get('/api/microsoft-capabilities')
    assert response.status_code == 200
    catalog = CapabilityCatalog.model_validate(response.json())
    assert catalog == load_catalog()
    assert client.post('/api/microsoft-capabilities').status_code == 405
    assert client.get('/api/bootstrap').json() == before

    reviews = {review['review_id']: review for review in before['reviews']}
    nodes = {node['id']: node for node in before['nodes']}
    assert {mapping.workload_id for mapping in catalog.workloads} == {
        review['workload_id'] for review in reviews.values()
    }
    mapped_proposals = set()
    for workload in catalog.workloads:
        review_ids = {key for key, review in reviews.items() if review['workload_id'] == workload.workload_id}
        stages = {node['stage'] for node in nodes.values() if node['review_id'] in review_ids}
        for mapping in workload.evidence_mappings:
            assert set(mapping.evidence_types) <= stages
            sources = [node for node in nodes.values() if node['review_id'] in review_ids and node['stage'] == 'Source evidence']
            costs = [node for node in nodes.values() if node['review_id'] in review_ids and node['stage'] == 'Cost']
            assert set(mapping.source_kinds) <= {node['detail']['kind'] for node in sources}
            assert set(mapping.cost_categories) <= {node['detail']['category'] for node in costs}
        for intervention in workload.interventions:
            assert intervention.review_id in review_ids
            assert intervention.proposal_id == reviews[intervention.review_id]['opportunity']['id']
            assert nodes[intervention.proposal_id]['stage'] == 'Proposal'
            mapped_proposals.add(intervention.proposal_id)
    assert mapped_proposals == {review['opportunity']['id'] for review in reviews.values()}


def test_microsoft_iq_context_capabilities_are_separate_and_documented():
    catalog = load_catalog()
    capabilities = {item.id: item for item in catalog.capabilities}
    iq_ids = {'microsoft-iq', 'work-iq', 'fabric-iq', 'foundry-iq', 'web-iq'}

    assert iq_ids <= capabilities.keys()
    assert {capabilities[item].category for item in iq_ids} == {'Enterprise context'}
    assert capabilities['microsoft-iq'].product == 'Microsoft IQ'
    assert all(capabilities[item].evidence_types == ['Workload'] for item in iq_ids)
    assert all(capabilities[item].documentation[0].startswith('https://learn.microsoft.com/en-us/') for item in iq_ids)
    assert all('financial' in capabilities[item].limitations.lower() for item in iq_ids)
    assert all(
        item not in {mapping.capability_id for workload in catalog.workloads for mapping in workload.evidence_mappings}
        for item in iq_ids
    )


@pytest.mark.parametrize('mutation', [
    'duplicate_capability', 'duplicate_workload', 'unknown_capability',
    'unknown_stage', 'unsupported_stage', 'duplicate_proposal', 'non_microsoft_docs',
    'source_without_stage', 'cost_without_stage', 'duplicate_source_kind', 'invalid_role', 'missing_role',
])
def test_catalog_rejects_invalid_structure_and_references(mutation):
    data = deepcopy(load_catalog().model_dump())
    workload = data['workloads'][0]
    if mutation == 'duplicate_capability':
        data['capabilities'].append(deepcopy(data['capabilities'][0]))
    elif mutation == 'duplicate_workload':
        data['workloads'].append(deepcopy(workload))
    elif mutation == 'unknown_capability':
        workload['deployment']['capability_id'] = 'missing'
    elif mutation == 'unknown_stage':
        workload['evidence_mappings'][0]['evidence_types'] = ['Not a stage']
    elif mutation == 'unsupported_stage':
        workload['evidence_mappings'][0]['evidence_types'] = ['Value']
    elif mutation == 'duplicate_proposal':
        workload['interventions'].append(deepcopy(workload['interventions'][0]))
    elif mutation == 'non_microsoft_docs':
        data['capabilities'][0]['documentation'] = ['https://example.com/']
    elif mutation == 'source_without_stage':
        workload['evidence_mappings'][1]['evidence_types'] = ['Execution']
    elif mutation == 'cost_without_stage':
        workload['evidence_mappings'][0]['cost_categories'] = ['model']
    elif mutation == 'duplicate_source_kind':
        workload['evidence_mappings'][1]['source_kinds'] = ['Execution', 'Execution']
    elif mutation == 'invalid_role':
        workload['evidence_mappings'][0]['role'] = 'actual provenance'
    elif mutation == 'missing_role':
        del workload['evidence_mappings'][0]['role']
    with pytest.raises(ValidationError):
        CapabilityCatalog.model_validate(data)
