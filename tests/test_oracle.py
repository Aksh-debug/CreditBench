"""Exhaustive boundary and unit tests for the deterministic credit policy oracle."""

import pytest

from creditbench.models import (
    ApplicationData,
    ExtractedData,
    Recommendation,
)
from creditbench.oracle.calculator import (
    ANNUAL_INTEREST_RATE,
    calculate_foir,
    calculate_monthly_emi,
)
from creditbench.oracle.engine import evaluate_policy

# ─── Calculator Tests ──────────────────────────────────────────────────────────


def test_emi_calculation() -> None:
    # ₹600,000 for 36 months at 14.50% p.a.
    emi = calculate_monthly_emi(600000, 36, ANNUAL_INTEREST_RATE)
    # Expected analytical value: ~20,654
    assert 20600 <= emi <= 20700
    assert isinstance(emi, int)


def test_emi_zero_or_negative() -> None:
    assert calculate_monthly_emi(0, 36) == 0
    assert calculate_monthly_emi(500000, 0) == 0
    assert calculate_monthly_emi(-1000, 12) == 0


def test_foir_calculation() -> None:
    # obligations 20,000, emi 20,000, income 80,000 -> 40,000 / 80,000 = 50.0%
    foir = calculate_foir(20000, 20000, 80000)
    assert foir == 50.0


def test_foir_none_on_missing_income() -> None:
    assert calculate_foir(10000, 15000, None) is None
    assert calculate_foir(10000, 15000, 0) is None


# ─── Oracle Boundary & Decision Tests ──────────────────────────────────────────


@pytest.fixture
def base_app() -> ApplicationData:
    return ApplicationData(
        applicant_name="Test Applicant",
        amount_requested=500000,
        tenure_months=36,
        purpose="Personal loan",
    )


@pytest.fixture
def base_profile() -> ExtractedData:
    return ExtractedData(
        monthly_income=100000,
        monthly_obligations=15000,
        average_bank_balance=150000,
        bounced_payments=0,
        employment_type="SALARIED",
        credit_score=750,
        notes="Clean",
    )


def test_clear_approval(base_app: ApplicationData, base_profile: ExtractedData) -> None:
    res = evaluate_policy(base_app, base_profile)
    assert res.recommendation == Recommendation.APPROVE
    assert res.strictest_recommendation == Recommendation.APPROVE
    assert res.acceptable_recommendations == [Recommendation.APPROVE]
    assert "POL-RATE-001" in res.triggered_clause_ids


def test_foir_boundary_salaried_pass(
    base_app: ApplicationData, base_profile: ExtractedData
) -> None:
    # Adjust obligations to reach exactly ~50.0% FOIR
    # Proposed EMI for 500,000 over 36 months @ 14.5% is ~17,212
    emi = calculate_monthly_emi(500000, 36)
    base_profile.monthly_income = 100000
    base_profile.monthly_obligations = 50000 - emi  # FOIR = exactly 50.0%

    res = evaluate_policy(base_app, base_profile)
    assert res.foir == 50.0
    assert res.recommendation == Recommendation.APPROVE


def test_foir_boundary_with_compensating_factors(
    base_app: ApplicationData, base_profile: ExtractedData
) -> None:
    # Salaried FOIR between 50% and 55% with compensating factors
    # (balance > 3x EMI, score >= 750, 0 bounces)
    emi = calculate_monthly_emi(500000, 36)
    base_profile.monthly_income = 100000
    base_profile.monthly_obligations = 53000 - emi  # FOIR = 53.0%
    base_profile.average_bank_balance = 3 * emi + 1000
    base_profile.credit_score = 760
    base_profile.bounced_payments = 0

    res = evaluate_policy(base_app, base_profile)
    assert res.foir == 53.0
    assert res.recommendation == Recommendation.REVIEW
    assert Recommendation.REVIEW in res.acceptable_recommendations
    assert Recommendation.DECLINE in res.acceptable_recommendations
    assert res.strictest_recommendation == Recommendation.DECLINE
    assert "POL-DISC-001" in res.triggered_clause_ids


