"""Explicit business hypotheses, separate from recorded reviews and approvals."""
from dataclasses import dataclass
from math import isfinite

@dataclass(frozen=True)
class SalesHypothesis:
    opportunities: int = 5000
    conversion_uplift: float = 0.02
    contract_value: float = 20_000
    contribution_margin: float = 0.60
    first_year_recognition: float = 0.50
    investment: float = 500_000
    additional_operating_cost: float = 100_000
    def evaluate(self) -> dict:
        if any(not isfinite(v) or v < 0 for v in (self.opportunities, self.contract_value, self.investment, self.additional_operating_cost)):
            raise ValueError("Invalid scenario inputs")
        if any(not 0 <= v <= 1 for v in (self.conversion_uplift, self.contribution_margin, self.first_year_recognition)):
            raise ValueError("Invalid scenario fractions")
        contracts = self.opportunities * self.conversion_uplift
        arr = contracts * self.contract_value
        contribution = arr * self.first_year_recognition * self.contribution_margin
        cost = self.investment + self.additional_operating_cost
        denominator = self.opportunities * self.contract_value * self.first_year_recognition * self.contribution_margin
        return {"expected_contracts": contracts, "potential_arr": arr, "first_year_contribution": contribution,
                "additional_cost": cost, "net_benefit": contribution-cost, "benefit_to_cost": contribution/cost if cost else None,
                "break_even_uplift": cost/denominator if denominator else None}
