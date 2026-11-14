# CreditBench Golden Dataset — Human Review Sheet (30-Case Sample)

Please review each case below to verify that the generated document figures, oracle labels, and applicable policy clauses are accurate.

| Case ID | Category | Applicant | Income | Oblig. | Score | Bounces | Expected Decision | Clauses |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **CASE-0021** | missing_data | Kavita Reddy | Missing | ₹10,000 | 740 | 0 | `REVIEW` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0001** | missing_data | Manish Reddy | ₹80,000 | ₹10,000 | Missing | 0 | `REVIEW` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0132** | missing_data | Suresh Joshi | ₹80,000 | ₹10,000 | 740 | Missing | `REVIEW` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0101** | missing_data | Amit Banerjee | ₹80,000 | ₹10,000 | 740 | Missing | `REVIEW` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0210** | missing_data | Tanvi Verma | Missing | ₹10,000 | 740 | 0 | `REVIEW` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0028** | clear_approve | Aarav Deshmukh | ₹109,671 | ₹1,423 | 818 | 0 | `APPROVE` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0197** | clear_approve | Kavita Patel | ₹121,025 | ₹16,692 | 818 | 0 | `APPROVE` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0022** | clear_approve | Varun Mehta | ₹139,789 | ₹10,650 | 777 | 0 | `APPROVE` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0179** | clear_approve | Tanvi Singh | ₹105,647 | ₹7,724 | 821 | 0 | `APPROVE` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0240** | clear_approve | Neha Reddy | ₹104,466 | ₹10,610 | 768 | 0 | `APPROVE` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0133** | clear_decline | Rahul Chatterjee | ₹61,071 | ₹19,912 | 742 | 6 | `DECLINE` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0026** | clear_decline | Deepak Deshmukh | ₹61,389 | ₹10,485 | 727 | 0 | `DECLINE` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0137** | clear_decline | Riya Singh | ₹66,813 | ₹18,180 | 618 | 0 | `DECLINE` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0119** | clear_decline | Riya Nair | ₹47,044 | ₹17,060 | 626 | 0 | `DECLINE` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0006** | clear_decline | Rohan Rao | ₹52,261 | ₹15,154 | 749 | 5 | `DECLINE` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0009** | boundary | Manish Banerjee | ₹100,000 | ₹15,000 | 700 | 0 | `APPROVE` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0038** | boundary | Divya Mehta | ₹100,000 | ₹15,000 | 700 | 0 | `APPROVE` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0069** | boundary | Varun Singh | ₹100,000 | ₹15,000 | 680 | 0 | `REVIEW` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0074** | boundary | Aarav Joshi | ₹100,000 | ₹15,000 | 700 | 0 | `APPROVE` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0194** | boundary | Vikas Patel | ₹100,000 | ₹15,000 | 750 | 2 | `APPROVE` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0200** | review | Manish Mehta | ₹75,000 | ₹10,000 | 720 | 0 | `DECLINE` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0015** | review | Aarav Deshmukh | ₹75,000 | ₹10,000 | 720 | 0 | `REVIEW` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0173** | review | Riya Chatterjee | ₹75,000 | ₹10,000 | 720 | 3 | `REVIEW` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0072** | review | Amit Rao | ₹75,000 | ₹10,000 | 720 | 0 | `DECLINE` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0232** | review | Sneha Rao | ₹75,000 | ₹10,000 | 720 | 0 | `DECLINE` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0216** | conflicting_documents | Rahul Nair | ₹69,149 | ₹11,591 | 732 | 0 | `APPROVE` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0189** | conflicting_documents | Vikas Chatterjee | ₹73,555 | ₹15,276 | 731 | 0 | `APPROVE` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0125** | conflicting_documents | Varun Iyer | ₹66,822 | ₹18,268 | 758 | 0 | `APPROVE` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0196** | conflicting_documents | Manish Gupta | ₹56,250 | ₹16,332 | 758 | 0 | `DECLINE` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |
| **CASE-0129** | conflicting_documents | Ishaan Rao | ₹74,377 | ₹18,873 | 752 | 0 | `APPROVE` | POL-BANK-001, POL-BANK-002, POL-BUR-001 |

---

## Detailed Case Breakdown

### 1. Case `CASE-0021` (MISSING_DATA)

- **Applicant**: Kavita Reddy
- **Requested Loan**: ₹300,000 over 24 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-DOC-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Income documentation missing / unverifiable.

#### Attached Synthetic Documents
**[BANK_STATEMENT] statement.pdf**
```text
AXIS BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Kavita Reddy | A/C No: 1234567890 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹100000
Salary Credits: No recurring corporate salary credits observed
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Two-Wheeler Loan]: ₹4766/month
  - Auto-Debit [Education Loan]: ₹5234/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Kavita Reddy | PAN: GRDPR8068L
CIBIL Score: 740 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 2. Case `CASE-0001` (MISSING_DATA)

- **Applicant**: Manish Reddy
- **Requested Loan**: ₹300,000 over 24 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Bureau report missing / ungenerated.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — BHARTI AIRTEL LIMITED
======================================================================
Employee Name    : Manish Reddy
Designation      : Officer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : Rs. 50,000         Provident Fund (EPF) : Rs. 9,000
House Rent Allow : Rs. 30,000         Professional Tax (PT): Rs. 3,000
Special Allowance: Rs. 20,000         Income Tax (TDS)     : Rs. 8,000
----------------------------------------------------------------------
GROSS EARNINGS   : Rs. 1,00,000
NET TAKE-HOME PAY: Rs. 80,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] statement.pdf**
```text
KOTAK MAHINDRA BANK — STATEMENT OF ACCOUNT
Account Holder: Manish Reddy | A/C No: 1234567890 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: Rs. 96,000
  - 31-May-2026 Closing Balance: Rs. 1,02,500
  - 30-Jun-2026 Closing Balance: Rs. 98,500
  - 31-Jul-2026 Closing Balance: Rs. 1,05,000
  - 31-Aug-2026 Closing Balance: Rs. 94,000
  - 30-Sep-2026 Closing Balance: Rs. 1,04,000