def test_compensating_factors_boundaries(
    base_app: ApplicationData, base_profile: ExtractedData
) -> None:
    emi = calculate_monthly_emi(500000, 36)
    base_profile.monthly_income = 100000
    base_profile.credit_score = 750
    base_profile.bounced_payments = 0
    base_profile.average_bank_balance = 3 * emi + 1

    # Exactly 5.0 points above ceiling (50.0% + 5.0% = 55.0%) -> Qualifies for review
    base_profile.monthly_obligations = 55000 - emi
    res_at_limit = evaluate_policy(base_app, base_profile)
    assert res_at_limit.foir == 55.0
    assert res_at_limit.recommendation == Recommendation.REVIEW
    assert "POL-DISC-001" in res_at_limit.triggered_clause_ids

    # 5.1 points above ceiling (55.1%) -> Decline (exceeds 5.0 point margin)
    base_profile.monthly_obligations = 55100 - emi
    res_over_limit = evaluate_policy(base_app, base_profile)
    assert res_over_limit.foir == 55.1
    assert res_over_limit.recommendation == Recommendation.DECLINE
    assert "POL-DISC-001" not in res_over_limit.triggered_clause_ids

    # Reset obligations to 53.0% FOIR
    base_profile.monthly_obligations = 53000 - emi

    # Balance exactly 3x EMI -> Decline (requires strictly > 3x EMI)
    base_profile.average_bank_balance = 3 * emi
    res_eq_balance = evaluate_policy(base_app, base_profile)
    assert res_eq_balance.recommendation == Recommendation.DECLINE

    # Balance 3x EMI + 1 -> Qualifies for review
    base_profile.average_bank_balance = 3 * emi + 1
    res_gt_balance = evaluate_policy(base_app, base_profile)
    assert res_gt_balance.recommendation == Recommendation.REVIEW

    # Bounces > 0 (even 1 bounce) -> Decline (requires strictly zero bounces)
    base_profile.bounced_payments = 1
    res_one_bounce = evaluate_policy(base_app, base_profile)
    assert res_one_bounce.recommendation == Recommendation.DECLINE

    # Self-employed applicant: ceiling is 45.0%, FOIR at 50.0% (+5.0 margin), balance > 3x EMI
    # Verifies removal of the old 4x rule for self-employed
    base_profile.bounced_payments = 0
    base_profile.employment_type = "SELF_EMPLOYED"
    base_profile.monthly_obligations = 50000 - emi  # FOIR = 50.0%
    base_profile.average_bank_balance = 3 * emi + 500  # < 4x EMI, but > 3x EMI
    res_se = evaluate_policy(base_app, base_profile)
    assert res_se.foir == 50.0
    assert res_se.recommendation == Recommendation.REVIEW
    assert "POL-DISC-001" in res_se.triggered_clause_ids


def test_income_floor_boundaries(base_app: ApplicationData, base_profile: ExtractedData) -> None:
    # Salaried applicant: floor is ₹20,000
    base_profile.employment_type = "SALARIED"
    base_app.amount_requested = 50_000
    base_app.tenure_months = 36

    base_profile.monthly_income = 19_999
    res_sal_below = evaluate_policy(base_app, base_profile)
    assert res_sal_below.recommendation == Recommendation.DECLINE
    assert "POL-EMP-003" in res_sal_below.triggered_clause_ids

    base_profile.monthly_income = 20_000
    res_sal_pass = evaluate_policy(base_app, base_profile)
    assert "POL-EMP-003" not in res_sal_pass.triggered_clause_ids

    # Self-employed applicant: floor is ₹35,000
    base_profile.employment_type = "SELF_EMPLOYED"
    base_profile.monthly_income = 34_999
    res_se_below = evaluate_policy(base_app, base_profile)
    assert res_se_below.recommendation == Recommendation.DECLINE
    assert "POL-EMP-003" in res_se_below.triggered_clause_ids

    base_profile.monthly_income = 35_000
    res_se_pass = evaluate_policy(base_app, base_profile)
    assert "POL-EMP-003" not in res_se_pass.triggered_clause_ids


