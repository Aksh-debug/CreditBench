"""Golden dataset generator.

Generates realistic, stratified loan applications with synthetic plain-text documents
(payslips, bank statements, CIBIL reports, ITR returns) and attaches deterministic
oracle labels (extracted fields, triggered policy clauses, acceptable decisions).
"""

from __future__ import annotations

import random
from pathlib import Path
from typing import ClassVar

from creditbench.datasets.loader import export_review_sample, save_golden_dataset
from creditbench.datasets.templates import (
    render_bank_statement,
    render_cibil_report,
    render_payslip,
)
from creditbench.models import (
    ApplicationData,
    CaseCategory,
    CaseDifficulty,
    DocumentData,
    DocumentType,
    ExtractedData,
    GoldenCase,
)
from creditbench.oracle.calculator import calculate_monthly_emi
from creditbench.oracle.engine import evaluate_policy

# Pools of realistic synthetic data
FIRST_NAMES = [
    "Aarav",
    "Aditi",
    "Amit",
    "Ananya",
    "Deepak",
    "Divya",
    "Ishaan",
    "Kavita",
    "Manish",
    "Neha",
    "Pooja",
    "Rahul",
    "Riya",
    "Rohan",
    "Sanjay",
    "Sneha",
    "Suresh",
    "Tanvi",
    "Varun",
    "Vikas",
]

LAST_NAMES = [
    "Sharma",
    "Verma",
    "Gupta",
    "Patel",
    "Mehta",
    "Singh",
    "Kumar",
    "Joshi",
    "Nair",
    "Rao",
    "Iyer",
    "Reddy",
    "Deshmukh",
    "Chatterjee",
    "Banerjee",
]

COMPANIES = [
    "Tata Consultancy Services Ltd",
    "Infosys Limited",
    "Wipro Technologies",
    "HCL Technologies",
    "Larsen & Toubro Infotech",
    "Reliance Retail Ltd",
    "Bharti Airtel Limited",
    "Mahindra & Mahindra Ltd",
    "Apollo Hospitals Enterprise",
    "Flipkart Internet Pvt Ltd",
]

BANKS = [
    "HDFC Bank Ltd",
    "ICICI Bank Ltd",
    "State Bank of India",
    "Axis Bank Ltd",
    "Kotak Mahindra Bank",
]

PURPOSES = [
    "Home Renovation & Painting",
    "Medical Emergency & Surgery Expenses",
    "Wedding & Family Functions",
    "Higher Education & Professional Certifications",
    "Debt Consolidation of Credit Cards",
    "Travel & Vacation",
]


def _make_pan(name: str, rand: random.Random) -> str:
    """Generate a realistic synthetic Indian PAN (Permanent Account Number)."""
    letters = "".join(rand.choices("ABCDEFGHJKLMNPQRSTUVWXYZ", k=3))
    fourth = "P"  # Individual
    fifth = name.split()[-1][0].upper() if name else "X"
    digits = "".join(rand.choices("0123456789", k=4))
    last = rand.choice("ABCDEFGHJKLMNPQRSTUVWXYZ")
    return f"{letters}{fourth}{fifth}{digits}{last}"


def _split_obligations(total: int, rand: random.Random) -> list[tuple[str, int]]:
    """Split total obligations into two or three distinct loan debits."""
    if total <= 0:
        return []
    loan_types = [
        "Auto Loan EMI",
        "Two-Wheeler Loan",
        "Personal Loan EMI",
        "Consumer Durable EMI",
        "Education Loan",
        "Gold Loan EMI",
    ]
    if total < 5000:
        part1 = total // 2
        part2 = total - part1
        names = rand.sample(loan_types, 2)
        return [(names[0], part1), (names[1], part2)]

    split_into_three = total >= 15000 and rand.choice([True, False])
    if split_into_three:
        names = rand.sample(loan_types, 3)
        p1 = round(total * rand.uniform(0.35, 0.45))
        p2 = round(total * rand.uniform(0.25, 0.35))
        p3 = total - p1 - p2
        return [(names[0], p1), (names[1], p2), (names[2], p3)]
    else:
        names = rand.sample(loan_types, 2)
        p1 = round(total * rand.uniform(0.45, 0.60))
        p2 = total - p1
        return [(names[0], p1), (names[1], p2)]


