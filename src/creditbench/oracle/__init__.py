"""Credit policy oracle package."""

from creditbench.oracle.calculator import (
    ANNUAL_INTEREST_RATE,
    calculate_foir,
    calculate_monthly_emi,
)
from creditbench.oracle.engine import evaluate_policy

__all__ = [
    "ANNUAL_INTEREST_RATE",
    "calculate_monthly_emi",
    "calculate_foir",
    "evaluate_policy",
]