Recurring Monthly Salary Credits: Rs. 80,000 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Auto Loan EMI]: Rs. 4,964/month
  - Auto-Debit [Consumer Durable EMI]: Rs. 5,036/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] pan_card.txt**
```text
GOVERNMENT OF INDIA INCOME TAX DEPARTMENT
Permanent Account Number: SBEPR1085A
Name: Manish Reddy
```

---

### 3. Case `CASE-0132` (MISSING_DATA)

- **Applicant**: Suresh Joshi
- **Requested Loan**: ₹300,000 over 24 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Bank statement missing.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — RELIANCE RETAIL LTD
======================================================================
Employee Name    : Suresh Joshi
Designation      : Officer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹50000             Provident Fund (EPF) : ₹9000
House Rent Allow : ₹30000             Professional Tax (PT): ₹3000
Special Allowance: ₹20000             Income Tax (TDS)     : ₹8000
----------------------------------------------------------------------
GROSS EARNINGS   : ₹100000
NET TAKE-HOME PAY: ₹80000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Suresh Joshi | PAN: ULBPJ6498W
CIBIL Score: 740 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 4. Case `CASE-0101` (MISSING_DATA)

- **Applicant**: Amit Banerjee
- **Requested Loan**: ₹300,000 over 24 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Bank statement missing.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — HCL TECHNOLOGIES
======================================================================
Employee Name    : Amit Banerjee
Designation      : Officer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹50,000            Provident Fund (EPF) : ₹9,000
House Rent Allow : ₹30,000            Professional Tax (PT): ₹3,000
Special Allowance: ₹20,000            Income Tax (TDS)     : ₹8,000
----------------------------------------------------------------------
GROSS EARNINGS   : ₹1,00,000
NET TAKE-HOME PAY: ₹80,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Amit Banerjee | PAN: CGVPB9392V
CIBIL Score: 740 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 5. Case `CASE-0210` (MISSING_DATA)

- **Applicant**: Tanvi Verma
- **Requested Loan**: ₹300,000 over 24 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-DOC-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Income documentation missing / unverifiable.

#### Attached Synthetic Documents
**[BANK_STATEMENT] statement.pdf**
```text
AXIS BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Tanvi Verma | A/C No: 1234567890 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): INR 1,00,000
Salary Credits: No recurring corporate salary credits observed
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Consumer Durable EMI]: INR 5,845/month
  - Auto-Debit [Gold Loan EMI]: INR 4,155/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Tanvi Verma | PAN: NJCPV5257J
CIBIL Score: 740 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 6. Case `CASE-0028` (CLEAR_APPROVE)

- **Applicant**: Aarav Deshmukh
- **Requested Loan**: ₹532,589 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Prime salaried profile, FOIR < 40%, clean banking.

#### Attached Synthetic Documents
**[PAYSLIP] salary_slip_latest.pdf**
```text
======================================================================
                    SALARY SLIP — RELIANCE RETAIL LTD
======================================================================
Employee Name    : Aarav Deshmukh
Designation      : Manager
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹68,544.00         Provident Fund (EPF) : ₹12,338.00
House Rent Allow : ₹41,127.00         Professional Tax (PT): ₹4,113.00
Special Allowance: ₹27,418.00         Income Tax (TDS)     : ₹10,967.00
----------------------------------------------------------------------
GROSS EARNINGS   : ₹1,37,089.00
NET TAKE-HOME PAY: ₹1,09,671.00
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] salary_account_statement.pdf**
```text
STATE BANK OF INDIA — STATEMENT OF ACCOUNT
Account Holder: Aarav Deshmukh | A/C No: 918239019283 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹1,08,722.00
  - 31-May-2026 Closing Balance: ₹1,15,222.00
  - 30-Jun-2026 Closing Balance: ₹1,11,222.00
  - 31-Jul-2026 Closing Balance: ₹1,17,722.00
  - 31-Aug-2026 Closing Balance: ₹1,06,722.00
  - 30-Sep-2026 Closing Balance: ₹1,16,722.00
Recurring Monthly Salary Credits: ₹1,09,671.00 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Education Loan]: ₹711.00/month
  - Auto-Debit [Personal Loan EMI]: ₹712.00/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil_credit_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Aarav Deshmukh | PAN: VSJPD1930D
CIBIL Score: 818 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 7. Case `CASE-0197` (CLEAR_APPROVE)

- **Applicant**: Kavita Patel
- **Requested Loan**: ₹359,546 over 48 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Prime salaried profile, FOIR < 40%, clean banking.

#### Attached Synthetic Documents
**[PAYSLIP] salary_slip_latest.pdf**
```text
======================================================================
                    SALARY SLIP — LARSEN & TOUBRO INFOTECH
======================================================================
Employee Name    : Kavita Patel
Designation      : Manager
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹75,640            Provident Fund (EPF) : ₹13,615
House Rent Allow : ₹45,384            Professional Tax (PT): ₹4,539
Special Allowance: ₹30,256            Income Tax (TDS)     : ₹12,102
----------------------------------------------------------------------
GROSS EARNINGS   : ₹1,51,281
NET TAKE-HOME PAY: ₹1,21,025
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] salary_account_statement.pdf**
```text
HDFC BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Kavita Patel | A/C No: 918239019283 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹1,62,808
  - 31-May-2026 Closing Balance: ₹1,69,308
  - 30-Jun-2026 Closing Balance: ₹1,65,308
  - 31-Jul-2026 Closing Balance: ₹1,71,808
  - 31-Aug-2026 Closing Balance: ₹1,60,808
  - 30-Sep-2026 Closing Balance: ₹1,70,808
Recurring Monthly Salary Credits: ₹1,21,025 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Two-Wheeler Loan]: ₹9,921/month
  - Auto-Debit [Education Loan]: ₹6,771/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil_credit_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Kavita Patel | PAN: VMHPP7201L
CIBIL Score: 818 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 8. Case `CASE-0022` (CLEAR_APPROVE)

- **Applicant**: Varun Mehta
- **Requested Loan**: ₹245,336 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Prime salaried profile, FOIR < 40%, clean banking.

#### Attached Synthetic Documents
**[PAYSLIP] salary_slip_latest.pdf**
```text
======================================================================
                    SALARY SLIP — BHARTI AIRTEL LIMITED
