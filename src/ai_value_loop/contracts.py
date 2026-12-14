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

class CoworkWorkloadSpec(WorkloadSpec):
    profile: Literal["cowork"]
    business_function_id: str = Field(min_length=1)
    use_case_id: str = Field(min_length=1)
    cohort_id: str = Field(min_length=1)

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

class Coverage(Record):
    population: str = Field(min_length=1)
    covered: int = Field(ge=0)
    eligible: int = Field(ge=0)
    gap_reason: str | None = Field(default=None, min_length=1)

    @model_validator(mode="after")
    def check_coverage(self):
        if self.covered > self.eligible or (not self.complete and not self.gap_reason):
            raise ValueError("Incomplete coverage requires a reason and valid counts")
        return self

    @property
    def complete(self) -> bool:
        return self.covered == self.eligible

class AggregateWork(Record):
    id: str
    attempted: int = Field(ge=0)
    accepted: int = Field(ge=0)
    coverage: Coverage
    evidence_ids: list[str] = Field(min_length=1)

    @model_validator(mode="after")
    def check_counts(self):
        if self.accepted > self.attempted or self.coverage.covered != self.attempted:
            raise ValueError("Acceptance counts must match the covered attempt population")
        return self

class CreditConsumption(Record):
    id: str
    meter: Literal["copilot_credits"]
    total_credits: int = Field(ge=0)
    allocated_credits: int = Field(ge=0)
    unallocated_credits: int = Field(ge=0)
    allocation: Literal["direct_aggregate", "estimated_allocation", "unallocated"]
    allocation_method: str = Field(min_length=1)
    coverage: Coverage
    evidence_ids: list[str] = Field(min_length=1)

    @model_validator(mode="after")
    def check_allocation(self):
        if self.total_credits != self.allocated_credits + self.unallocated_credits:
            raise ValueError("Allocated plus unallocated credits must reconcile to source total")
        if ((self.allocation == "unallocated" and self.allocated_credits)
                or (self.allocation == "direct_aggregate" and self.unallocated_credits)):
            raise ValueError("Credit allocation status does not match the allocation amounts")
        return self

class HourObservation(Record):
    hours: float | None = Field(ge=0)
    evidence_ids: list[str] = Field(default_factory=list)
    unavailable_reason: str | None = Field(default=None, min_length=1)

    @model_validator(mode="after")
    def check_availability(self):
        if self.hours is None and (not self.unavailable_reason or self.evidence_ids):
            raise ValueError("Unavailable hours must have a reason and no measurement references")
        if self.hours is not None and (not self.evidence_ids or self.unavailable_reason):
            raise ValueError("Observed hours require source evidence")
        return self

class AggregateEffort(Record):
    id: str
    manual_baseline_hours: float = Field(ge=0)
    preparation_and_prompting_hours: float = Field(ge=0)
    review_hours: float = Field(ge=0)
    correction_hours: float = Field(ge=0)
    failed_attempt_hours: float = Field(ge=0)
    coverage: Coverage
    comparison_method: str = Field(min_length=1)
    evidence_ids: list[str] = Field(min_length=1)
    estimated_assisted_hours: HourObservation
    productively_redeployed_hours: HourObservation

    @property
    def assisted_human_hours(self) -> float:
        return (self.preparation_and_prompting_hours + self.review_hours
                + self.correction_hours + self.failed_attempt_hours)

    @property
    def net_hours_returned(self) -> float:
        return self.manual_baseline_hours - self.assisted_human_hours

    @model_validator(mode="after")
    def check_totals(self):
        if not isfinite(self.assisted_human_hours):
            raise ValueError("Nonfinite assisted human effort total")
        redeployed = self.productively_redeployed_hours.hours
        if redeployed is not None and (not self.coverage.complete or redeployed > max(0, self.net_hours_returned)):
            raise ValueError("Redeployed hours require complete evidence and cannot exceed returned hours")
        return self

class CoworkCostItem(Record):
    id: str
    label: str
    category: Literal["credit_charge", "other_non_labor", "license", "human_labor"]
    amount: float = Field(ge=0)
    cadence: Literal["recurring", "one_time"]
    allocation: str = Field(min_length=1)
    evidence_ids: list[str] = Field(min_length=1)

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

