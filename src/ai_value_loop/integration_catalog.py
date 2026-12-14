"""Illustrative Microsoft capabilities, separate from the evidence contract."""
import json
from pathlib import Path
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator

CATALOG = Path(__file__).resolve().parents[2] / "data" / "integrations" / "microsoft-capabilities.json"
EvidenceType = Literal[
    "Workload", "Source evidence", "Execution", "Accepted work", "Cost", "Outcome",
    "Value", "Control", "Dependency", "Decision", "Proposal", "Authorized decision",
    "Action", "Reassessment", "Consumption", "Human effort",
]
IntegrationKind = Literal["native", "configurable", "custom"]
Identifier = str


class CatalogModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Capability(CatalogModel):
    id: Identifier = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    product: str = Field(min_length=1)
    category: str = Field(min_length=1)
    contribution: str = Field(min_length=1)
    evidence_types: list[EvidenceType] = Field(min_length=1)
    capability_kind: IntegrationKind
    limitations: str = Field(min_length=1)
    partner_opportunity: str = Field(min_length=1)
    documentation: list[str] = Field(min_length=1)

    @model_validator(mode="after")
    def check_references(self):
        if len(set(self.evidence_types)) != len(self.evidence_types):
            raise ValueError(f"Duplicate evidence type in {self.id}")
        if any(not url.startswith("https://learn.microsoft.com/") for url in self.documentation):
            raise ValueError(f"Documentation for {self.id} must use Microsoft Learn")
        return self


class Deployment(CatalogModel):
    capability_id: Identifier
    rationale: str = Field(min_length=1)


class Governance(CatalogModel):
    capability_ids: list[Identifier] = Field(min_length=1)
    note: str = Field(min_length=1)


class EvidenceMapping(CatalogModel):
    capability_id: Identifier
    role: Literal["primary", "platform", "telemetry", "evaluation", "integration", "analytics", "governance", "workflow"]
    evidence_types: list[EvidenceType] = Field(min_length=1)
    integration_kind: IntegrationKind
    note: str = Field(min_length=1)
    source_kinds: list[str] = Field(default_factory=list)
    cost_categories: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def check_context_filters(self):
        if self.source_kinds and "Source evidence" not in self.evidence_types:
            raise ValueError("Source kinds require a Source evidence mapping")
        if self.cost_categories and "Cost" not in self.evidence_types:
            raise ValueError("Cost categories require a Cost mapping")
        for values in (self.source_kinds, self.cost_categories):
            if any(not value for value in values) or len(values) != len(set(values)):
                raise ValueError("Context filters must contain unique nonempty values")
        return self


class InterventionMapping(CatalogModel):
    review_id: str = Field(min_length=1)
    proposal_id: str = Field(min_length=1)
    capability_ids: list[Identifier] = Field(min_length=1)
    note: str = Field(min_length=1)


class WorkloadMapping(CatalogModel):
    workload_id: Identifier = Field(pattern=r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
    deployment: Deployment
    governance: Governance
    evidence_mappings: list[EvidenceMapping] = Field(min_length=1)
    interventions: list[InterventionMapping] = Field(min_length=1)


class CapabilityCatalog(CatalogModel):
    version: Literal["1.0"]
    disclaimer: str = Field(min_length=1)
    capabilities: list[Capability] = Field(min_length=1)
    workloads: list[WorkloadMapping] = Field(min_length=1)

    @model_validator(mode="after")
    def check_links(self):
        capabilities = {item.id: item for item in self.capabilities}
        if len(capabilities) != len(self.capabilities):
            raise ValueError("Duplicate capability ID")
        if len({item.workload_id for item in self.workloads}) != len(self.workloads):
            raise ValueError("Duplicate workload mapping")
        for workload in self.workloads:
            ids = [workload.deployment.capability_id, *workload.governance.capability_ids]
            ids += [mapping.capability_id for mapping in workload.evidence_mappings]
            ids += [capability_id for intervention in workload.interventions for capability_id in intervention.capability_ids]
            unknown = set(ids) - capabilities.keys()
            if unknown:
                raise ValueError(f"Unknown capabilities for {workload.workload_id}: {sorted(unknown)}")
            if len({m.capability_id for m in workload.evidence_mappings}) != len(workload.evidence_mappings):
                raise ValueError(f"Duplicate evidence mapping for {workload.workload_id}")
            if len({i.proposal_id for i in workload.interventions}) != len(workload.interventions):
                raise ValueError(f"Duplicate proposal mapping for {workload.workload_id}")
            for mapping in workload.evidence_mappings:
                if len(set(mapping.evidence_types)) != len(mapping.evidence_types):
                    raise ValueError(f"Duplicate evidence mapping type for {mapping.capability_id}")
                if not set(mapping.evidence_types) <= set(capabilities[mapping.capability_id].evidence_types):
                    raise ValueError(f"Unsupported evidence mapping type for {mapping.capability_id}")
        return self


def load_catalog(*, cowork: bool = False) -> CapabilityCatalog:
    agent = CapabilityCatalog.model_validate_json(CATALOG.read_text(encoding="utf-8"))
    if not cowork:
        return agent
    data = json.loads(CATALOG.with_name("cowork-capabilities.json").read_text(encoding="utf-8"))
    shared_ids = {"cost-management", "enterprise-systems", "fabric-data-factory", "power-automate"}
    shared = [item.model_copy(update={"product": "Azure Cost Management"}) if item.id == "cost-management" else item
              for item in agent.capabilities if item.id in shared_ids]
    interventions = {
        "account-briefing": {"2026-09": "Measure the authorized workflow change against the same acceptance rubric.",
                             "2026-10": "Continue finance validation before expanding the pilot."},
        "financial-reporting": {"2026-09": "Reconcile external spending while monitoring credit policy and acceptance."},
        "research-analysis": {"2026-09": "Tune the credit boundary and validate accepted output and rework before expansion."},
    }
    return CapabilityCatalog(
        version=agent.version, disclaimer=agent.disclaimer,
        capabilities=[*data["capabilities"], *shared],
        workloads=[WorkloadMapping(
            workload_id=id,
            deployment=Deployment(capability_id="copilot-cowork", rationale="Delegated knowledge work; enterprise acceptance is measured separately."),
            governance=Governance(capability_ids=["m365-cost-management", "graph-cost-management"],
                                  note="Illustrative pilot spending controls. Usage and alerts do not authorize investments."),
            evidence_mappings=data["evidence_mappings"],
            interventions=[InterventionMapping(
                review_id=f"{id}:{period}", proposal_id=f"{id}:{period}:proposal",
                capability_ids=["m365-cost-management", "power-automate", "enterprise-systems"], note=note,
            ) for period, note in periods.items()],
        ) for id, periods in interventions.items()],
    )