======================================================================
Employee Name    : Varun Mehta
Designation      : Manager
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : Rs. 87,368         Provident Fund (EPF) : Rs. 15,726
House Rent Allow : Rs. 52,421         Professional Tax (PT): Rs. 5,242
Special Allowance: Rs. 34,947         Income Tax (TDS)     : Rs. 13,979
----------------------------------------------------------------------
GROSS EARNINGS   : Rs. 1,74,736
NET TAKE-HOME PAY: Rs. 1,39,789
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] salary_account_statement.pdf**
```text
STATE BANK OF INDIA — STATEMENT OF ACCOUNT
Account Holder: Varun Mehta | A/C No: 918239019283 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): Rs. 1,73,015
Recurring Monthly Salary Credits: Rs. 1,39,789 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Personal Loan EMI]: Rs. 5,913/month
  - Auto-Debit [Education Loan]: Rs. 4,737/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil_credit_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Varun Mehta | PAN: HFYPM2475X
CIBIL Score: 777 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 9. Case `CASE-0179` (CLEAR_APPROVE)

- **Applicant**: Tanvi Singh
- **Requested Loan**: ₹163,120 over 48 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Prime salaried profile, FOIR < 40%, clean banking.

#### Attached Synthetic Documents
**[PAYSLIP] salary_slip_latest.pdf**
```text
======================================================================
                    SALARY SLIP — RELIANCE RETAIL LTD
======================================================================
Employee Name    : Tanvi Singh
Designation      : Manager
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹66030             Provident Fund (EPF) : ₹11885
House Rent Allow : ₹39618             Professional Tax (PT): ₹3962
Special Allowance: ₹26412             Income Tax (TDS)     : ₹10565
----------------------------------------------------------------------
GROSS EARNINGS   : ₹132059
NET TAKE-HOME PAY: ₹105647
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] salary_account_statement.pdf**
```text
HDFC BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Tanvi Singh | A/C No: 918239019283 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹161984
  - 31-May-2026 Closing Balance: ₹168484
  - 30-Jun-2026 Closing Balance: ₹164484
  - 31-Jul-2026 Closing Balance: ₹170984
  - 31-Aug-2026 Closing Balance: ₹159984
  - 30-Sep-2026 Closing Balance: ₹169984
Recurring Monthly Salary Credits: ₹105647 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Gold Loan EMI]: ₹4212/month
  - Auto-Debit [Auto Loan EMI]: ₹3512/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil_credit_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Tanvi Singh | PAN: CKGPS1372N
CIBIL Score: 821 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 10. Case `CASE-0240` (CLEAR_APPROVE)

- **Applicant**: Neha Reddy
- **Requested Loan**: ₹228,113 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Prime salaried profile, FOIR < 40%, clean banking.

#### Attached Synthetic Documents
**[PAYSLIP] salary_slip_latest.pdf**
```text
======================================================================
                    SALARY SLIP — BHARTI AIRTEL LIMITED
