"""Text templates for realistic financial document synthesis."""


def render_payslip(
    company_name: str,
    applicant_name: str,
    designation: str,
    month_year: str,
    gross_pay: int,
    net_pay: int,
    deductions: int,
    tenure_years: int = 3,
) -> str:
    """Render a realistic corporate salary slip with gross, deductions, and net pay."""
    epf = round(deductions * 0.45)
    tax = round(deductions * 0.40)
    pt = deductions - epf - tax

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
        f"Basic Salary     : ₹{round(gross_pay * 0.50):,d}       Provident Fund (EPF) : ₹{epf:,d}\n"
        f"House Rent Allow : ₹{round(gross_pay * 0.30):,d}       Professional Tax (PT): ₹{pt:,d}\n"
        f"Special Allowance: ₹{round(gross_pay * 0.20):,d}       Income Tax (TDS)     : ₹{tax:,d}\n"
        f"----------------------------------------------------------------------\n"
        f"GROSS EARNINGS   : ₹{gross_pay:,d}\n"
        f"TOTAL DEDUCTIONS : ₹{deductions:,d}\n"
        f"NET TAKE-HOME PAY: ₹{net_pay:,d}\n"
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
) -> str:
    """Render a comprehensive 6-month bank statement summary."""
    lines = [
        f"{bank_name.upper()} — STATEMENT OF ACCOUNT",
        f"Account Holder: {applicant_name} | A/C No: {account_num} | Period: {period}",
    ]
    if avg_balance is not None:
        lines.append(f"Average Monthly Balance (AMB): ₹{avg_balance:,d}")
    else:
        lines.append("Average Monthly Balance (AMB): Uncomputed / Not Available")

    if salary_credit is not None:
        lines.append(f"Recurring Monthly Salary Credits: ₹{salary_credit:,d} (Direct NEFT/RTGS)")
    else:
        lines.append("Salary Credits: No recurring corporate salary credits observed")

    if obligations:
        lines.append("Active Monthly Loan Debits / Recurring EMIs:")
        total_emi = 0
        for name, amount in obligations:
            lines.append(f"  - Auto-Debit [{name}]: ₹{amount:,d}/month")
            total_emi += amount
        lines.append(f"Total Monthly Debt Service Outgo: ₹{total_emi:,d}")
    else:
        lines.append("Active Monthly Loan Debits: None (Zero ongoing loan auto-debits)")

    if bounces > 0:
        lines.append(
            f"Adverse Banking Events: {bounces} Cheque Return / Auto-Debit Inward "
            f"Bounce(s) recorded in trailing 6 months due to Insufficient Funds"
        )
    else:
        lines.append("Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.")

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
) -> str:
    """Render an Income Tax Return (ITR-V) acknowledgement."""
    monthly_equivalent = round(net_annual_income / 12.0)
    return (
        f"INDIAN INCOME TAX RETURN VERIFICATION FORM (ITR-V)\n"
        f"Assessment Year: {assessment_year} | e-Filing Acknowledgement: 981240182910\n"
        f"Name of Assessee: {applicant_name} | PAN: {pan_number}\n"
        f"Filing Status: Verified electronically | Form: ITR-4 (Presumptive / Business)\n"
        f"Gross Total Income           : ₹{annual_gross_income:,d}\n"
        f"Total Deductions (Chapter VI): ₹{annual_gross_income - net_annual_income:,d}\n"
        f"Net Taxable Income           : ₹{net_annual_income:,d}\n"
        f"Derived Monthly Net Income   : ₹{monthly_equivalent:,d}\n"
        f"Total Tax and Cess Paid      : ₹{total_tax_paid:,d}\n"
    )