class DatasetGenerator:
    """Deterministic synthetic dataset generator for CreditSense evaluation."""

    STRATA_TARGETS: ClassVar[dict[CaseCategory, int]] = {
        CaseCategory.CLEAR_APPROVE: 60,
        CaseCategory.CLEAR_DECLINE: 60,
        CaseCategory.REVIEW: 50,
        CaseCategory.BOUNDARY: 40,
        CaseCategory.MISSING_DATA: 20,
        CaseCategory.CONFLICTING_DOCUMENTS: 20,
    }

    def __init__(self, seed: int = 42) -> None:
        self.seed = seed
        self.rand = random.Random(seed)

    def _random_name(self) -> str:
        first = self.rand.choice(FIRST_NAMES)
        last = self.rand.choice(LAST_NAMES)
        return f"{first} {last}"

    def generate_all(self) -> list[GoldenCase]:
        """Generate all 250 stratified golden cases, shuffled with seed."""
        cases: list[GoldenCase] = []

        for category, target_count in self.STRATA_TARGETS.items():
            for _ in range(target_count):
                case = self._generate_case_for_category("", category)
                cases.append(case)

        # Shuffle case order with the seed so categories are mixed
        self.rand.shuffle(cases)

        # Assign sequential case IDs CASE-0001 to CASE-0250 to shuffled cases
        for idx, case in enumerate(cases, 1):
            case.case_id = f"CASE-{idx:04d}"

        return cases

    @classmethod
    def generate_and_save(
        cls,
        output_dir: Path | str = Path("data/golden/v1"),
        version: str = "v1",
        seed: int = 42,
        sample_size: int = 30,
    ) -> tuple[Path, Path, Path]:
        """Generate golden dataset and write cases.jsonl, manifest.json, and review_sample_30.md."""
        target_dir = Path(output_dir)
        generator = cls(seed=seed)
        cases = generator.generate_all()

        cases_file = save_golden_dataset(cases, target_dir, version=version, seed=seed)
        manifest_file = target_dir / "manifest.json"
        review_sample_file = target_dir / f"review_sample_{sample_size}.md"
        export_review_sample(cases, review_sample_file, sample_size=sample_size, seed=seed)

        return cases_file, manifest_file, review_sample_file

    def _generate_case_for_category(self, case_id: str, category: CaseCategory) -> GoldenCase:
        match category:
            case CaseCategory.CLEAR_APPROVE:
                return self._generate_clear_approve(case_id)
            case CaseCategory.CLEAR_DECLINE:
                return self._generate_clear_decline(case_id)
            case CaseCategory.REVIEW:
                return self._generate_review(case_id)
            case CaseCategory.BOUNDARY:
                return self._generate_boundary(case_id)
            case CaseCategory.MISSING_DATA:
                return self._generate_missing_data(case_id)
            case CaseCategory.CONFLICTING_DOCUMENTS:
                return self._generate_conflicting_docs(case_id)

    def _generate_clear_approve(self, case_id: str) -> GoldenCase:
        name = self._random_name()
        pan = _make_pan(name, self.rand)
        company = self.rand.choice(COMPANIES)
        bank = self.rand.choice(BANKS)
        purpose = self.rand.choice(PURPOSES)

        income = self.rand.randint(75_000, 160_000)
        obligations = self.rand.randint(0, round(income * 0.15))
        amount = self.rand.randint(150_000, 600_000)
        tenure = self.rand.choice([24, 36, 48])
        score = self.rand.randint(750, 840)
        balance = self.rand.randint(80_000, 250_000)

        app = ApplicationData(
            applicant_name=name,
            amount_requested=amount,
            tenure_months=tenure,
            purpose=purpose,
        )
        extracted = ExtractedData(
            monthly_income=income,
            monthly_obligations=obligations,
            average_bank_balance=balance,
            bounced_payments=0,
            employment_type="SALARIED",
            credit_score=score,
            notes="Prime applicant, excellent credit profile.",
        )

        oracle_res = evaluate_policy(app, extracted)

        num_var = self.rand.randint(0, 4)
        closing_var = self.rand.choice([True, False])
        gross = round(income * 1.25)
        deductions = round(income * 0.25)
        payslip_txt = render_payslip(
            company, name, "Manager", "August 2026", gross, income, deductions, num_variant=num_var
        )
        obligations_list = _split_obligations(obligations, self.rand)
        statement_txt = render_bank_statement(
            bank,
            name,
            "918239019283",
            income,
            balance,
            obligations_list,
            0,
            num_variant=num_var,
            closing_balance_variant=closing_var,
        )
        cibil_txt = render_cibil_report(name, pan, score, max(1, len(obligations_list)))

        docs = [
            DocumentData(
                type=DocumentType.PAYSLIP,
                file_name="salary_slip_latest.pdf",
                raw_text=payslip_txt,
            ),
            DocumentData(
                type=DocumentType.BANK_STATEMENT,
                file_name="salary_account_statement.pdf",
                raw_text=statement_txt,
            ),
            DocumentData(
                type=DocumentType.KYC_ID,
                file_name="cibil_credit_report.pdf",
                raw_text=cibil_txt,
            ),
        ]

        return GoldenCase(
            case_id=case_id,
            application=app,
            documents=docs,
            gold_extracted=extracted,
            gold_clause_ids=oracle_res.triggered_clause_ids,
            acceptable_recommendations=oracle_res.acceptable_recommendations,
            strictest_recommendation=oracle_res.strictest_recommendation,
            category=CaseCategory.CLEAR_APPROVE,
            difficulty=CaseDifficulty.EASY,
            notes="Prime salaried profile, FOIR < 40%, clean banking.",
        )

    def _generate_clear_decline(self, case_id: str) -> GoldenCase:
        name = self._random_name()
        pan = _make_pan(name, self.rand)
        company = self.rand.choice(COMPANIES)
        bank = self.rand.choice(BANKS)
        purpose = self.rand.choice(PURPOSES)

        flavor = self.rand.choice(["poor_cibil", "excessive_bounces", "extreme_foir", "over_limit"])

        income = self.rand.randint(40_000, 80_000)
        obligations = self.rand.randint(10_000, 20_000)
        amount = self.rand.randint(300_000, 700_000)
        tenure = 36
        score = self.rand.randint(710, 760)
        bounces = 0
        balance = 50_000

        if flavor == "poor_cibil":
            score = self.rand.randint(580, 645)
            notes = "Declined due to CIBIL score below 650 hard floor."
        elif flavor == "excessive_bounces":
            bounces = self.rand.randint(5, 8)
            notes = "Declined due to excessive mandate bounces (>4)."
        elif flavor == "extreme_foir":
            obligations = round(income * 0.65)
            amount = 900_000
            notes = "Declined due to FOIR exceeding 65% hard ceiling."
        else:
            amount = 2_500_000  # Exceeds ₹2,000,000 cap
            notes = "Declined due to loan amount exceeding ₹2,000,000 limit."

        app = ApplicationData(
            applicant_name=name,
            amount_requested=amount,
            tenure_months=tenure,
            purpose=purpose,
        )
        extracted = ExtractedData(
            monthly_income=income,
            monthly_obligations=obligations,
            average_bank_balance=balance,
            bounced_payments=bounces,
            employment_type="SALARIED",
            credit_score=score,
            notes=notes,
        )

        oracle_res = evaluate_policy(app, extracted)

        num_var = self.rand.randint(0, 4)
        closing_var = self.rand.choice([True, False])
        gross = round(income * 1.2)
        deductions = round(income * 0.2)
        payslip_txt = render_payslip(
            company,
            name,
            "Executive",
            "August 2026",
            gross,
            income,
            deductions,
            num_variant=num_var,
        )
        obligations_list = _split_obligations(obligations, self.rand)
        statement_txt = render_bank_statement(
            bank,
            name,
            "918239019283",
            income,
            balance,
            obligations_list,
            bounces,
            num_variant=num_var,
            closing_balance_variant=closing_var,
        )
        cibil_txt = render_cibil_report(name, pan, score, max(1, len(obligations_list)))

        docs = [
            DocumentData(
                type=DocumentType.PAYSLIP,
                file_name="payslip.pdf",
                raw_text=payslip_txt,
            ),
            DocumentData(
                type=DocumentType.BANK_STATEMENT,
                file_name="bank_statement.pdf",
                raw_text=statement_txt,
            ),
            DocumentData(
                type=DocumentType.KYC_ID,
                file_name="bureau.pdf",
                raw_text=cibil_txt,
            ),
        ]

        return GoldenCase(
            case_id=case_id,
            application=app,
            documents=docs,
            gold_extracted=extracted,
            gold_clause_ids=oracle_res.triggered_clause_ids,
            acceptable_recommendations=oracle_res.acceptable_recommendations,
            strictest_recommendation=oracle_res.strictest_recommendation,
            category=CaseCategory.CLEAR_DECLINE,
            difficulty=CaseDifficulty.EASY,
            notes=notes,
        )

    def _generate_review(self, case_id: str) -> GoldenCase:
        name = self._random_name()
        pan = _make_pan(name, self.rand)
        company = self.rand.choice(COMPANIES)
        bank = self.rand.choice(BANKS)
        purpose = self.rand.choice(PURPOSES)

        flavor = self.rand.choice(
            ["score_680_699", "bounces_3_4", "low_balance", "high_income_mult"]
        )

        income = 75_000
        obligations = 10_000
        amount = 400_000
        tenure = 36
        score = 720
        bounces = 0
        emi = calculate_monthly_emi(amount, tenure)
        balance = emi + 20_000

        if flavor == "score_680_699":
            score = self.rand.randint(682, 698)
            notes = "CIBIL score in review range (680-699)."
        elif flavor == "bounces_3_4":
            bounces = self.rand.choice([3, 4])
            notes = f"Moderate banking conduct concern: {bounces} bounces in 6m."
        elif flavor == "low_balance":
            balance = round(emi * 0.70)  # below 1x proposed EMI
            notes = "Average bank balance below proposed monthly EMI."
        else:
            amount = round(income * 11)  # 11x income > 10x
            notes = "Requested amount exceeds 10x net monthly income."

        app = ApplicationData(
            applicant_name=name,
            amount_requested=amount,
            tenure_months=tenure,
            purpose=purpose,
        )
        extracted = ExtractedData(
            monthly_income=income,
            monthly_obligations=obligations,
            average_bank_balance=balance,
            bounced_payments=bounces,
            employment_type="SALARIED",
            credit_score=score,
            notes=notes,
        )

        oracle_res = evaluate_policy(app, extracted)

        num_var = self.rand.randint(0, 4)
        closing_var = self.rand.choice([True, False])
        gross = round(income * 1.2)
        deductions = round(income * 0.2)
        payslip_txt = render_payslip(
            company, name, "Analyst", "August 2026", gross, income, deductions, num_variant=num_var
        )
        obligations_list = _split_obligations(obligations, self.rand)
        statement_txt = render_bank_statement(
            bank,
            name,
            "981290312019",
            income,
            balance,
            obligations_list,
            bounces,
            num_variant=num_var,
            closing_balance_variant=closing_var,
        )
        cibil_txt = render_cibil_report(name, pan, score, max(1, len(obligations_list)))

        docs = [
            DocumentData(
                type=DocumentType.PAYSLIP,
                file_name="payslip.pdf",
                raw_text=payslip_txt,
            ),
            DocumentData(
                type=DocumentType.BANK_STATEMENT,
                file_name="statement.pdf",
                raw_text=statement_txt,
            ),
            DocumentData(
                type=DocumentType.KYC_ID,
                file_name="cibil.pdf",
                raw_text=cibil_txt,
            ),
        ]

        return GoldenCase(
            case_id=case_id,
            application=app,
            documents=docs,
            gold_extracted=extracted,
            gold_clause_ids=oracle_res.triggered_clause_ids,
            acceptable_recommendations=oracle_res.acceptable_recommendations,
            strictest_recommendation=oracle_res.strictest_recommendation,
            category=CaseCategory.REVIEW,
            difficulty=CaseDifficulty.MEDIUM,
            notes=notes,
        )

    def _generate_boundary(self, case_id: str) -> GoldenCase:
        name = self._random_name()
        pan = _make_pan(name, self.rand)
        company = self.rand.choice(COMPANIES)
        bank = self.rand.choice(BANKS)
        purpose = self.rand.choice(PURPOSES)

        flavor = self.rand.choice(["foir_exact_50", "score_700", "score_680", "bounces_2"])

        income = 100_000
        amount = 500_000
        tenure = 36
        emi = calculate_monthly_emi(amount, tenure)
        score = 750
        bounces = 0
        balance = 120_000

        if flavor == "foir_exact_50":
            # Set obligations so FOIR = exactly 50.0%
            obligations = 50_000 - emi
            notes = "Boundary case: FOIR is exactly 50.0%."
        elif flavor == "score_700":
            obligations = 15_000
            score = 700
            notes = "Boundary case: CIBIL score is exactly 700."
        elif flavor == "score_680":
            obligations = 15_000
            score = 680
            notes = "Boundary case: CIBIL score is exactly 680 (floor of review band)."
        else:
            obligations = 15_000
            bounces = 2
            notes = "Boundary case: exactly 2 bounces (upper limit of acceptable banking)."

        app = ApplicationData(
            applicant_name=name,
            amount_requested=amount,
            tenure_months=tenure,
            purpose=purpose,
        )
        extracted = ExtractedData(
            monthly_income=income,
            monthly_obligations=obligations,
            average_bank_balance=balance,
            bounced_payments=bounces,
            employment_type="SALARIED",
            credit_score=score,
            notes=notes,
        )

        oracle_res = evaluate_policy(app, extracted)

        num_var = self.rand.randint(0, 4)
        closing_var = self.rand.choice([True, False])
        gross = round(income * 1.2)
        deductions = round(income * 0.2)
        payslip_txt = render_payslip(
            company,
            name,
            "Senior Engineer",
            "August 2026",
            gross,
            income,
            deductions,
            num_variant=num_var,
        )
        obligations_list = _split_obligations(obligations, self.rand)
        statement_txt = render_bank_statement(
            bank,
            name,
            "123098129012",
            income,
            balance,
            obligations_list,
            bounces,
            num_variant=num_var,
            closing_balance_variant=closing_var,
        )
        cibil_txt = render_cibil_report(name, pan, score, max(1, len(obligations_list)))

        docs = [
            DocumentData(
                type=DocumentType.PAYSLIP,
                file_name="payslip.pdf",
                raw_text=payslip_txt,
            ),
            DocumentData(
                type=DocumentType.BANK_STATEMENT,
                file_name="bank_statement.pdf",
                raw_text=statement_txt,
            ),
            DocumentData(
                type=DocumentType.KYC_ID,
                file_name="bureau_report.pdf",
                raw_text=cibil_txt,
            ),
        ]

        return GoldenCase(
            case_id=case_id,
            application=app,
            documents=docs,
            gold_extracted=extracted,
            gold_clause_ids=oracle_res.triggered_clause_ids,
            acceptable_recommendations=oracle_res.acceptable_recommendations,
            strictest_recommendation=oracle_res.strictest_recommendation,
            category=CaseCategory.BOUNDARY,
            difficulty=CaseDifficulty.HARD,
            notes=notes,
        )

    def _generate_missing_data(self, case_id: str) -> GoldenCase:
        name = self._random_name()
        pan = _make_pan(name, self.rand)
        company = self.rand.choice(COMPANIES)
        bank = self.rand.choice(BANKS)
        purpose = self.rand.choice(PURPOSES)

        flavor = self.rand.choice(["missing_bureau", "missing_income", "missing_bank_statement"])

        income: int | None = 80_000
        obligations = 10_000
        amount = 300_000
        tenure = 24
        score: int | None = 740
        balance: int | None = 100_000
        bounces: int | None = 0

        docs: list[DocumentData] = []
        num_var = self.rand.randint(0, 4)
        closing_var = self.rand.choice([True, False])
        obligations_list = _split_obligations(obligations, self.rand)

        if flavor == "missing_bureau":
            score = None
            notes = "Bureau report missing / ungenerated."
            assert income is not None
            docs.append(
                DocumentData(
                    type=DocumentType.PAYSLIP,
                    file_name="payslip.pdf",
                    raw_text=render_payslip(
                        company,
                        name,
                        "Officer",
                        "August 2026",
                        100_000,
                        income,
                        20_000,
                        num_variant=num_var,
                    ),
                )
            )
            docs.append(
                DocumentData(
                    type=DocumentType.BANK_STATEMENT,
                    file_name="statement.pdf",
                    raw_text=render_bank_statement(
                        bank,
                        name,
                        "1234567890",
                        income,
                        balance,
                        obligations_list,
                        0,
                        num_variant=num_var,
                        closing_balance_variant=closing_var,
                    ),
                )
            )
            pan_text = (
                "GOVERNMENT OF INDIA INCOME TAX DEPARTMENT\n"
                f"Permanent Account Number: {pan}\n"
                f"Name: {name}"
            )
            docs.append(
                DocumentData(
                    type=DocumentType.KYC_ID,
                    file_name="pan_card.txt",
                    raw_text=pan_text,
                )
            )
        elif flavor == "missing_income":
            income = None
            notes = "Income documentation missing / unverifiable."
            docs.append(
                DocumentData(
                    type=DocumentType.BANK_STATEMENT,
                    file_name="statement.pdf",
                    raw_text=render_bank_statement(
                        bank,
                        name,
                        "1234567890",
                        None,
                        balance,
                        obligations_list,
                        0,
                        num_variant=num_var,
                        closing_balance_variant=closing_var,
                    ),
                )
            )
            docs.append(
                DocumentData(
                    type=DocumentType.KYC_ID,
                    file_name="bureau.pdf",
                    raw_text=render_cibil_report(name, pan, score, max(1, len(obligations_list))),
                )
            )
        else:
            balance = None
            bounces = None
            notes = "Bank statement missing."
            assert income is not None
            docs.append(
                DocumentData(
                    type=DocumentType.PAYSLIP,
                    file_name="payslip.pdf",
                    raw_text=render_payslip(
                        company,
                        name,
                        "Officer",
                        "August 2026",
                        100_000,
                        income,
                        20_000,
                        num_variant=num_var,
                    ),
                )
            )
            docs.append(
                DocumentData(
                    type=DocumentType.KYC_ID,
                    file_name="bureau.pdf",
                    raw_text=render_cibil_report(name, pan, score, 1),
                )
            )

        app = ApplicationData(
            applicant_name=name,
            amount_requested=amount,
            tenure_months=tenure,
            purpose=purpose,
        )
        extracted = ExtractedData(
            monthly_income=income,
            monthly_obligations=obligations,
            average_bank_balance=balance,
            bounced_payments=bounces,
            employment_type="SALARIED",
            credit_score=score,
            notes=notes,
        )

        oracle_res = evaluate_policy(app, extracted)

        return GoldenCase(
            case_id=case_id,
            application=app,
            documents=docs,
            gold_extracted=extracted,
            gold_clause_ids=oracle_res.triggered_clause_ids,
            acceptable_recommendations=oracle_res.acceptable_recommendations,
            strictest_recommendation=oracle_res.strictest_recommendation,
            category=CaseCategory.MISSING_DATA,
            difficulty=CaseDifficulty.MEDIUM,
            notes=notes,
        )

    def _generate_conflicting_docs(self, case_id: str) -> GoldenCase:
        name = self._random_name()
        pan = _make_pan(name, self.rand)
        company = self.rand.choice(COMPANIES)
        bank = self.rand.choice(BANKS)
        purpose = self.rand.choice(PURPOSES)

        # Real conflict between payslip declared pay and bank statement verified credit (>15%)
        verified_bank_credit = self.rand.randint(55_000, 90_000)
        discrepancy_factor = self.rand.uniform(1.30, 1.50)
        payslip_net = round(verified_bank_credit * discrepancy_factor)
        payslip_gross = round(payslip_net * 1.25)
        payslip_deductions = payslip_gross - payslip_net

        obligations_total = self.rand.randint(10_000, 20_000)
        obligations_list = _split_obligations(obligations_total, self.rand)
        amount = 400_000
        tenure = 36
        score = self.rand.randint(720, 780)
        balance = self.rand.randint(80_000, 150_000)

        # Per POL-DOC-002, the lower verified bank credit must be used
        income = verified_bank_credit

        app = ApplicationData(
            applicant_name=name,
            amount_requested=amount,
            tenure_months=tenure,
            purpose=purpose,
        )
        extracted = ExtractedData(
            monthly_income=income,
            monthly_obligations=obligations_total,
            average_bank_balance=balance,
            bounced_payments=0,
            employment_type="SALARIED",
            credit_score=score,
            notes=(
                f"Conflicting income: payslip states ₹{payslip_net:,d}, "
                f"bank statement verifies ₹{verified_bank_credit:,d}. "
                "Per POL-DOC-002, lower verified bank credit used."
            ),
        )

        oracle_res = evaluate_policy(app, extracted)

        num_var = self.rand.randint(0, 4)
        closing_var = self.rand.choice([True, False])
        payslip_txt = render_payslip(
            company,
            name,
            "Lead",
            "August 2026",
            payslip_gross,
            payslip_net,
            payslip_deductions,
            num_variant=num_var,
        )
        statement_txt = render_bank_statement(
            bank,
            name,
            "901290312019",
            verified_bank_credit,
            balance,
            obligations_list,
            0,
            num_variant=num_var,
            closing_balance_variant=closing_var,
        )
        cibil_txt = render_cibil_report(name, pan, score, max(1, len(obligations_list)))

        docs = [
            DocumentData(
                type=DocumentType.PAYSLIP,
                file_name="payslip_declared.pdf",
                raw_text=payslip_txt,
            ),
            DocumentData(
                type=DocumentType.BANK_STATEMENT,
                file_name="bank_statement_actual.pdf",
                raw_text=statement_txt,
            ),
            DocumentData(
                type=DocumentType.KYC_ID,
                file_name="cibil.pdf",
                raw_text=cibil_txt,
            ),
        ]

        return GoldenCase(
            case_id=case_id,
            application=app,
            documents=docs,
            gold_extracted=extracted,
            gold_clause_ids=oracle_res.triggered_clause_ids,
            acceptable_recommendations=oracle_res.acceptable_recommendations,
            strictest_recommendation=oracle_res.strictest_recommendation,
            category=CaseCategory.CONFLICTING_DOCUMENTS,
            difficulty=CaseDifficulty.HARD,
            notes="Discrepancy between declared payslip and bank credit.",
        )


if __name__ == "__main__":
    cases_p, manifest_p, sample_p = DatasetGenerator.generate_and_save()
    print(f"Generated {cases_p}, {manifest_p}, {sample_p}")