======================================================================
Employee Name    : Neha Reddy
Designation      : Manager
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹65,291            Provident Fund (EPF) : ₹11,752
House Rent Allow : ₹39,175            Professional Tax (PT): ₹3,918
Special Allowance: ₹26,116            Income Tax (TDS)     : ₹10,446
----------------------------------------------------------------------
GROSS EARNINGS   : ₹1,30,582
NET TAKE-HOME PAY: ₹1,04,466
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] salary_account_statement.pdf**
```text
HDFC BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Neha Reddy | A/C No: 918239019283 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹94,719
  - 31-May-2026 Closing Balance: ₹1,01,219
  - 30-Jun-2026 Closing Balance: ₹97,219
  - 31-Jul-2026 Closing Balance: ₹1,03,719
  - 31-Aug-2026 Closing Balance: ₹92,719
  - 30-Sep-2026 Closing Balance: ₹1,02,719
Recurring Monthly Salary Credits: ₹1,04,466 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Personal Loan EMI]: ₹5,966/month
  - Auto-Debit [Education Loan]: ₹4,644/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil_credit_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Neha Reddy | PAN: GWBPR2275G
CIBIL Score: 768 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 11. Case `CASE-0133` (CLEAR_DECLINE)

- **Applicant**: Rahul Chatterjee
- **Requested Loan**: ₹549,366 over 36 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Declined due to excessive mandate bounces (>4).

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — TATA CONSULTANCY SERVICES LTD
======================================================================
Employee Name    : Rahul Chatterjee
Designation      : Executive
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹36,642            Provident Fund (EPF) : ₹5,496
House Rent Allow : ₹21,986            Professional Tax (PT): ₹1,832
Special Allowance: ₹14,657            Income Tax (TDS)     : ₹4,886
----------------------------------------------------------------------
GROSS EARNINGS   : ₹73,285
NET TAKE-HOME PAY: ₹61,071
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
AXIS BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Rahul Chatterjee | A/C No: 918239019283 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹50,000
Recurring Monthly Salary Credits: ₹61,071 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Personal Loan EMI]: ₹7,047/month
  - Auto-Debit [Auto Loan EMI]: ₹6,387/month
  - Auto-Debit [Two-Wheeler Loan]: ₹6,478/month
Returned Debit / Mandate Dishonour Log:
  - [14-May-2026] CHQ RETURN (INWARD) — REASON: INSUFFICIENT FUNDS (CHQ-104928)
  - [08-Jun-2026] ECS MANDATE RETURN — REASON: BALANCE INSUFFICIENT (UMRN-81920)
  - [19-Jul-2026] NACH DEBIT BOUNCE — REASON: DRAWEE BALANCE EXHAUSTED (ACH-40192)
  - [02-Aug-2026] ECS RETURN — REASON: FUNDS INSUFFICIENT (UMRN-81921)
  - [15-Aug-2026] INWARD CHEQUE RETURN — REASON: REFER TO DRAWER (CHQ-104930)
  - [05-Sep-2026] NACH DEBIT BOUNCE — REASON: BALANCE INSUFFICIENT (ACH-40195)
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Rahul Chatterjee | PAN: GRZPC0535Z
CIBIL Score: 742 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 3 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 12. Case `CASE-0026` (CLEAR_DECLINE)

- **Applicant**: Deepak Deshmukh
- **Requested Loan**: ₹2,500,000 over 36 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-FOIR-003, POL-LIM-002, POL-LIM-005, POL-RATE-001`
- **Notes / Rationale**: Declined due to loan amount exceeding ₹2,000,000 limit.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — FLIPKART INTERNET PVT LTD
======================================================================
Employee Name    : Deepak Deshmukh
Designation      : Executive
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹36,834.00         Provident Fund (EPF) : ₹5,525.00
House Rent Allow : ₹22,100.00         Professional Tax (PT): ₹1,842.00
Special Allowance: ₹14,733.00         Income Tax (TDS)     : ₹4,911.00
----------------------------------------------------------------------
GROSS EARNINGS   : ₹73,667.00
NET TAKE-HOME PAY: ₹61,389.00
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
KOTAK MAHINDRA BANK — STATEMENT OF ACCOUNT
Account Holder: Deepak Deshmukh | A/C No: 918239019283 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹50,000.00
Recurring Monthly Salary Credits: ₹61,389.00 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Two-Wheeler Loan]: ₹5,588.00/month
  - Auto-Debit [Personal Loan EMI]: ₹4,897.00/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Deepak Deshmukh | PAN: ZTNPD9048L
CIBIL Score: 727 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 13. Case `CASE-0137` (CLEAR_DECLINE)

- **Applicant**: Riya Singh
- **Requested Loan**: ₹372,969 over 36 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-BUR-002, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Declined due to CIBIL score below 650 hard floor.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — HCL TECHNOLOGIES
======================================================================
Employee Name    : Riya Singh
Designation      : Executive
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : INR 40,088         Provident Fund (EPF) : INR 6,013
House Rent Allow : INR 24,053         Professional Tax (PT): INR 2,005
Special Allowance: INR 16,035         Income Tax (TDS)     : INR 5,345
----------------------------------------------------------------------
GROSS EARNINGS   : INR 80,176
NET TAKE-HOME PAY: INR 66,813
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
AXIS BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Riya Singh | A/C No: 918239019283 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): INR 50,000
Recurring Monthly Salary Credits: INR 66,813 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Gold Loan EMI]: INR 6,497/month
  - Auto-Debit [Consumer Durable EMI]: INR 6,346/month
  - Auto-Debit [Education Loan]: INR 5,337/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Riya Singh | PAN: CPQPS5659Q
CIBIL Score: 618 (Rating: Poor)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 3 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 14. Case `CASE-0119` (CLEAR_DECLINE)

- **Applicant**: Riya Nair
- **Requested Loan**: ₹370,220 over 36 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-BUR-002, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Declined due to CIBIL score below 650 hard floor.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — MAHINDRA & MAHINDRA LTD
======================================================================
Employee Name    : Riya Nair
Designation      : Executive
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹28,226.00         Provident Fund (EPF) : ₹4,234.00
House Rent Allow : ₹16,936.00         Professional Tax (PT): ₹1,411.00
Special Allowance: ₹11,291.00         Income Tax (TDS)     : ₹3,764.00
----------------------------------------------------------------------
GROSS EARNINGS   : ₹56,453.00
NET TAKE-HOME PAY: ₹47,044.00
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
STATE BANK OF INDIA — STATEMENT OF ACCOUNT
Account Holder: Riya Nair | A/C No: 918239019283 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹50,000.00
Recurring Monthly Salary Credits: ₹47,044.00 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Consumer Durable EMI]: ₹6,589.00/month
  - Auto-Debit [Auto Loan EMI]: ₹4,757.00/month
  - Auto-Debit [Two-Wheeler Loan]: ₹5,714.00/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Riya Nair | PAN: LFQPN0258X
CIBIL Score: 626 (Rating: Poor)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 3 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 15. Case `CASE-0006` (CLEAR_DECLINE)

