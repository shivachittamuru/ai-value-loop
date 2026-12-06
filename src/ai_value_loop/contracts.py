"""Versioned specification and review records. No UI or database dependencies."""
from __future__ import annotations
from enum import StrEnum
from math import isfinite
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator

class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", allow_inf_nan=False)

class Rating(StrEnum):
    UNKNOWN = "Unknown"
    WEAK = "Weak"
    PARTIAL = "Partial"
    STRONG = "Strong"

class ClaimNature(StrEnum):
    POTENTIAL = "Potential"
    OBSERVED = "Observed"
    REALIZED = "Realized"

class Attribution(StrEnum):
    UNKNOWN = "Unknown"
    ASSOCIATED = "Associated"
    ATTRIBUTED = "Attributed"
    INCREMENTAL = "Incremental"

class GateResult(StrEnum):
    PASS = "Pass"
    CONDITIONAL = "Conditional"
    FAIL = "Fail"
    UNKNOWN = "Unknown"

class Owners(Record):
    business: str
    evidence: str
    technical: str
    control: str
    decision_authority: str

class WorkloadSpec(Record):
    workload_id: str
    name: str
    portfolio: str
    purpose: str
    mandatory: bool = False
    owners: Owners
    work_unit: str
    acceptance_definition: str
    quality_floor: str
    system_boundary: str
    required_gates: list[str] = Field(min_length=1)
    decision_context: str

class EvidenceRecord(Record):
    id: str
    kind: str
    source_system: str
    source_record: str
    owner_role: str
    rating: Rating
    rating_rationale: str
    facts: dict[str, float] = Field(default_factory=dict)
    notes: str
    synthetic: Literal[True] = True

class Execution(Record):
    id: str
    label: str
    attempts: int = Field(ge=0)
    model_calls: int = Field(ge=0)
    tokens: int = Field(ge=0)
    retries: int = Field(ge=0)
    evidence_ids: list[str] = Field(min_length=1)

class Work(Record):
    id: str
    attempted: int = Field(ge=0)
    accepted: int = Field(ge=0)
    human_intervention: int = Field(ge=0)
    execution_ids: list[str] = Field(min_length=1)
    evidence_ids: list[str] = Field(min_length=1)
    @model_validator(mode="after")
    def check_counts(self):
        if self.accepted > self.attempted or self.human_intervention > self.attempted:
            raise ValueError("Work counts exceed attempted work")
        return self

class CostItem(Record):
    id: str
    label: str
    category: Literal["model", "infrastructure", "human_review", "engineering", "controls", "implementation"]
    amount: float = Field(ge=0)
    cadence: Literal["recurring", "one_time"]
    allocation: str
    evidence_ids: list[str] = Field(min_length=1)
    execution_ids: list[str] = Field(default_factory=list)

class Outcome(Record):
    id: str
    label: str
    baseline: float
    current: float
    unit: Literal["minutes", "hours", "fraction", "count", "USD"]
    direction: Literal["increase", "decrease"]
    method: str
    attribution: Attribution
    work_ids: list[str] = Field(min_length=1)
    measurement_evidence_ids: list[str] = Field(min_length=1)
    attribution_evidence_ids: list[str] = Field(default_factory=list)
    @model_validator(mode="after")
    def bounds(self):
        if self.baseline < 0 or self.current < 0:
            raise ValueError("Negative outcome measurement")
        if self.unit == "fraction" and max(self.baseline, self.current) > 1:
            raise ValueError("Fraction outside [0,1]")
        if self.attribution in (Attribution.ATTRIBUTED, Attribution.INCREMENTAL) and not self.attribution_evidence_ids:
            raise ValueError("Causal claim requires attribution evidence")
        return self
    @property
    def improvement(self) -> float:
        return (self.current - self.baseline) * (1 if self.direction == "increase" else -1)

class InputRef(Record):
    label: str
    unit: str
    source_id: str
    field: str

