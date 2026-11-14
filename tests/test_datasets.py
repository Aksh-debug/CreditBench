"""Unit tests for dataset generator, templates, and loader."""

import json
import re
from pathlib import Path

import pytest

from creditbench.datasets.generator import DatasetGenerator
from creditbench.datasets.loader import (
    load_golden_dataset,
    save_golden_dataset,
)
from creditbench.datasets.sampling import stratified_sample
from creditbench.datasets.templates import (
    render_bank_statement,
    render_cibil_report,
    render_itr_v,
    render_payslip,
)
from creditbench.exceptions import CreditBenchError
from creditbench.models import CaseCategory, DocumentType, GoldenCase, Recommendation
from creditbench.oracle.engine import evaluate_policy


def test_template_rendering() -> None:
    slip = render_payslip(
        company_name="Acme Corp",
        applicant_name="Priya Nair",
        designation="Analyst",
        month_year="August 2026",
        gross_pay=100000,
        net_pay=80000,
        deductions=20000,
    )
    assert "ACME CORP" in slip
    assert "₹80,000" in slip
    assert "Priya Nair" in slip
    # No pre-computed total deductions
    assert "TOTAL DEDUCTIONS" not in slip

    stmt = render_bank_statement(
        bank_name="HDFC Bank",
        applicant_name="Priya Nair",
        account_num="1234567890",
        salary_credit=80000,
        avg_balance=120000,
        obligations=[("Auto Loan", 15000)],
        bounces=1,
    )
    assert "HDFC BANK" in stmt
    assert "CHQ RETURN (INWARD)" in stmt
    # No pre-computed total outgo
    assert "Total Monthly Debt Service Outgo" not in stmt

    cibil = render_cibil_report("Priya Nair", "ABCDE1234F", 750, 2)
    assert "CIBIL Score: 750" in cibil

    itr = render_itr_v("Priya Nair", "ABCDE1234F", "2026-27", 1200000, 150000, 1050000)
    assert "ITR-4" in itr
    assert "Derived Monthly Net Income" not in itr


def test_generator_produces_stratified_cases() -> None:
    gen = DatasetGenerator(seed=42)
    cases = gen.generate_all()
    assert len(cases) == 250

    categories = [c.category for c in cases]
    assert categories.count(CaseCategory.CLEAR_APPROVE) == 60
    assert categories.count(CaseCategory.CLEAR_DECLINE) == 60
    assert categories.count(CaseCategory.REVIEW) == 50
    assert categories.count(CaseCategory.BOUNDARY) == 40
    assert categories.count(CaseCategory.MISSING_DATA) == 20
    assert categories.count(CaseCategory.CONFLICTING_DOCUMENTS) == 20

    for c in cases:
        assert isinstance(c, GoldenCase)
        assert c.case_id.startswith("CASE-")
        assert len(c.acceptable_recommendations) >= 1
        assert c.strictest_recommendation in c.acceptable_recommendations
        assert len(c.gold_clause_ids) >= 1


def test_load_real_golden_dataset(tmp_path: Path) -> None:
    dataset_dir = Path("data/golden/v1")
    cases = load_golden_dataset(dataset_dir)
    assert len(cases) == 250
    assert cases[0].case_id == "CASE-0001"

    # Also test review sample exporter
    sample_file = tmp_path / "review_sample.md"
    from creditbench.datasets.loader import export_review_sample

    export_review_sample(cases, sample_file, sample_size=30, seed=42)
    assert sample_file.exists()
    content = sample_file.read_text(encoding="utf-8")
    assert "CASE-0001" in content or "Case `" in content
    assert len(content) > 1000


def test_dataset_hash_mismatch(tmp_path: Path) -> None:
    gen = DatasetGenerator(seed=42)
    sample_cases = gen.generate_all()[:5]

    save_golden_dataset(sample_cases, tmp_path, version="test", seed=42)

    # Tamper with cases.jsonl
    cases_file = tmp_path / "cases.jsonl"
    with open(cases_file, "a", encoding="utf-8") as f:
        f.write("tampered line\n")

    with pytest.raises(CreditBenchError, match="hash mismatch"):
        load_golden_dataset(tmp_path)


def test_stratified_sample_twenty_five_cases_contains_every_category() -> None:
    dataset_dir = Path("data/golden/v1")
    cases = load_golden_dataset(dataset_dir)
    assert len(cases) == 250

    sample = stratified_sample(cases, n=25, seed=42)
    assert len(sample) == 25

    categories = {c.category for c in sample}
    expected_categories = {
        CaseCategory.CLEAR_APPROVE,
        CaseCategory.CLEAR_DECLINE,
        CaseCategory.REVIEW,
        CaseCategory.BOUNDARY,
        CaseCategory.MISSING_DATA,
        CaseCategory.CONFLICTING_DOCUMENTS,
    }
    assert categories == expected_categories
    for cat in expected_categories:
        count = sum(1 for c in sample if c.category == cat)
        assert count >= 1, f"Category {cat} should have at least 1 case in a 25-case sample"


def test_every_case_gold_labels_equal_oracle() -> None:
    cases = load_golden_dataset(Path("data/golden/v1"))
    for case in cases:
        oracle_res = evaluate_policy(case.application, case.gold_extracted, facts=case.facts)
        assert case.strictest_recommendation == oracle_res.strictest_recommendation, (
            f"Case {case.case_id} strictest recommendation mismatch"
        )
        assert case.acceptable_recommendations == oracle_res.acceptable_recommendations, (
            f"Case {case.case_id} acceptable recommendations mismatch"
        )
        assert case.gold_clause_ids == oracle_res.triggered_clause_ids, (
            f"Case {case.case_id} gold clause IDs mismatch"
        )
        assert case.decisive_clause_ids == oracle_res.decisive_clause_ids, (
            f"Case {case.case_id} decisive clause IDs mismatch"
        )
        assert case.supporting_clause_ids == oracle_res.supporting_clause_ids, (
            f"Case {case.case_id} supporting clause IDs mismatch"
        )