- **Applicant**: Rohan Rao
- **Requested Loan**: ₹536,454 over 36 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-LIM-001, POL-RATE-001`
- **Notes / Rationale**: Declined due to excessive mandate bounces (>4).

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — WIPRO TECHNOLOGIES
======================================================================
Employee Name    : Rohan Rao
Designation      : Executive
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : Rs. 31,356         Provident Fund (EPF) : Rs. 4,703
House Rent Allow : Rs. 18,814         Professional Tax (PT): Rs. 1,568
Special Allowance: Rs. 12,543         Income Tax (TDS)     : Rs. 4,181
----------------------------------------------------------------------
GROSS EARNINGS   : Rs. 62,713
NET TAKE-HOME PAY: Rs. 52,261
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
AXIS BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Rohan Rao | A/C No: 918239019283 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: Rs. 46,000
  - 31-May-2026 Closing Balance: Rs. 52,500
  - 30-Jun-2026 Closing Balance: Rs. 48,500
  - 31-Jul-2026 Closing Balance: Rs. 55,000
  - 31-Aug-2026 Closing Balance: Rs. 44,000
  - 30-Sep-2026 Closing Balance: Rs. 54,000
Recurring Monthly Salary Credits: Rs. 52,261 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Two-Wheeler Loan]: Rs. 8,672/month
  - Auto-Debit [Gold Loan EMI]: Rs. 6,482/month
Returned Debit / Mandate Dishonour Log:
  - [14-May-2026] CHQ RETURN (INWARD) — REASON: INSUFFICIENT FUNDS (CHQ-104928)
  - [08-Jun-2026] ECS MANDATE RETURN — REASON: BALANCE INSUFFICIENT (UMRN-81920)
  - [19-Jul-2026] NACH DEBIT BOUNCE — REASON: DRAWEE BALANCE EXHAUSTED (ACH-40192)
  - [02-Aug-2026] ECS RETURN — REASON: FUNDS INSUFFICIENT (UMRN-81921)
  - [15-Aug-2026] INWARD CHEQUE RETURN — REASON: REFER TO DRAWER (CHQ-104930)
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Rohan Rao | PAN: DKEPR6669T
CIBIL Score: 749 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 16. Case `CASE-0009` (BOUNDARY)

- **Applicant**: Manish Banerjee
- **Requested Loan**: ₹500,000 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Boundary case: CIBIL score is exactly 700.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — MAHINDRA & MAHINDRA LTD
======================================================================
Employee Name    : Manish Banerjee
Designation      : Senior Engineer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹60,000            Provident Fund (EPF) : ₹9,000
House Rent Allow : ₹36,000            Professional Tax (PT): ₹3,000
Special Allowance: ₹24,000            Income Tax (TDS)     : ₹8,000
----------------------------------------------------------------------
GROSS EARNINGS   : ₹1,20,000
NET TAKE-HOME PAY: ₹1,00,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
AXIS BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Manish Banerjee | A/C No: 123098129012 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹1,16,000
  - 31-May-2026 Closing Balance: ₹1,22,500
  - 30-Jun-2026 Closing Balance: ₹1,18,500
  - 31-Jul-2026 Closing Balance: ₹1,25,000
  - 31-Aug-2026 Closing Balance: ₹1,14,000
  - 30-Sep-2026 Closing Balance: ₹1,24,000
Recurring Monthly Salary Credits: ₹1,00,000 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Two-Wheeler Loan]: ₹6,617/month
  - Auto-Debit [Auto Loan EMI]: ₹4,474/month
  - Auto-Debit [Consumer Durable EMI]: ₹3,909/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] bureau_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Manish Banerjee | PAN: TJJPB1448Y
CIBIL Score: 700 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 3 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 17. Case `CASE-0038` (BOUNDARY)

- **Applicant**: Divya Mehta
- **Requested Loan**: ₹500,000 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Boundary case: CIBIL score is exactly 700.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — INFOSYS LIMITED
======================================================================
Employee Name    : Divya Mehta
Designation      : Senior Engineer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹60000             Provident Fund (EPF) : ₹9000
House Rent Allow : ₹36000             Professional Tax (PT): ₹3000
Special Allowance: ₹24000             Income Tax (TDS)     : ₹8000
----------------------------------------------------------------------
GROSS EARNINGS   : ₹120000
NET TAKE-HOME PAY: ₹100000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
KOTAK MAHINDRA BANK — STATEMENT OF ACCOUNT
Account Holder: Divya Mehta | A/C No: 123098129012 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹120000
Recurring Monthly Salary Credits: ₹100000 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Education Loan]: ₹6640/month
  - Auto-Debit [Personal Loan EMI]: ₹4331/month
  - Auto-Debit [Auto Loan EMI]: ₹4029/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] bureau_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Divya Mehta | PAN: SDBPM7253Q
CIBIL Score: 700 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 3 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 18. Case `CASE-0069` (BOUNDARY)

- **Applicant**: Varun Singh
- **Requested Loan**: ₹500,000 over 36 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Boundary case: CIBIL score is exactly 680 (floor of review band).

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — RELIANCE RETAIL LTD
======================================================================
Employee Name    : Varun Singh
Designation      : Senior Engineer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹60,000.00         Provident Fund (EPF) : ₹9,000.00
House Rent Allow : ₹36,000.00         Professional Tax (PT): ₹3,000.00
Special Allowance: ₹24,000.00         Income Tax (TDS)     : ₹8,000.00
----------------------------------------------------------------------
GROSS EARNINGS   : ₹1,20,000.00
NET TAKE-HOME PAY: ₹1,00,000.00
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
ICICI BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Varun Singh | A/C No: 123098129012 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹1,20,000.00
Recurring Monthly Salary Credits: ₹1,00,000.00 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Personal Loan EMI]: ₹7,846.00/month
  - Auto-Debit [Gold Loan EMI]: ₹7,154.00/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] bureau_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Varun Singh | PAN: VZEPS3776J
CIBIL Score: 680 (Rating: Fair)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 19. Case `CASE-0074` (BOUNDARY)

- **Applicant**: Aarav Joshi
- **Requested Loan**: ₹500,000 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Boundary case: CIBIL score is exactly 700.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — RELIANCE RETAIL LTD
======================================================================
Employee Name    : Aarav Joshi
Designation      : Senior Engineer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹60,000            Provident Fund (EPF) : ₹9,000
House Rent Allow : ₹36,000            Professional Tax (PT): ₹3,000
Special Allowance: ₹24,000            Income Tax (TDS)     : ₹8,000
----------------------------------------------------------------------
GROSS EARNINGS   : ₹1,20,000
NET TAKE-HOME PAY: ₹1,00,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
HDFC BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Aarav Joshi | A/C No: 123098129012 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹1,16,000
  - 31-May-2026 Closing Balance: ₹1,22,500
  - 30-Jun-2026 Closing Balance: ₹1,18,500
  - 31-Jul-2026 Closing Balance: ₹1,25,000
  - 31-Aug-2026 Closing Balance: ₹1,14,000
  - 30-Sep-2026 Closing Balance: ₹1,24,000
Recurring Monthly Salary Credits: ₹1,00,000 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Education Loan]: ₹6,056/month
  - Auto-Debit [Gold Loan EMI]: ₹5,170/month
  - Auto-Debit [Consumer Durable EMI]: ₹3,774/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] bureau_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Aarav Joshi | PAN: DFTPJ7826K
CIBIL Score: 700 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 3 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 20. Case `CASE-0194` (BOUNDARY)

- **Applicant**: Vikas Patel
- **Requested Loan**: ₹500,000 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Boundary case: exactly 2 bounces (upper limit of acceptable banking).

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — TATA CONSULTANCY SERVICES LTD
======================================================================
Employee Name    : Vikas Patel
Designation      : Senior Engineer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹60,000.00         Provident Fund (EPF) : ₹9,000.00
House Rent Allow : ₹36,000.00         Professional Tax (PT): ₹3,000.00
Special Allowance: ₹24,000.00         Income Tax (TDS)     : ₹8,000.00
----------------------------------------------------------------------
GROSS EARNINGS   : ₹1,20,000.00
NET TAKE-HOME PAY: ₹1,00,000.00
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
KOTAK MAHINDRA BANK — STATEMENT OF ACCOUNT
Account Holder: Vikas Patel | A/C No: 123098129012 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹1,16,000.00
  - 31-May-2026 Closing Balance: ₹1,22,500.00
  - 30-Jun-2026 Closing Balance: ₹1,18,500.00
  - 31-Jul-2026 Closing Balance: ₹1,25,000.00
  - 31-Aug-2026 Closing Balance: ₹1,14,000.00
  - 30-Sep-2026 Closing Balance: ₹1,24,000.00
Recurring Monthly Salary Credits: ₹1,00,000.00 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Auto Loan EMI]: ₹8,406.00/month
  - Auto-Debit [Education Loan]: ₹6,594.00/month
Returned Debit / Mandate Dishonour Log:
  - [14-May-2026] CHQ RETURN (INWARD) — REASON: INSUFFICIENT FUNDS (CHQ-104928)
  - [08-Jun-2026] ECS MANDATE RETURN — REASON: BALANCE INSUFFICIENT (UMRN-81920)
```