class BenefitBase(Record):
    id: str
    label: str
    kind: Literal["capacity", "revenue_contribution", "avoided_cost"]
    nature: ClaimNature
    attribution: Attribution
    inputs: dict[str, InputRef]
    outcome_ids: list[str] = Field(min_length=1)
    evidence_ids: list[str] = Field(min_length=1)
    included: bool
    overlap_group: str
    inclusion_rationale: str
    limitations: str

class Benefit(BenefitBase):
    formula: Literal["time_capacity", "revenue_contribution", "conversion_contribution", "avoided_cost"]

class CoworkBenefit(BenefitBase):
    formula: Literal["aggregate_capacity", "avoided_cost"]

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

class ReviewBase(Record):
    review_id: str
    workload_id: str
    period: str = Field(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")
    currency: Literal["USD"] = "USD"
    synthetic: Literal[True] = True
    evidence: list[EvidenceRecord] = Field(min_length=1)
    outcomes: list[Outcome] = Field(min_length=1)
    gates: list[Gate] = Field(min_length=1)
    dependencies: list[Dependency] = Field(min_length=1)
    opportunity: Opportunity
    decision: DecisionRecord | None = None
    action: ActionRecord | None = None
    reassessment: Reassessment | None = None

    def lifecycle_nodes(self) -> list[Gate | Dependency | Opportunity | DecisionRecord | ActionRecord | Reassessment]:
        return [*self.gates, *self.dependencies, self.opportunity,
                *[x for x in (self.decision, self.action, self.reassessment) if x is not None]]

class Review(ReviewBase):
    executions: list[Execution] = Field(min_length=1)
    work: list[Work] = Field(min_length=1)
    costs: list[CostItem] = Field(min_length=1)
    benefits: list[Benefit] = Field(min_length=1)

    def nodes(self) -> dict[str, Record]:
        records = [*self.evidence, *self.executions, *self.work, *self.costs,
                   *self.outcomes, *self.benefits, *self.lifecycle_nodes()]
        return {x.id: x for x in records}

class CoworkReview(ReviewBase):
    profile: Literal["cowork"]
    granularity: Literal["cohort_period"]
    work: list[AggregateWork] = Field(min_length=1, max_length=1)
    costs: list[CoworkCostItem] = Field(min_length=1)
    benefits: list[CoworkBenefit]
    cost_boundary: Literal["incremental", "full"]
    cost_boundary_description: str = Field(min_length=1)
    consumption: CreditConsumption
    effort: AggregateEffort
    financial_coverage: Coverage

    def nodes(self) -> dict[str, Record]:
        records = [*self.evidence, self.consumption, self.effort, *self.work, *self.costs,
                   *self.outcomes, *self.benefits, *self.lifecycle_nodes()]
        return {x.id: x for x in records}

EvidenceReview = Review | CoworkReview

class Policy(Record):
    economic_hurdle: float = Field(default=1.5, gt=0)
    evidence_hurdle: Literal["Strong"] = "Strong"
    investment_budget: float = Field(default=2_000_000, ge=0)

class Portfolio(Record):
    schema_version: Literal["2.0", "2.1"] = "2.0"
    portfolio_id: Literal["enterprise-agents", "cowork"] = "enterprise-agents"
    product_id: Literal["enterprise-agents", "microsoft-copilot-cowork"] = "enterprise-agents"
    policy: Policy
    specs: list[WorkloadSpec | CoworkWorkloadSpec] = Field(min_length=1)
    reviews: list[EvidenceReview] = Field(min_length=1)

    @model_validator(mode="after")
    def check_profile(self):
        cowork = self.portfolio_id == "cowork"
        if (self.schema_version, self.product_id) != (
            ("2.1", "microsoft-copilot-cowork") if cowork else ("2.0", "enterprise-agents")
        ):
            raise ValueError("Portfolio identity, product and schema version do not match")
        if (any(isinstance(s, CoworkWorkloadSpec) != cowork for s in self.specs)
                or any(isinstance(r, CoworkReview) != cowork for r in self.reviews)):
            raise ValueError("Mixed or mismatched evidence profiles are not supported")
        return self