def test_every_gold_clause_id_exists_in_policy() -> None:
    policy_path = Path("data/policy/unsecured_credit_policy.json")
    with open(policy_path, encoding="utf-8") as f:
        policy_data = json.load(f)
    valid_clause_ids = {item["clause_id"] for item in policy_data if "clause_id" in item}

    cases = load_golden_dataset(Path("data/golden/v1"))
    for case in cases:
        for cid in case.gold_clause_ids:
            assert cid in valid_clause_ids, (
                f"Gold clause ID '{cid}' in case {case.case_id} does not exist in credit policy!"
            )


def test_golden_dataset_categories_are_shuffled() -> None:
    cases = load_golden_dataset(Path("data/golden/v1"))
    categories = [c.category for c in cases]
    # Check that categories are thoroughly mixed, not contiguous blocks
    assert categories[:10] != [categories[0]] * 10


def test_dataset_variety_distinct_cases() -> None:
    cases = load_golden_dataset(Path("data/golden/v1"))
    distinct_keys = {
        (
            c.gold_extracted.monthly_income,
            c.gold_extracted.monthly_obligations,
            c.gold_extracted.credit_score,
            c.application.amount_requested,
            c.application.tenure_months,
        )
        for c in cases
    }
    assert len(distinct_keys) >= 240, (
        f"Expected at least 240 distinct profile tuples, got {len(distinct_keys)}"
    )


def test_self_employed_distribution_and_documents() -> None:
    cases = load_golden_dataset(Path("data/golden/v1"))
    se_cases = [c for c in cases if c.gold_extracted.employment_type == "SELF_EMPLOYED"]
    assert 35 <= len(se_cases) <= 45, f"Expected ~40 self-employed cases, got {len(se_cases)}"

    outcomes = {c.strictest_recommendation for c in se_cases}
    assert Recommendation.APPROVE in outcomes
    assert Recommendation.DECLINE in outcomes
    assert Recommendation.REVIEW in outcomes

    for c in se_cases:
        doc_types = {d.type for d in c.documents}
        assert DocumentType.ITR in doc_types, f"Case {c.case_id} missing ITR document"
        for doc in c.documents:
            if doc.type == DocumentType.BANK_STATEMENT:
                assert "Business Receipts & Customer Credits" in doc.raw_text, (
                    f"Case {c.case_id} missing business receipts"
                )
                assert "Salary Credits" not in doc.raw_text, (
                    f"Case {c.case_id} has salary credits in self-employed statement"
                )
            elif doc.type == DocumentType.ITR:
                assert "Derived Monthly Net Income" not in doc.raw_text, (
                    f"Case {c.case_id} has derived monthly income in ITR"
                )


def test_missing_bank_statement_obligations_null() -> None:
    cases = load_golden_dataset(Path("data/golden/v1"))
    missing_bs_cases = [c for c in cases if c.facts and c.facts.bank_statement_missing]
    assert len(missing_bs_cases) > 0, "Expected at least one missing bank statement case"
    for c in missing_bs_cases:
        assert c.gold_extracted.monthly_obligations is None, (
            f"Case {c.case_id} with missing bank statement must have null monthly_obligations"
        )


def test_category_consistency_with_labels() -> None:
    cases = load_golden_dataset(Path("data/golden/v1"))
    for case in cases:
        if case.category == CaseCategory.CLEAR_APPROVE:
            assert case.strictest_recommendation == Recommendation.APPROVE, (
                f"Case {case.case_id} in CLEAR_APPROVE has non-APPROVE label: "
                f"{case.strictest_recommendation}"
            )
            assert case.acceptable_recommendations == [Recommendation.APPROVE]
        elif case.category == CaseCategory.CLEAR_DECLINE:
            assert case.strictest_recommendation == Recommendation.DECLINE, (
                f"Case {case.case_id} in CLEAR_DECLINE has non-DECLINE label: "
                f"{case.strictest_recommendation}"
            )
            assert case.acceptable_recommendations == [Recommendation.DECLINE]


def test_closing_balances_mean_equals_gold_average_balance() -> None:
    cases = load_golden_dataset(Path("data/golden/v1"))
    tested_count = 0
    for case in cases:
        for doc in case.documents:
            if (
                doc.type == DocumentType.BANK_STATEMENT
                and "Monthly Statement Closing Balances" in doc.raw_text
            ):
                balances: list[int] = []
                for line in doc.raw_text.splitlines():
                    if "Closing Balance:" in line:
                        val_part = line.split("Closing Balance:")[1].strip()
                        val_part = re.sub(r"^(?:Rs\.|INR|₹)\s*", "", val_part)
                        cleaned = re.sub(r"[^\d.]", "", val_part)
                        balances.append(int(round(float(cleaned))))
                assert len(balances) == 6, (
                    f"Case {case.case_id} expected 6 closing balances, got {len(balances)}"
                )
                expected_avg = round(sum(balances) / 6.0)
                assert case.gold_extracted.average_bank_balance == expected_avg, (
                    f"Case {case.case_id} average balance mismatch: "
                    f"gold={case.gold_extracted.average_bank_balance}, mean={expected_avg}"
                )
                tested_count += 1
    assert tested_count > 0, "No cases with closing balances were tested"