class Benefit(Record):
    id: str
    label: str
    kind: Literal["capacity", "revenue_contribution", "avoided_cost"]
    nature: ClaimNature
    attribution: Attribution
    formula: Literal["time_capacity", "revenue_contribution", "conversion_contribution", "avoided_cost"]
    inputs: dict[str, InputRef]
    outcome_ids: list[str] = Field(min_length=1)
    evidence_ids: list[str] = Field(min_length=1)
    included: bool
    overlap_group: str
    inclusion_rationale: str
    limitations: str

class Gate(Record):
    id: str
    name: str
    result: GateResult
    evidence_ids: list[str] = Field(min_length=1)
    condition: str

class Dependency(Record):
    id: str
    description: str
    exposure: str
    tolerance: str
    fallback: str
    last_tested: str | None = None
    evidence_ids: list[str] = Field(min_length=1)
    related_workload_ids: list[str] = Field(default_factory=list)

class Opportunity(Record):
    id: str
    title: str
    purpose: Literal["Scale", "Optimize", "Prove", "Sustain", "Reassess"]
    proposed_funding: float = Field(ge=0)
    target_claim_ids: list[str] = Field(min_length=1)
    owner_role: str
    validation_days: int = Field(gt=0)
    success_criteria: str
    decision_gate: str
    expected_outcome: str
    reassessment_trigger: str
    dependency_note: str = "None identified in this synthetic review."

class DecisionRecord(Record):
    id: str
    action: str
    status: Literal["Authorized", "Deferred", "Rejected"]
    authorized_funding: float = Field(ge=0)
    authority: str
    rationale: str
    restrictions: str
    evidence_ids: list[str] = Field(min_length=1)
    opportunity_id: str
    @model_validator(mode="after")
    def authorization(self):
        if self.status != "Authorized" and self.authorized_funding != 0:
            raise ValueError("Only authorized decisions may commit funding")
        return self

class ActionRecord(Record):
    id: str
    decision_id: str
    owner_role: str
    status: Literal["Planned", "In progress", "Completed"]
    intervention: str
    incurred_one_time_cost: float = Field(ge=0)
    evidence_ids: list[str] = Field(min_length=1)

class Reassessment(Record):
    id: str
    previous_review_id: str
    action_id: str
    trigger: str
    result: str
    action_status: Literal["Completed", "In progress", "Stopped"]
    actual_one_time_cost: float = Field(ge=0)
    criteria_result: str
    evidence_ids: list[str] = Field(min_length=1)

class Review(Record):
    review_id: str
    workload_id: str
    period: str = Field(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")
    currency: Literal["USD"] = "USD"
    synthetic: Literal[True] = True
    evidence: list[EvidenceRecord] = Field(min_length=1)
    executions: list[Execution] = Field(min_length=1)
    work: list[Work] = Field(min_length=1)
    costs: list[CostItem] = Field(min_length=1)
    outcomes: list[Outcome] = Field(min_length=1)
    benefits: list[Benefit] = Field(min_length=1)
    gates: list[Gate] = Field(min_length=1)
    dependencies: list[Dependency] = Field(min_length=1)
    opportunity: Opportunity
    decision: DecisionRecord | None = None
    action: ActionRecord | None = None
    reassessment: Reassessment | None = None

    def nodes(self) -> dict[str, Record]:
        records = [*self.evidence, *self.executions, *self.work, *self.costs, *self.outcomes,
                   *self.benefits, *self.gates, *self.dependencies, self.opportunity,
                   *[x for x in (self.decision, self.action, self.reassessment) if x is not None]]
        return {x.id: x for x in records}

class Policy(Record):
    economic_hurdle: float = Field(default=1.5, gt=0)
    evidence_hurdle: Literal["Strong"] = "Strong"
    investment_budget: float = Field(default=2_000_000, ge=0)

class Portfolio(Record):
    schema_version: Literal["2.0"] = "2.0"
    policy: Policy
    specs: list[WorkloadSpec] = Field(min_length=1)
    reviews: list[Review] = Field(min_length=1)