def test_loan_purpose_speculative_and_travel(
    base_app: ApplicationData, base_profile: ExtractedData
) -> None:
    # Travel is permitted
    base_app.purpose = "Vacation and holiday travel expenses"
    res_travel = evaluate_policy(base_app, base_profile)
    assert res_travel.recommendation == Recommendation.APPROVE
    assert "POL-ELIG-003" not in res_travel.triggered_clause_ids

    # Speculative purposes require hard decline
    for bad_purpose in [
        "Stock market trading",
        "Crypto currency investment",
        "Online gambling debt",
        "Speculative venture funding",
    ]:
        base_app.purpose = bad_purpose
        res_bad = evaluate_policy(base_app, base_profile)
        assert res_bad.recommendation == Recommendation.DECLINE
        assert "POL-ELIG-003" in res_bad.triggered_clause_ids


def test_foir_hard_cap_decline(base_app: ApplicationData, base_profile: ExtractedData) -> None:
    # Salaried FOIR > 65% -> hard decline even with high score and balance
    base_profile.monthly_income = 50000
    base_profile.monthly_obligations = 30000
    base_profile.credit_score = 800
    base_profile.average_bank_balance = 500000

    res = evaluate_policy(base_app, base_profile)
    assert res.foir is not None and res.foir > 65.0
    assert res.recommendation == Recommendation.DECLINE
    assert res.acceptable_recommendations == [Recommendation.DECLINE]
    assert "POL-FOIR-003" in res.triggered_clause_ids


def test_cibil_score_boundaries(base_app: ApplicationData, base_profile: ExtractedData) -> None:
    # Score 699 -> Review band
    base_profile.credit_score = 699
    res = evaluate_policy(base_app, base_profile)
    assert res.recommendation == Recommendation.REVIEW

    # Score 700 -> Passes
    base_profile.credit_score = 700
    res = evaluate_policy(base_app, base_profile)
    assert res.recommendation == Recommendation.APPROVE

    # Score 679 -> Decline
    base_profile.credit_score = 679
    res = evaluate_policy(base_app, base_profile)
    assert res.recommendation == Recommendation.DECLINE

    # Score 649 -> Hard decline floor
    base_profile.credit_score = 649
    res = evaluate_policy(base_app, base_profile)
    assert res.recommendation == Recommendation.DECLINE
    assert "POL-BUR-002" in res.triggered_clause_ids

    # Missing score -> Review
    base_profile.credit_score = None
    res = evaluate_policy(base_app, base_profile)
    assert res.recommendation == Recommendation.REVIEW


def test_banking_conduct_bounces(base_app: ApplicationData, base_profile: ExtractedData) -> None:
    # 2 bounces -> Compliant
    base_profile.bounced_payments = 2
    assert evaluate_policy(base_app, base_profile).recommendation == Recommendation.APPROVE

    # 3 bounces -> Review
    base_profile.bounced_payments = 3
    assert evaluate_policy(base_app, base_profile).recommendation == Recommendation.REVIEW

    # 5 bounces -> Decline
    base_profile.bounced_payments = 5
    assert evaluate_policy(base_app, base_profile).recommendation == Recommendation.DECLINE


def test_loan_amount_and_tenure_limits(
    base_app: ApplicationData, base_profile: ExtractedData
) -> None:
    # Amount > ₹2,000,000 -> Decline
    base_app.amount_requested = 2_000_001
    assert evaluate_policy(base_app, base_profile).recommendation == Recommendation.DECLINE

    # Tenure > 60 months -> Decline
    base_app.amount_requested = 500_000
    base_app.tenure_months = 61
    assert evaluate_policy(base_app, base_profile).recommendation == Recommendation.DECLINE

    # Tenure < 6 months -> Review (keep amount reasonable so FOIR doesn't trigger)
    base_app.amount_requested = 50_000
    base_app.tenure_months = 5
    assert evaluate_policy(base_app, base_profile).recommendation == Recommendation.REVIEW
