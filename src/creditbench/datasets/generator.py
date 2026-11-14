"""Golden dataset generator.

Generates realistic, stratified loan applications with synthetic plain-text documents
(payslips, bank statements, CIBIL reports, ITR returns) and attaches deterministic
oracle labels (extracted fields, triggered policy clauses, decisive/supporting clauses,
acceptable decisions).
"""

from __future__ import annotations

import random
from pathlib import Path
from typing import ClassVar

from creditbench.datasets.loader import export_review_sample, save_golden_dataset
from creditbench.datasets.templates import (
    render_bank_statement,
    render_cibil_report,
    render_itr_v,
    render_payslip,
)
from creditbench.models import (
    ApplicationData,
    CaseCategory,
    CaseDifficulty,
    CaseFacts,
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

        # 1. CLEAR_APPROVE: 60 cases (15 self-employed, 45 salaried)
        for i in range(60):
            cases.append(self._generate_clear_approve("", is_self_employed=(i < 15)))

        # 2. CLEAR_DECLINE: 60 cases (15 self-employed, 45 salaried)
        for i in range(60):
            cases.append(self._generate_clear_decline("", is_self_employed=(i < 15)))

        # 3. REVIEW: 50 cases (10 self-employed, 40 salaried)
        for i in range(50):
            cases.append(self._generate_review("", is_self_employed=(i < 10)))

        # 4. BOUNDARY: 40 cases (10 flavors, 4 of each)
        boundary_flavors = [
            "foir_exact_50",
            "foir_just_over",
            "score_700",
            "score_699",
            "score_680",
            "score_679",
            "bounces_2",
            "bounces_3",
            "bounces_5",
            "balance_just_under_emi",
        ]
        for i in range(40):
            flavor = boundary_flavors[i % len(boundary_flavors)]
            cases.append(self._generate_boundary("", flavor=flavor))

        # 5. MISSING_DATA: 20 cases (3 flavors)
        missing_flavors = ["missing_bureau", "missing_income", "missing_bank_statement"]
        for i in range(20):
            flavor = missing_flavors[i % len(missing_flavors)]
            cases.append(self._generate_missing_data("", flavor=flavor))

        # 6. CONFLICTING_DOCUMENTS: 20 cases
        for _ in range(20):
            cases.append(self._generate_conflicting_docs(""))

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

    def _generate_clear_approve(self, case_id: str, is_self_employed: bool = False) -> GoldenCase:
        name = self._random_name()
        pan = _make_pan(name, self.rand)
        company = self.rand.choice(COMPANIES)
        bank = self.rand.choice(BANKS)
        purpose = self.rand.choice(PURPOSES)

        num_var = self.rand.randint(0, 4)
        closing_var = self.rand.choice([True, False])

        if is_self_employed:
            income = self.rand.randint(85_000, 220_000)
            tenure = self.rand.choice([24, 36, 48, 60])
            max_emi = round(income * 0.25)
            amount = self.rand.randrange(200_000, 800_000, 10_000)
            emi = calculate_monthly_emi(amount, tenure)
            while emi > max_emi and amount > 100_000:
                amount -= 50_000
                emi = calculate_monthly_emi(amount, tenure)
            # FOIR <= 38% (well below 45% ceiling)
            max_ob = max(0, round(income * 0.38) - emi)
            obligations = self.rand.randint(0, max_ob)
            score = self.rand.randint(750, 840)
            balance = self.rand.randint(round(emi * 2.0), round(emi * 5.0))
            notes = "Prime self-employed applicant with verified ITR-V, FOIR <= 40%, clean banking."

            annual_net = income * 12
            annual_gross = round(annual_net * self.rand.uniform(1.25, 1.40))
            annual_tax = round((annual_gross - annual_net) * self.rand.uniform(0.70, 0.90))

            itr_txt = render_itr_v(
                applicant_name=name,
                pan_number=pan,
                assessment_year="2026-27",
                annual_gross_income=annual_gross,
                total_tax_paid=annual_tax,
                net_annual_income=annual_net,
                num_variant=num_var,
            )
            obligations_list = _split_obligations(obligations, self.rand)
            statement_txt = render_bank_statement(
                bank,
                name,
                "409182390192",
                income,
                balance,
                obligations_list,
                0,
                num_variant=num_var,
                closing_balance_variant=closing_var,
                is_business_account=True,
            )
            cibil_txt = render_cibil_report(name, pan, score, max(1, len(obligations_list)))

            docs = [
                DocumentData(
                    type=DocumentType.ITR,
                    file_name="itr_v_acknowledgement.pdf",
                    raw_text=itr_txt,
                ),
                DocumentData(
                    type=DocumentType.BANK_STATEMENT,
                    file_name="current_account_statement.pdf",
                    raw_text=statement_txt,
                ),
                DocumentData(
                    type=DocumentType.KYC_ID,
                    file_name="cibil_report.pdf",
                    raw_text=cibil_txt,
                ),
            ]
            employment_type = "SELF_EMPLOYED"
        else:
            income = self.rand.randint(75_000, 180_000)
            tenure = self.rand.choice([24, 36, 48, 60])
            max_emi = round(income * 0.28)
            amount = self.rand.randrange(150_000, 750_000, 10_000)
            emi = calculate_monthly_emi(amount, tenure)
            while emi > max_emi and amount > 100_000:
                amount -= 50_000
                emi = calculate_monthly_emi(amount, tenure)
            max_ob = max(0, round(income * 0.38) - emi)
            obligations = self.rand.randint(0, max_ob)
            score = self.rand.randint(750, 840)
            balance = self.rand.randint(round(emi * 2.0), round(emi * 5.0))
            notes = "Prime salaried profile, FOIR < 40%, clean banking."

            gross = round(income * 1.25)
            deductions = round(income * 0.25)
            payslip_txt = render_payslip(
                company,
                name,
                "Manager",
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
            employment_type = "SALARIED"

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
            employment_type=employment_type,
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
            decisive_clause_ids=oracle_res.decisive_clause_ids,
            supporting_clause_ids=oracle_res.supporting_clause_ids,
            acceptable_recommendations=oracle_res.acceptable_recommendations,
            strictest_recommendation=oracle_res.strictest_recommendation,
            category=CaseCategory.CLEAR_APPROVE,
            difficulty=CaseDifficulty.EASY,
            notes=notes,
        )

    def _generate_clear_decline(self, case_id: str, is_self_employed: bool = False) -> GoldenCase:
        name = self._random_name()
        pan = _make_pan(name, self.rand)
        company = self.rand.choice(COMPANIES)
        bank = self.rand.choice(BANKS)
        purpose = self.rand.choice(PURPOSES)

        num_var = self.rand.randint(0, 4)
        closing_var = self.rand.choice([True, False])

        if is_self_employed:
            flavor = self.rand.choice(
                ["se_low_income", "se_excess_foir", "se_poor_cibil", "se_extreme_foir"]
            )
            employment_type = "SELF_EMPLOYED"

            if flavor == "se_low_income":
                income = self.rand.randint(18_000, 32_000)
                amount = self.rand.randrange(100_000, 300_000, 10_000)
                tenure = self.rand.choice([24, 36, 48])
                obligations = self.rand.randint(1_000, 5_000)
                score = self.rand.randint(720, 780)
                bounces = 0
                balance = 50_000
                notes = (
                    "Declined: net monthly business income is below ₹35,000 "
                    "floor for self-employed applicants (POL-EMP-003)."
                )
            elif flavor == "se_excess_foir":
                income = self.rand.randint(50_000, 90_000)
                amount = self.rand.randrange(350_000, 700_000, 10_000)
                tenure = 36
                emi = calculate_monthly_emi(amount, tenure)
                target_foir = self.rand.uniform(47.0, 55.0)
                obligations = max(5_000, round(income * (target_foir / 100.0)) - emi)
                score = self.rand.randint(705, 740)
                bounces = 0
                balance = round(emi * 1.5)
                notes = (
                    "Declined: FOIR exceeds 45% ceiling for self-employed "
                    "without compensating factors (POL-FOIR-002)."
                )
            elif flavor == "se_poor_cibil":
                income = self.rand.randint(60_000, 120_000)
                amount = self.rand.randrange(200_000, 500_000, 10_000)
                tenure = 36
                emi = calculate_monthly_emi(amount, tenure)
                obligations = self.rand.randint(5_000, 15_000)
                score = self.rand.randint(580, 645)
                bounces = 0
                balance = round(emi * 2.0)
                notes = "Declined: bureau score below 650 hard floor (POL-BUR-002)."
            else:  # se_extreme_foir
                income = self.rand.randint(50_000, 80_000)
                amount = self.rand.randrange(400_000, 800_000, 10_000)
                tenure = 36
                emi = calculate_monthly_emi(amount, tenure)
                target_foir = self.rand.uniform(62.0, 72.0)
                obligations = max(5_000, round(income * (target_foir / 100.0)) - emi)
                score = 720
                bounces = 0
                balance = round(emi * 1.5)
                notes = "Declined: FOIR exceeds 60% hard ceiling for self-employed (POL-FOIR-003)."

            annual_net = income * 12
            annual_gross = round(annual_net * 1.30)
            annual_tax = round((annual_gross - annual_net) * 0.80)

            itr_txt = render_itr_v(
                applicant_name=name,
                pan_number=pan,
                assessment_year="2026-27",
                annual_gross_income=annual_gross,
                total_tax_paid=annual_tax,
                net_annual_income=annual_net,
                num_variant=num_var,
            )
            obligations_list = _split_obligations(obligations, self.rand)
            statement_txt = render_bank_statement(
                bank,
                name,
                "409182390192",
                income,
                balance,
                obligations_list,
                bounces,
                num_variant=num_var,
                closing_balance_variant=closing_var,
                is_business_account=True,
            )
            cibil_txt = render_cibil_report(name, pan, score, max(1, len(obligations_list)))

            docs = [
                DocumentData(
                    type=DocumentType.ITR,
                    file_name="itr_v_acknowledgement.pdf",
                    raw_text=itr_txt,
                ),
                DocumentData(
                    type=DocumentType.BANK_STATEMENT,
                    file_name="bank_statement.pdf",
                    raw_text=statement_txt,
                ),
                DocumentData(
                    type=DocumentType.KYC_ID,
                    file_name="cibil.pdf",
                    raw_text=cibil_txt,
                ),
            ]
        else:
            flavor = self.rand.choice(
                [
                    "poor_cibil",
                    "excessive_bounces",
                    "extreme_foir",
                    "over_limit",
                    "under_income",
                ]
            )
            employment_type = "SALARIED"

            income = self.rand.randint(45_000, 95_000)
            obligations = self.rand.randint(10_000, 20_000)
            amount = self.rand.randrange(300_000, 700_000, 10_000)
            tenure = self.rand.choice([24, 36, 48])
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
                emi = calculate_monthly_emi(amount, tenure)
                target_foir = self.rand.uniform(67.0, 78.0)
                obligations = max(5_000, round(income * (target_foir / 100.0)) - emi)
                notes = "Declined due to FOIR exceeding 65% hard ceiling."
            elif flavor == "under_income":
                income = self.rand.randint(12_000, 18_000)
                obligations = self.rand.randint(1_000, 3_000)
                amount = self.rand.randrange(100_000, 200_000, 10_000)
                notes = (
                    "Declined: net monthly income below ₹20,000 floor "
                    "for salaried applicants (POL-EMP-003)."
                )
            else:  # over_limit
                amount = self.rand.randrange(2_200_000, 3_500_000, 50_000)
                notes = "Declined due to loan amount exceeding ₹2,000,000 limit."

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
            employment_type=employment_type,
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
            decisive_clause_ids=oracle_res.decisive_clause_ids,
            supporting_clause_ids=oracle_res.supporting_clause_ids,
            acceptable_recommendations=oracle_res.acceptable_recommendations,
            strictest_recommendation=oracle_res.strictest_recommendation,
            category=CaseCategory.CLEAR_DECLINE,
            difficulty=CaseDifficulty.EASY,
            notes=notes,
        )

    def _generate_review(self, case_id: str, is_self_employed: bool = False) -> GoldenCase:
        name = self._random_name()
        pan = _make_pan(name, self.rand)
        company = self.rand.choice(COMPANIES)
        bank = self.rand.choice(BANKS)
        purpose = self.rand.choice(PURPOSES)

        num_var = self.rand.randint(0, 4)
        closing_var = self.rand.choice([True, False])

        if is_self_employed:
            flavor = self.rand.choice(
                ["se_score_review", "se_compensating_factors", "se_low_balance", "se_bounces_3_4"]
            )
            employment_type = "SELF_EMPLOYED"

            income = self.rand.randint(70_000, 130_000)
            amount = self.rand.randrange(250_000, 550_000, 10_000)
            tenure = self.rand.choice([24, 36, 48])
            emi = calculate_monthly_emi(amount, tenure)
            obligations = self.rand.randint(0, max(0, round(income * 0.28) - emi))
            score = self.rand.randint(720, 780)
            bounces = 0
            balance = round(emi * 2.0)

            if flavor == "se_score_review":
                score = self.rand.randint(681, 699)
                notes = "Review: bureau score in 680-699 review band (POL-BUR-001)."
            elif flavor == "se_compensating_factors":
                target_foir = round(self.rand.uniform(46.0, 49.0), 2)
                obligations = round(income * (target_foir / 100.0)) - emi
                score = self.rand.randint(760, 820)
                balance = round(emi * self.rand.uniform(3.5, 5.0))
                bounces = 0
                notes = (
                    "Review: FOIR exceeds 45% ceiling but strong "
                    "compensating factors present (POL-DISC-001)."
                )
            elif flavor == "se_low_balance":
                balance = round(emi * self.rand.uniform(0.60, 0.85))
                notes = "Review: average bank balance below proposed monthly EMI (POL-BANK-002)."
            else:  # se_bounces_3_4
                bounces = self.rand.choice([3, 4])
                notes = (
                    f"Review: moderate banking conduct concern "
                    f"({bounces} bounces in 6m per POL-BANK-001)."
                )

            annual_net = income * 12
            annual_gross = round(annual_net * 1.30)
            annual_tax = round((annual_gross - annual_net) * 0.80)

            itr_txt = render_itr_v(
                applicant_name=name,
                pan_number=pan,
                assessment_year="2026-27",
                annual_gross_income=annual_gross,
                total_tax_paid=annual_tax,
                net_annual_income=annual_net,
                num_variant=num_var,
            )
            obligations_list = _split_obligations(obligations, self.rand)
            statement_txt = render_bank_statement(
                bank,
                name,
                "409182390192",
                income,
                balance,
                obligations_list,
                bounces,
                num_variant=num_var,
                closing_balance_variant=closing_var,
                is_business_account=True,
            )
            cibil_txt = render_cibil_report(name, pan, score, max(1, len(obligations_list)))

            docs = [
                DocumentData(
                    type=DocumentType.ITR,
                    file_name="itr_acknowledgement.pdf",
                    raw_text=itr_txt,
                ),
                DocumentData(
                    type=DocumentType.BANK_STATEMENT,
                    file_name="bank_statement.pdf",
                    raw_text=statement_txt,
                ),
                DocumentData(
                    type=DocumentType.KYC_ID,
                    file_name="cibil.pdf",
                    raw_text=cibil_txt,
                ),
            ]
        else:
            flavor = self.rand.choice(
                [
                    "score_680_699",
                    "bounces_3_4",
                    "low_balance",
                    "high_income_mult",
                    "compensating_factors",
                ]
            )
            employment_type = "SALARIED"

            income = self.rand.randint(65_000, 120_000)
            amount = self.rand.randrange(250_000, 600_000, 10_000)
            tenure = self.rand.choice([24, 36, 48])
            emi = calculate_monthly_emi(amount, tenure)
            obligations = self.rand.randint(0, max(0, round(income * 0.28) - emi))
            score = self.rand.randint(720, 780)
            bounces = 0
            balance = round(emi * 2.0)

            if flavor == "score_680_699":
                score = self.rand.randint(681, 699)
                notes = "Review: CIBIL score in 680-699 review band (POL-BUR-001)."
            elif flavor == "bounces_3_4":
                bounces = self.rand.choice([3, 4])
                notes = (
                    f"Review: moderate banking conduct concern "
                    f"({bounces} bounces in 6m per POL-BANK-001)."
                )
            elif flavor == "low_balance":
                balance = round(emi * self.rand.uniform(0.60, 0.85))
                notes = "Review: average bank balance below proposed monthly EMI (POL-BANK-002)."
            elif flavor == "high_income_mult":
                # Over 10x income must stay under FOIR ceiling
                # so outcome is REVIEW for that reason alone
                tenure = 60
                amount = round(income * self.rand.uniform(10.2, 11.2))
                emi = calculate_monthly_emi(amount, tenure)
                obligations = self.rand.randint(1_000, max(1_500, round(income * 0.04)))
                score = self.rand.randint(730, 800)
                bounces = 0
                balance = round(emi * 2.0)
                notes = (
                    "Review: requested loan exceeds 10x monthly income per "
                    "POL-LIM-001; FOIR remains within acceptable ceiling."
                )
            else:  # compensating_factors
                amount = self.rand.randrange(350_000, 700_000, 10_000)
                tenure = 36
                emi = calculate_monthly_emi(amount, tenure)
                target_foir = round(self.rand.uniform(51.0, 54.0), 2)
                obligations = round(income * (target_foir / 100.0)) - emi
                score = self.rand.randint(760, 820)
                balance = round(emi * self.rand.uniform(3.5, 5.0))
                bounces = 0
                notes = (
                    "Review: FOIR exceeds 50% ceiling but strong "
                    "compensating factors present (POL-DISC-001)."
                )

            gross = round(income * 1.2)
            deductions = round(income * 0.2)
            payslip_txt = render_payslip(
                company,
                name,
                "Analyst",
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
            employment_type=employment_type,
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
            decisive_clause_ids=oracle_res.decisive_clause_ids,
            supporting_clause_ids=oracle_res.supporting_clause_ids,
            acceptable_recommendations=oracle_res.acceptable_recommendations,
            strictest_recommendation=oracle_res.strictest_recommendation,
            category=CaseCategory.REVIEW,
            difficulty=CaseDifficulty.MEDIUM,
            notes=notes,
        )

    def _generate_boundary(self, case_id: str, flavor: str | None = None) -> GoldenCase:
        name = self._random_name()
        pan = _make_pan(name, self.rand)
        company = self.rand.choice(COMPANIES)
        bank = self.rand.choice(BANKS)
        purpose = self.rand.choice(PURPOSES)

        if flavor is None:
            flavor = self.rand.choice(
                [
                    "foir_exact_50",
                    "foir_just_over",
                    "score_700",
                    "score_699",
                    "score_680",
                    "score_679",
                    "bounces_2",
                    "bounces_3",
                    "bounces_5",
                    "balance_just_under_emi",
                ]
            )

        income = self.rand.randrange(70_000, 140_000, 2000)
        amount = self.rand.randrange(300_000, 600_000, 10_000)
        tenure = self.rand.choice([24, 36, 48])
        emi = calculate_monthly_emi(amount, tenure)
        score = self.rand.randint(730, 800)
        bounces = 0
        balance = round(emi * 2.0)
        obligations = self.rand.randint(0, max(0, round(income * 0.28) - emi))

        if flavor == "foir_exact_50":
            obligations = round(income * 0.50) - emi
            notes = "Boundary case: FOIR is exactly 50.0% (POL-FOIR-001 boundary)."
        elif flavor == "foir_just_over":
            target_foir = self.rand.uniform(50.05, 50.45)
            obligations = round(income * (target_foir / 100.0)) - emi
            while round(((obligations + emi) / income) * 100, 2) <= 50.00:
                obligations += 1
            while round(((obligations + emi) / income) * 100, 2) > 50.50:
                obligations -= 1
            score = self.rand.randint(710, 740)
            balance = round(emi * 1.5)
            calc_f = round(((obligations + emi) / income) * 100, 2)
            notes = (
                f"Boundary case: FOIR ({calc_f}%) just exceeds 50.0% ceiling "
                f"without compensating factors."
            )
        elif flavor == "score_700":
            score = 700
            notes = "Boundary case: CIBIL score is exactly 700 (minimum acceptable prime score)."
        elif flavor == "score_699":
            score = 699
            notes = "Boundary case: CIBIL score is 699 (upper edge of 680-699 review band)."
        elif flavor == "score_680":
            score = 680
            notes = "Boundary case: CIBIL score is exactly 680 (floor of review band)."
        elif flavor == "score_679":
            score = 679
            notes = (
                "Boundary case: CIBIL score is 679 (just below 680 review floor, "
                "triggering decline)."
            )
        elif flavor == "bounces_2":
            bounces = 2
            notes = "Boundary case: exactly 2 bounces (upper limit of acceptable banking conduct)."
        elif flavor == "bounces_3":
            bounces = 3
            notes = (
                "Boundary case: exactly 3 bounces (just into review band for banking conduct)."
            )
        elif flavor == "bounces_5":
            bounces = 5
            notes = "Boundary case: exactly 5 bounces (just over >4 limit, triggering decline)."
        else:  # balance_just_under_emi
            balance = max(1000, emi - self.rand.randint(150, 1200))
            notes = (
                "Boundary case: average bank balance just below "
                "proposed monthly EMI (POL-BANK-002)."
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
            decisive_clause_ids=oracle_res.decisive_clause_ids,
            supporting_clause_ids=oracle_res.supporting_clause_ids,
            acceptable_recommendations=oracle_res.acceptable_recommendations,
            strictest_recommendation=oracle_res.strictest_recommendation,
            category=CaseCategory.BOUNDARY,
            difficulty=CaseDifficulty.HARD,
            notes=notes,
        )

    def _generate_missing_data(self, case_id: str, flavor: str | None = None) -> GoldenCase:
        name = self._random_name()
        pan = _make_pan(name, self.rand)
        company = self.rand.choice(COMPANIES)
        bank = self.rand.choice(BANKS)
        purpose = self.rand.choice(PURPOSES)

        if flavor is None:
            flavor = self.rand.choice(
                ["missing_bureau", "missing_income", "missing_bank_statement"]
            )

        amount = self.rand.randrange(200_000, 500_000, 10_000)
        tenure = self.rand.choice([24, 36, 48])
        emi = calculate_monthly_emi(amount, tenure)

        income: int | None = self.rand.randint(55_000, 120_000)
        obligations: int | None = self.rand.randint(5_000, 15_000)
        score: int | None = self.rand.randint(720, 780)
        balance: int | None = round(emi * 2.0)
        bounces: int | None = 0

        docs: list[DocumentData] = []
        num_var = self.rand.randint(0, 4)
        closing_var = self.rand.choice([True, False])
        facts: CaseFacts | None = None

        if flavor == "missing_bureau":
            score = None
            notes = "Bureau report missing / ungenerated."
            assert income is not None
            assert obligations is not None
            obligations_list = _split_obligations(obligations, self.rand)
            docs.append(
                DocumentData(
                    type=DocumentType.PAYSLIP,
                    file_name="payslip.pdf",
                    raw_text=render_payslip(
                        company,
                        name,
                        "Officer",
                        "August 2026",
                        round(income * 1.25),
                        income,
                        round(income * 0.25),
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
            assert obligations is not None
            obligations_list = _split_obligations(obligations, self.rand)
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
                    raw_text=render_cibil_report(
                        name, pan, score or 750, max(1, len(obligations_list))
                    ),
                )
            )
        else:  # missing_bank_statement
            balance = None
            bounces = None
            # Bank-statement-missing cases: gold monthlyObligations must be null
            obligations = None
            notes = "Bank statement missing / unverified."
            facts = CaseFacts(bank_statement_missing=True)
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
                        round(income * 1.25),
                        income,
                        round(income * 0.25),
                        num_variant=num_var,
                    ),
                )
            )
            docs.append(
                DocumentData(
                    type=DocumentType.KYC_ID,
                    file_name="bureau.pdf",
                    raw_text=render_cibil_report(name, pan, score or 750, 1),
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

        oracle_res = evaluate_policy(app, extracted, facts=facts)

        return GoldenCase(
            case_id=case_id,
            application=app,
            documents=docs,
            gold_extracted=extracted,
            gold_clause_ids=oracle_res.triggered_clause_ids,
            decisive_clause_ids=oracle_res.decisive_clause_ids,
            supporting_clause_ids=oracle_res.supporting_clause_ids,
            facts=facts,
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
        verified_bank_credit = self.rand.randint(55_000, 95_000)
        discrepancy_factor = self.rand.uniform(1.20, 1.45)
        payslip_net = round(verified_bank_credit * discrepancy_factor)
        payslip_gross = round(payslip_net * 1.25)
        payslip_deductions = payslip_gross - payslip_net

        amount = self.rand.randrange(250_000, 550_000, 10_000)
        tenure = self.rand.choice([24, 36, 48])
        emi = calculate_monthly_emi(amount, tenure)
        obligations_total = self.rand.randint(5_000, max(6_000, round(verified_bank_credit * 0.22)))
        obligations_list = _split_obligations(obligations_total, self.rand)
        score = self.rand.randint(720, 790)
        balance = round(emi * 2.5)

        # Per POL-DOC-002, the lower verified bank credit must be used
        income = verified_bank_credit
        facts = CaseFacts(income_conflict_over_15pct=True)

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

        oracle_res = evaluate_policy(app, extracted, facts=facts)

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
            decisive_clause_ids=oracle_res.decisive_clause_ids,
            supporting_clause_ids=oracle_res.supporting_clause_ids,
            facts=facts,
            acceptable_recommendations=oracle_res.acceptable_recommendations,
            strictest_recommendation=oracle_res.strictest_recommendation,
            category=CaseCategory.CONFLICTING_DOCUMENTS,
            difficulty=CaseDifficulty.HARD,
            notes="Discrepancy between declared payslip and bank credit.",
        )


if __name__ == "__main__":
    cases_p, manifest_p, sample_p = DatasetGenerator.generate_and_save()
    print(f"Generated {cases_p}, {manifest_p}, {sample_p}")