**[KYC_ID] bureau_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Vikas Patel | PAN: EYKPP4771P
CIBIL Score: 750 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 21. Case `CASE-0200` (REVIEW)

- **Applicant**: Manish Mehta
- **Requested Loan**: ₹825,000 over 36 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-LIM-001, POL-RATE-001`
- **Notes / Rationale**: Requested amount exceeds 10x net monthly income.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — TATA CONSULTANCY SERVICES LTD
======================================================================
Employee Name    : Manish Mehta
Designation      : Analyst
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : INR 45,000         Provident Fund (EPF) : INR 6,750
House Rent Allow : INR 27,000         Professional Tax (PT): INR 2,250
Special Allowance: INR 18,000         Income Tax (TDS)     : INR 6,000
----------------------------------------------------------------------
GROSS EARNINGS   : INR 90,000
NET TAKE-HOME PAY: INR 75,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] statement.pdf**
```text
HDFC BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Manish Mehta | A/C No: 981290312019 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): INR 33,768
Recurring Monthly Salary Credits: INR 75,000 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Two-Wheeler Loan]: INR 4,874/month
  - Auto-Debit [Education Loan]: INR 5,126/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Manish Mehta | PAN: LDQPM6648R
CIBIL Score: 720 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 22. Case `CASE-0015` (REVIEW)

- **Applicant**: Aarav Deshmukh
- **Requested Loan**: ₹400,000 over 36 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Average bank balance below proposed monthly EMI.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — INFOSYS LIMITED
======================================================================
Employee Name    : Aarav Deshmukh
Designation      : Analyst
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹45000             Provident Fund (EPF) : ₹6750
House Rent Allow : ₹27000             Professional Tax (PT): ₹2250
Special Allowance: ₹18000             Income Tax (TDS)     : ₹6000
----------------------------------------------------------------------
GROSS EARNINGS   : ₹90000
NET TAKE-HOME PAY: ₹75000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] statement.pdf**
```text
KOTAK MAHINDRA BANK — STATEMENT OF ACCOUNT
Account Holder: Aarav Deshmukh | A/C No: 981290312019 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹9638
Recurring Monthly Salary Credits: ₹75000 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Consumer Durable EMI]: ₹5075/month
  - Auto-Debit [Personal Loan EMI]: ₹4925/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Aarav Deshmukh | PAN: SQUPD1155D
CIBIL Score: 720 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 23. Case `CASE-0173` (REVIEW)

- **Applicant**: Riya Chatterjee
- **Requested Loan**: ₹400,000 over 36 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Moderate banking conduct concern: 3 bounces in 6m.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — TATA CONSULTANCY SERVICES LTD
======================================================================
Employee Name    : Riya Chatterjee
Designation      : Analyst
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹45,000.00         Provident Fund (EPF) : ₹6,750.00
House Rent Allow : ₹27,000.00         Professional Tax (PT): ₹2,250.00
Special Allowance: ₹18,000.00         Income Tax (TDS)     : ₹6,000.00
----------------------------------------------------------------------
GROSS EARNINGS   : ₹90,000.00
NET TAKE-HOME PAY: ₹75,000.00
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] statement.pdf**
```text
KOTAK MAHINDRA BANK — STATEMENT OF ACCOUNT
Account Holder: Riya Chatterjee | A/C No: 981290312019 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹29,768.00
  - 31-May-2026 Closing Balance: ₹36,268.00
  - 30-Jun-2026 Closing Balance: ₹32,268.00
  - 31-Jul-2026 Closing Balance: ₹38,768.00
  - 31-Aug-2026 Closing Balance: ₹27,768.00
  - 30-Sep-2026 Closing Balance: ₹37,768.00
