"""Unit tests for dataset generator, templates, and loader."""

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
from creditbench.models import CaseCategory, GoldenCase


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
    assert "1 Cheque Return / Auto-Debit Inward Bounce(s)" in stmt

    cibil = render_cibil_report("Priya Nair", "ABCDE1234F", 750, 2)
    assert "CIBIL Score: 750" in cibil

    itr = render_itr_v("Priya Nair", "ABCDE1234F", "2026-27", 1200000, 150000, 1050000)
    assert "ITR-4" in itr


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
