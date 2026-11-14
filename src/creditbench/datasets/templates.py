"""Text templates for realistic financial document synthesis."""

from __future__ import annotations


def format_indian_number(amount: int) -> str:
    """Format an integer using Indian numbering format (e.g. 1,50,000)."""
    s = str(abs(amount))
    if len(s) <= 3:
        formatted = s
    else:
        last3 = s[-3:]
        remaining = s[:-3]
        chunks: list[str] = []
        while len(remaining) > 2:
            chunks.append(remaining[-2:])
            remaining = remaining[:-2]
        if remaining:
            chunks.append(remaining)
        chunks.reverse()
        formatted = ",".join(chunks) + "," + last3
    return f"-{formatted}" if amount < 0 else formatted


def format_inr(amount: int, variant: int = 0) -> str:
    """Format an amount into INR string with varying formats."""
    num_str = format_indian_number(amount)
    match variant % 5:
        case 0:
            return f"₹{num_str}"
        case 1:
            return f"INR {num_str}"
        case 2:
            return f"Rs. {num_str}"
        case 3:
            return f"₹{num_str}.00"
        case _:
            return f"₹{abs(amount)}"


def render_payslip(
    company_name: str,
    applicant_name: str,
    designation: str,
    month_year: str,
    gross_pay: int,
    net_pay: int,
    deductions: int,
    tenure_years: int = 3,
    num_variant: int = 0,
) -> str:
    """Render a realistic corporate salary slip with gross, deductions, and net pay.

    Notice: No pre-computed deductions total is provided.
    """
    epf = round(deductions * 0.45)
    tax = round(deductions * 0.40)
    pt = deductions - epf - tax

    gross_fmt = format_inr(gross_pay, num_variant)
    net_fmt = format_inr(net_pay, num_variant)
    basic_fmt = format_inr(round(gross_pay * 0.50), num_variant)
    hra_fmt = format_inr(round(gross_pay * 0.30), num_variant)
    special_fmt = format_inr(round(gross_pay * 0.20), num_variant)
    epf_fmt = format_inr(epf, num_variant)
    pt_fmt = format_inr(pt, num_variant)
    tax_fmt = format_inr(tax, num_variant)

    return (
        f"======================================================================\n"
        f"                    SALARY SLIP — {company_name.upper()}\n"
        f"======================================================================\n"
        f"Employee Name    : {applicant_name}\n"
        f"Designation      : {designation}\n"
        f"Pay Period       : {month_year}\n"
        f"Tenure           : {tenure_years} years (Confirmed, Full-time)\n"
        f"----------------------------------------------------------------------\n"
        f"EARNINGS                          DEDUCTIONS\n"
        f"Basic Salary     : {basic_fmt:<18} Provident Fund (EPF) : {epf_fmt}\n"
        f"House Rent Allow : {hra_fmt:<18} Professional Tax (PT): {pt_fmt}\n"
        f"Special Allowance: {special_fmt:<18} Income Tax (TDS)     : {tax_fmt}\n"
        f"----------------------------------------------------------------------\n"
        f"GROSS EARNINGS   : {gross_fmt}\n"
        f"NET TAKE-HOME PAY: {net_fmt}\n"
        f"Payment Mode     : Direct Electronic Bank Credit\n"
        f"======================================================================\n"
    )