Recurring Monthly Salary Credits: ₹75,000.00 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Two-Wheeler Loan]: ₹5,713.00/month
  - Auto-Debit [Gold Loan EMI]: ₹4,287.00/month
Returned Debit / Mandate Dishonour Log:
  - [14-May-2026] CHQ RETURN (INWARD) — REASON: INSUFFICIENT FUNDS (CHQ-104928)
  - [08-Jun-2026] ECS MANDATE RETURN — REASON: BALANCE INSUFFICIENT (UMRN-81920)
  - [19-Jul-2026] NACH DEBIT BOUNCE — REASON: DRAWEE BALANCE EXHAUSTED (ACH-40192)
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Riya Chatterjee | PAN: NZSPC9522N
CIBIL Score: 720 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 24. Case `CASE-0072` (REVIEW)

- **Applicant**: Amit Rao
- **Requested Loan**: ₹825,000 over 36 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-LIM-001, POL-RATE-001`
- **Notes / Rationale**: Requested amount exceeds 10x net monthly income.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — LARSEN & TOUBRO INFOTECH
======================================================================
Employee Name    : Amit Rao
Designation      : Analyst
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : Rs. 45,000         Provident Fund (EPF) : Rs. 6,750
House Rent Allow : Rs. 27,000         Professional Tax (PT): Rs. 2,250
Special Allowance: Rs. 18,000         Income Tax (TDS)     : Rs. 6,000
----------------------------------------------------------------------
GROSS EARNINGS   : Rs. 90,000
NET TAKE-HOME PAY: Rs. 75,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] statement.pdf**
```text
STATE BANK OF INDIA — STATEMENT OF ACCOUNT
Account Holder: Amit Rao | A/C No: 981290312019 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): Rs. 33,768
Recurring Monthly Salary Credits: Rs. 75,000 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Consumer Durable EMI]: Rs. 4,850/month
  - Auto-Debit [Personal Loan EMI]: Rs. 5,150/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Amit Rao | PAN: CDVPR0549H
CIBIL Score: 720 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 25. Case `CASE-0232` (REVIEW)

- **Applicant**: Sneha Rao
- **Requested Loan**: ₹825,000 over 36 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-LIM-001, POL-RATE-001`
- **Notes / Rationale**: Requested amount exceeds 10x net monthly income.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — HCL TECHNOLOGIES
======================================================================
Employee Name    : Sneha Rao
Designation      : Analyst
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : Rs. 45,000         Provident Fund (EPF) : Rs. 6,750
House Rent Allow : Rs. 27,000         Professional Tax (PT): Rs. 2,250
Special Allowance: Rs. 18,000         Income Tax (TDS)     : Rs. 6,000
----------------------------------------------------------------------
GROSS EARNINGS   : Rs. 90,000
NET TAKE-HOME PAY: Rs. 75,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] statement.pdf**
```text
HDFC BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Sneha Rao | A/C No: 981290312019 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): Rs. 33,768
Recurring Monthly Salary Credits: Rs. 75,000 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Auto Loan EMI]: Rs. 5,726/month
  - Auto-Debit [Personal Loan EMI]: Rs. 4,274/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Sneha Rao | PAN: QAGPR1660L
CIBIL Score: 720 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 26. Case `CASE-0216` (CONFLICTING_DOCUMENTS)

- **Applicant**: Rahul Nair
- **Requested Loan**: ₹400,000 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Discrepancy between declared payslip and bank credit.

#### Attached Synthetic Documents
**[PAYSLIP] payslip_declared.pdf**
```text
======================================================================
                    SALARY SLIP — INFOSYS LIMITED
======================================================================
Employee Name    : Rahul Nair
Designation      : Lead
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹64486             Provident Fund (EPF) : ₹11607
House Rent Allow : ₹38692             Professional Tax (PT): ₹3869
Special Allowance: ₹25794             Income Tax (TDS)     : ₹10318
----------------------------------------------------------------------
GROSS EARNINGS   : ₹128972
NET TAKE-HOME PAY: ₹103178
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement_actual.pdf**
```text
STATE BANK OF INDIA — STATEMENT OF ACCOUNT
Account Holder: Rahul Nair | A/C No: 901290312019 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹101312
  - 31-May-2026 Closing Balance: ₹107812
  - 30-Jun-2026 Closing Balance: ₹103812
  - 31-Jul-2026 Closing Balance: ₹110312
  - 31-Aug-2026 Closing Balance: ₹99312
  - 30-Sep-2026 Closing Balance: ₹109312
Recurring Monthly Salary Credits: ₹69149 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Auto Loan EMI]: ₹6140/month
  - Auto-Debit [Two-Wheeler Loan]: ₹5451/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Rahul Nair | PAN: TXVPN7065Z
CIBIL Score: 732 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 27. Case `CASE-0189` (CONFLICTING_DOCUMENTS)

- **Applicant**: Vikas Chatterjee
- **Requested Loan**: ₹400,000 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Discrepancy between declared payslip and bank credit.