def render_bank_statement(
    bank_name: str,
    applicant_name: str,
    account_num: str,
    salary_credit: int | None,
    avg_balance: int | None,
    obligations: list[tuple[str, int]],
    bounces: int,
    period: str = "Apr - Sep 2026",
    num_variant: int = 0,
    closing_balance_variant: bool = False,
    is_business_account: bool = False,
) -> str:
    """Render a comprehensive 6-month bank statement summary.

    Notice: No pre-computed totals or summaries. Debits and bounces are itemized.
    """
    lines = [
        f"{bank_name.upper()} — STATEMENT OF ACCOUNT",
        f"Account Holder: {applicant_name} | A/C No: {account_num} | Period: {period}",
    ]

    # Average balance or monthly closing balances
    if avg_balance is None:
        lines.append("Average Monthly Balance (AMB): Uncomputed / Not Available")
    elif closing_balance_variant:
        lines.append("Monthly Statement Closing Balances (Trailing 6 Months):")
        months = [
            "30-Apr-2026",
            "31-May-2026",
            "30-Jun-2026",
            "31-Jul-2026",
            "31-Aug-2026",
            "30-Sep-2026",
        ]
        # Construct 6 closing balances such that their rounded mean equals avg_balance exactly
        o1 = round(avg_balance * 0.05)
        o2 = -round(avg_balance * 0.04)
        o3 = round(avg_balance * 0.03)
        o4 = -round(avg_balance * 0.06)
        o5 = round(avg_balance * 0.02)
        b1 = avg_balance + o1
        b2 = avg_balance + o2
        b3 = avg_balance + o3
        b4 = avg_balance + o4
        b5 = avg_balance + o5
        b6 = 6 * avg_balance - (b1 + b2 + b3 + b4 + b5)
        for m, m_bal in zip(months, [b1, b2, b3, b4, b5, b6], strict=False):
            lines.append(f"  - {m} Closing Balance: {format_inr(m_bal, num_variant)}")
    else:
        lines.append(f"Average Monthly Balance (AMB): {format_inr(avg_balance, num_variant)}")

    # Salary credits / Business receipts
    if is_business_account:
        lines.append("Business Receipts & Customer Credits (Trailing 6 Months):")
        customer_receipts = [
            ("Client Settlement / Enterprise IT Corp", round((salary_credit or 80_000) * 0.42)),
            ("Customer Invoice Payment / Apex Logistics", round((salary_credit or 80_000) * 0.35)),
            ("Consulting Fee / Zenith Global", round((salary_credit or 80_000) * 0.48)),
            ("Vendor Remittance / Skyline Traders", round((salary_credit or 80_000) * 0.28)),
            ("Commercial Contract / Alpha Retailers", round((salary_credit or 80_000) * 0.38)),
        ]
        for desc, amt in customer_receipts:
            lines.append(f"  - CR: {format_inr(amt, num_variant)} ({desc})")
    elif salary_credit is not None:
        lines.append(
            f"Recurring Monthly Salary Credits: {format_inr(salary_credit, num_variant)} "
            "(Direct NEFT/RTGS Corporate Payroll)"
        )
    else:
        lines.append("Salary Credits: No recurring corporate salary credits observed")

    # Itemized active EMIs without pre-computed total
    if obligations:
        lines.append("Active Monthly Loan Debits / Recurring Mandates:")
        for name, amount in obligations:
            lines.append(f"  - Auto-Debit [{name}]: {format_inr(amount, num_variant)}/month")
    else:
        lines.append(
            "Active Monthly Loan Debits / Recurring Mandates: None (Zero ongoing auto-debits)"
        )

    # Bounces listed as individual returned-debit lines
    if bounces > 0:
        lines.append("Returned Debit / Mandate Dishonour Log:")
        bounce_dates = [
            ("14-May-2026", "CHQ RETURN (INWARD)", "INSUFFICIENT FUNDS", "CHQ-104928"),
            ("08-Jun-2026", "ECS MANDATE RETURN", "BALANCE INSUFFICIENT", "UMRN-81920"),
            ("19-Jul-2026", "NACH DEBIT BOUNCE", "DRAWEE BALANCE EXHAUSTED", "ACH-40192"),
            ("02-Aug-2026", "ECS RETURN", "FUNDS INSUFFICIENT", "UMRN-81921"),
            ("15-Aug-2026", "INWARD CHEQUE RETURN", "REFER TO DRAWER", "CHQ-104930"),
            ("05-Sep-2026", "NACH DEBIT BOUNCE", "BALANCE INSUFFICIENT", "ACH-40195"),
            ("12-Sep-2026", "ECS RETURN", "INSUFFICIENT FUNDS", "UMRN-81925"),
            ("20-Sep-2026", "CHQ RETURN (INWARD)", "FUNDS INSUFFICIENT", "CHQ-104935"),
        ]
        for i in range(bounces):
            date, b_type, reason, ref = bounce_dates[i % len(bounce_dates)]
            lines.append(f"  - [{date}] {b_type} — REASON: {reason} ({ref})")
    else:
        lines.append(
            "Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. "
            "Conduct clean."
        )

    return "\n".join(lines)


def render_cibil_report(
    applicant_name: str,
    pan_number: str,
    cibil_score: int | None,
    active_loans_count: int,
    dpd_history: str = "000/000/000",
) -> str:
    """Render a credit bureau report summary."""
    if cibil_score is None:
        return (
            f"TRANSUNION CIBIL CREDIT INFORMATION REPORT\n"
            f"Subject: {applicant_name} | PAN: {pan_number}\n"
            f"Report Status: INSUFFICIENT DATA / NO HIT (Bureau score ungenerated)\n"
            f"Active Accounts: 0 | Enquiries (Past 90d): 0\n"
        )

    if cibil_score >= 750:
        band = "Excellent"
    elif cibil_score >= 700:
        band = "Good"
    elif cibil_score >= 680:
        band = "Fair"
    else:
        band = "Poor"
    return (
        f"TRANSUNION CIBIL CREDIT INFORMATION REPORT\n"
        f"Subject: {applicant_name} | PAN: {pan_number}\n"
        f"CIBIL Score: {cibil_score} (Rating: {band})\n"
        f"Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)\n"
        f"Active Accounts: {active_loans_count} | Days Past Due (DPD) 12m: {dpd_history}\n"
        f"Recent Enquiries (Trailing 90 Days): 1\n"
        f"Derogatory Records (Write-Off / Suit Filed): None\n"
    )


def render_itr_v(
    applicant_name: str,
    pan_number: str,
    assessment_year: str,
    annual_gross_income: int,
    total_tax_paid: int,
    net_annual_income: int,
    num_variant: int = 0,
) -> str:
    """Render an Income Tax Return (ITR-V) acknowledgement."""
    gross_fmt = format_inr(annual_gross_income, num_variant)
    ded_fmt = format_inr(annual_gross_income - net_annual_income, num_variant)
    net_fmt = format_inr(net_annual_income, num_variant)
    tax_fmt = format_inr(total_tax_paid, num_variant)

    return (
        f"INDIAN INCOME TAX RETURN VERIFICATION FORM (ITR-V)\n"
        f"Assessment Year: {assessment_year} | e-Filing Acknowledgement: 981240182910\n"
        f"Name of Assessee: {applicant_name} | PAN: {pan_number}\n"
        f"Filing Status: Verified electronically | Form: ITR-4 (Presumptive / Business)\n"
        f"Gross Total Income           : {gross_fmt}\n"
        f"Total Deductions (Chapter VI): {ded_fmt}\n"
        f"Net Taxable Income           : {net_fmt}\n"
        f"Total Tax and Cess Paid      : {tax_fmt}\n"
    )