#### Attached Synthetic Documents
**[PAYSLIP] payslip_declared.pdf**
```text
======================================================================
                    SALARY SLIP — MAHINDRA & MAHINDRA LTD
======================================================================
Employee Name    : Vikas Chatterjee
Designation      : Lead
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : INR 62,730         Provident Fund (EPF) : INR 11,291
House Rent Allow : INR 37,638         Professional Tax (PT): INR 3,764
Special Allowance: INR 25,092         Income Tax (TDS)     : INR 10,037
----------------------------------------------------------------------
GROSS EARNINGS   : INR 1,25,459
NET TAKE-HOME PAY: INR 1,00,367
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement_actual.pdf**
```text
KOTAK MAHINDRA BANK — STATEMENT OF ACCOUNT
Account Holder: Vikas Chatterjee | A/C No: 901290312019 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: INR 80,099
  - 31-May-2026 Closing Balance: INR 86,599
  - 30-Jun-2026 Closing Balance: INR 82,599
  - 31-Jul-2026 Closing Balance: INR 89,099
  - 31-Aug-2026 Closing Balance: INR 78,099
  - 30-Sep-2026 Closing Balance: INR 88,099
Recurring Monthly Salary Credits: INR 73,555 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Auto Loan EMI]: INR 5,413/month
  - Auto-Debit [Education Loan]: INR 5,252/month
  - Auto-Debit [Gold Loan EMI]: INR 4,611/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Vikas Chatterjee | PAN: JQHPC0981X
CIBIL Score: 731 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 3 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 28. Case `CASE-0125` (CONFLICTING_DOCUMENTS)

- **Applicant**: Varun Iyer
- **Requested Loan**: ₹400,000 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Discrepancy between declared payslip and bank credit.

#### Attached Synthetic Documents
**[PAYSLIP] payslip_declared.pdf**
```text
======================================================================
                    SALARY SLIP — BHARTI AIRTEL LIMITED
======================================================================
Employee Name    : Varun Iyer
Designation      : Lead
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : Rs. 58,887         Provident Fund (EPF) : Rs. 10,600
House Rent Allow : Rs. 35,332         Professional Tax (PT): Rs. 3,533
Special Allowance: Rs. 23,555         Income Tax (TDS)     : Rs. 9,422
----------------------------------------------------------------------
GROSS EARNINGS   : Rs. 1,17,774
NET TAKE-HOME PAY: Rs. 94,219
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement_actual.pdf**
```text
HDFC BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Varun Iyer | A/C No: 901290312019 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): Rs. 1,38,066
Recurring Monthly Salary Credits: Rs. 66,822 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Gold Loan EMI]: Rs. 9,684/month
  - Auto-Debit [Two-Wheeler Loan]: Rs. 8,584/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Varun Iyer | PAN: YPPPI7756Y
CIBIL Score: 758 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 29. Case `CASE-0196` (CONFLICTING_DOCUMENTS)

- **Applicant**: Manish Gupta
- **Requested Loan**: ₹400,000 over 36 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `REVIEW, DECLINE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-DISC-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Discrepancy between declared payslip and bank credit.

#### Attached Synthetic Documents
**[PAYSLIP] payslip_declared.pdf**
```text
======================================================================
                    SALARY SLIP — LARSEN & TOUBRO INFOTECH
======================================================================
Employee Name    : Manish Gupta
Designation      : Lead
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹47,760            Provident Fund (EPF) : ₹8,597
House Rent Allow : ₹28,656            Professional Tax (PT): ₹2,865
Special Allowance: ₹19,104            Income Tax (TDS)     : ₹7,642
----------------------------------------------------------------------
GROSS EARNINGS   : ₹95,520
NET TAKE-HOME PAY: ₹76,416
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement_actual.pdf**
```text
STATE BANK OF INDIA — STATEMENT OF ACCOUNT
Account Holder: Manish Gupta | A/C No: 901290312019 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹1,45,672
  - 31-May-2026 Closing Balance: ₹1,52,172
  - 30-Jun-2026 Closing Balance: ₹1,48,172
  - 31-Jul-2026 Closing Balance: ₹1,54,672
  - 31-Aug-2026 Closing Balance: ₹1,43,672
  - 30-Sep-2026 Closing Balance: ₹1,53,672
Recurring Monthly Salary Credits: ₹56,250 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Consumer Durable EMI]: ₹7,192/month
  - Auto-Debit [Education Loan]: ₹4,875/month
  - Auto-Debit [Auto Loan EMI]: ₹4,265/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Manish Gupta | PAN: BESPG2490X
CIBIL Score: 758 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 3 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 30. Case `CASE-0129` (CONFLICTING_DOCUMENTS)

- **Applicant**: Ishaan Rao
- **Requested Loan**: ₹400,000 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Discrepancy between declared payslip and bank credit.

#### Attached Synthetic Documents
**[PAYSLIP] payslip_declared.pdf**
```text
======================================================================
                    SALARY SLIP — APOLLO HOSPITALS ENTERPRISE
======================================================================
Employee Name    : Ishaan Rao
Designation      : Lead
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : INR 68,050         Provident Fund (EPF) : INR 12,249
House Rent Allow : INR 40,830         Professional Tax (PT): INR 4,083
Special Allowance: INR 27,220         Income Tax (TDS)     : INR 10,888
----------------------------------------------------------------------
GROSS EARNINGS   : INR 1,36,099
NET TAKE-HOME PAY: INR 1,08,879
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement_actual.pdf**
```text
ICICI BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Ishaan Rao | A/C No: 901290312019 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: INR 1,25,681
  - 31-May-2026 Closing Balance: INR 1,32,181
  - 30-Jun-2026 Closing Balance: INR 1,28,181
  - 31-Jul-2026 Closing Balance: INR 1,34,681
  - 31-Aug-2026 Closing Balance: INR 1,23,681
  - 30-Sep-2026 Closing Balance: INR 1,33,681
Recurring Monthly Salary Credits: INR 74,377 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Consumer Durable EMI]: INR 10,689/month
  - Auto-Debit [Auto Loan EMI]: INR 8,184/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Ishaan Rao | PAN: EJTPR2895C
CIBIL Score: 752 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

