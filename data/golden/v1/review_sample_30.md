# CreditBench Golden Dataset — Human Review Sheet (30-Case Sample)

Please review each case below to verify that the generated document figures, oracle labels, and applicable policy clauses are accurate.

| Case ID | Category | Applicant | Income | Oblig. | Score | Bounces | EMI | FOIR | Decision | Decisive Clauses | Reason |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **CASE-0152** | clear_approve | Deepak Deshmukh | ₹123,311 | ₹12,485 | 831 | 0 | ₹14,341 | 21.8% | `APPROVE` | POL-BUR-001, POL-FOIR-001 | Prime salaried profile, FOIR < 40%, clean banking. |
| **CASE-0025** | clear_approve | Varun Nair | ₹125,515 | ₹5,324 | 772 | 0 | ₹25,816 | 24.8% | `APPROVE` | POL-BUR-001, POL-FOIR-002 | Prime self-employed applicant with verified ITR-V, FOIR <= 40%, clean banking. |
| **CASE-0002** | clear_approve | Neha Rao | ₹172,439 | ₹17,167 | 770 | 0 | ₹20,653 | 21.9% | `APPROVE` | POL-BUR-001, POL-FOIR-002 | Prime self-employed applicant with verified ITR-V, FOIR <= 40%, clean banking. |
| **CASE-0189** | clear_approve | Aditi Mehta | ₹96,567 | ₹15,789 | 787 | 0 | ₹20,132 | 37.2% | `APPROVE` | POL-BUR-001, POL-FOIR-001 | Prime salaried profile, FOIR < 40%, clean banking. |
| **CASE-0063** | clear_approve | Rohan Rao | ₹161,939 | ₹29,735 | 750 | 0 | ₹7,058 | 22.7% | `APPROVE` | POL-BUR-001, POL-FOIR-002 | Prime self-employed applicant with verified ITR-V, FOIR <= 40%, clean banking. |
| **CASE-0077** | review | Varun Sharma | ₹68,681 | ₹3,584 | 697 | 0 | ₹10,755 | 20.9% | `REVIEW` | POL-BUR-001 | Review: CIBIL score in 680-699 review band (POL-BUR-001). |
| **CASE-0074** | review | Pooja Banerjee | ₹89,483 | ₹1,655 | 690 | 0 | ₹13,789 | 17.3% | `REVIEW` | POL-BUR-001 | Review: CIBIL score in 680-699 review band (POL-BUR-001). |
| **CASE-0051** | review | Rahul Reddy | ₹111,975 | ₹6,790 | 722 | 3 | ₹22,195 | 25.9% | `REVIEW` | POL-BANK-001 | Review: moderate banking conduct concern (3 bounces in 6m per POL-BANK-001). |
| **CASE-0246** | review | Vikas Patel | ₹72,237 | ₹0 | 697 | 0 | ₹27,020 | 37.4% | `REVIEW` | POL-BUR-001 | Review: CIBIL score in 680-699 review band (POL-BUR-001). |
| **CASE-0038** | review | Ananya Mehta | ₹95,478 | ₹1,619 | 742 | 0 | ₹24,181 | 27.0% | `REVIEW` | POL-LIM-001 | Review: requested loan exceeds 10x monthly income per POL-LIM-001; FOIR remains within acceptable ceiling. |
| **CASE-0172** | clear_decline | Ananya Banerjee | ₹46,026 | ₹5,000 | 758 | 0 | ₹32,327 | 81.1% | `DECLINE` | POL-FOIR-003, POL-LIM-001 | Declined due to FOIR exceeding 65% hard ceiling. |
| **CASE-0190** | clear_decline | Varun Iyer | ₹92,902 | ₹17,511 | 630 | 0 | ₹25,090 | 45.9% | `DECLINE` | POL-BUR-002 | Declined due to CIBIL score below 650 hard floor. |
| **CASE-0239** | clear_decline | Divya Chatterjee | ₹59,099 | ₹19,557 | 713 | 7 | ₹25,090 | 75.5% | `DECLINE` | POL-BANK-001, POL-FOIR-003 | Declined due to excessive mandate bounces (>4). |
| **CASE-0143** | clear_decline | Vikas Kumar | ₹60,635 | ₹15,003 | 598 | 0 | ₹17,852 | 54.2% | `DECLINE` | POL-BUR-002, POL-FOIR-001 | Declined due to CIBIL score below 650 hard floor. |
| **CASE-0019** | clear_decline | Rahul Nair | ₹90,968 | ₹12,174 | 755 | 7 | ₹21,712 | 37.2% | `DECLINE` | POL-BANK-001 | Declined due to excessive mandate bounces (>4). |
| **CASE-0243** | boundary | Aarav Kumar | ₹106,000 | ₹9,937 | 768 | 0 | ₹15,168 | 23.7% | `REVIEW` | POL-BANK-002 | Boundary case: average bank balance just below proposed monthly EMI (POL-BANK-002). |
| **CASE-0221** | boundary | Rohan Iyer | ₹98,000 | ₹3,178 | 782 | 5 | ₹20,308 | 24.0% | `DECLINE` | POL-BANK-001 | Boundary case: exactly 5 bounces (just over >4 limit, triggering decline). |
| **CASE-0035** | boundary | Vikas Reddy | ₹100,000 | ₹2,207 | 750 | 5 | ₹14,957 | 17.2% | `DECLINE` | POL-BANK-001 | Boundary case: exactly 5 bounces (just over >4 limit, triggering decline). |
| **CASE-0007** | boundary | Aditi Sharma | ₹94,000 | ₹4,819 | 699 | 0 | ₹14,892 | 21.0% | `REVIEW` | POL-BUR-001 | Boundary case: CIBIL score is 699 (upper edge of 680-699 review band). |
| **CASE-0042** | boundary | Sneha Joshi | ₹78,000 | ₹0 | 699 | 0 | ₹25,572 | 32.8% | `REVIEW` | POL-BUR-001 | Boundary case: CIBIL score is 699 (upper edge of 680-699 review band). |
| **CASE-0075** | conflicting_documents | Pooja Joshi | ₹73,780 | ₹15,995 | 785 | 0 | ₹12,047 | 38.0% | `REVIEW` | POL-DOC-002 | Discrepancy between declared payslip and bank credit. |
| **CASE-0085** | conflicting_documents | Kavita Reddy | ₹83,020 | ₹17,047 | 788 | 0 | ₹7,170 | 29.2% | `REVIEW` | POL-DOC-002 | Discrepancy between declared payslip and bank credit. |
| **CASE-0174** | conflicting_documents | Aarav Mehta | ₹68,033 | ₹5,352 | 759 | 0 | ₹10,755 | 23.7% | `REVIEW` | POL-DOC-002 | Discrepancy between declared payslip and bank credit. |
| **CASE-0009** | conflicting_documents | Suresh Reddy | ₹68,587 | ₹5,745 | 747 | 0 | ₹13,080 | 27.4% | `REVIEW` | POL-DOC-002 | Discrepancy between declared payslip and bank credit. |
| **CASE-0217** | conflicting_documents | Divya Reddy | ₹91,067 | ₹19,946 | 738 | 0 | ₹23,642 | 47.9% | `REVIEW` | POL-DOC-002 | Discrepancy between declared payslip and bank credit. |
| **CASE-0220** | missing_data | Riya Nair | Missing | ₹12,046 | 740 | 0 | ₹13,027 | N/A | `REVIEW` | POL-DOC-001 | Income documentation missing / unverifiable. |
| **CASE-0149** | missing_data | Kavita Kumar | ₹65,394 | Missing | 767 | Missing | ₹9,982 | 15.3% | `REVIEW` | POL-BANK-001, POL-DOC-001 | Bank statement missing / unverified. |
| **CASE-0099** | missing_data | Rahul Patel | ₹68,086 | Missing | 729 | Missing | ₹10,132 | 14.9% | `REVIEW` | POL-BANK-001, POL-DOC-001 | Bank statement missing / unverified. |
| **CASE-0156** | missing_data | Suresh Reddy | ₹77,031 | ₹6,352 | Missing | 0 | ₹11,580 | 23.3% | `REVIEW` | POL-BUR-001 | Bureau report missing / ungenerated. |
| **CASE-0119** | missing_data | Manish Joshi | ₹80,939 | ₹8,982 | Missing | 0 | ₹18,335 | 33.8% | `REVIEW` | POL-BUR-001 | Bureau report missing / ungenerated. |

---

## Detailed Case Breakdown

### 1. Case `CASE-0152` (CLEAR_APPROVE)

- **Applicant**: Deepak Deshmukh
- **Requested Loan**: ₹520,000 over 48 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Prime salaried profile, FOIR < 40%, clean banking.

#### Attached Synthetic Documents
**[PAYSLIP] salary_slip_latest.pdf**
```text
======================================================================
                    SALARY SLIP — TATA CONSULTANCY SERVICES LTD
======================================================================
Employee Name    : Deepak Deshmukh
Designation      : Manager
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹77,070            Provident Fund (EPF) : ₹13,873
House Rent Allow : ₹46,242            Professional Tax (PT): ₹4,624
Special Allowance: ₹30,828            Income Tax (TDS)     : ₹12,331
----------------------------------------------------------------------
GROSS EARNINGS   : ₹1,54,139
NET TAKE-HOME PAY: ₹1,23,311
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] salary_account_statement.pdf**
```text
STATE BANK OF INDIA — STATEMENT OF ACCOUNT
Account Holder: Deepak Deshmukh | A/C No: 918239019283 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹53,026
Recurring Monthly Salary Credits: ₹1,23,311 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Auto Loan EMI]: ₹6,501/month
  - Auto-Debit [Two-Wheeler Loan]: ₹5,984/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil_credit_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Deepak Deshmukh | PAN: ZWTPD9983N
CIBIL Score: 831 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 2. Case `CASE-0025` (CLEAR_APPROVE)

- **Applicant**: Varun Nair
- **Requested Loan**: ₹750,000 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-002, POL-RATE-001`
- **Notes / Rationale**: Prime self-employed applicant with verified ITR-V, FOIR <= 40%, clean banking.

#### Attached Synthetic Documents
**[ITR] itr_v_acknowledgement.pdf**
```text
INDIAN INCOME TAX RETURN VERIFICATION FORM (ITR-V)
Assessment Year: 2026-27 | e-Filing Acknowledgement: 981240182910
Name of Assessee: Varun Nair | PAN: DDHPN8788G
Filing Status: Verified electronically | Form: ITR-4 (Presumptive / Business)
Gross Total Income           : ₹1888325
Total Deductions (Chapter VI): ₹382145
Net Taxable Income           : ₹1506180
Total Tax and Cess Paid      : ₹323796
```

**[BANK_STATEMENT] current_account_statement.pdf**
```text
HDFC BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Varun Nair | A/C No: 409182390192 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹105672
Business Receipts & Customer Credits (Trailing 6 Months):
  - CR: ₹52716 (Client Settlement / Enterprise IT Corp)
  - CR: ₹43930 (Customer Invoice Payment / Apex Logistics)
  - CR: ₹60247 (Consulting Fee / Zenith Global)
  - CR: ₹35144 (Vendor Remittance / Skyline Traders)
  - CR: ₹47696 (Commercial Contract / Alpha Retailers)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Personal Loan EMI]: ₹3036/month
  - Auto-Debit [Consumer Durable EMI]: ₹2288/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Varun Nair | PAN: DDHPN8788G
CIBIL Score: 772 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 3. Case `CASE-0002` (CLEAR_APPROVE)

- **Applicant**: Neha Rao
- **Requested Loan**: ₹600,000 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-002, POL-RATE-001`
- **Notes / Rationale**: Prime self-employed applicant with verified ITR-V, FOIR <= 40%, clean banking.

#### Attached Synthetic Documents
**[ITR] itr_v_acknowledgement.pdf**
```text
INDIAN INCOME TAX RETURN VERIFICATION FORM (ITR-V)
Assessment Year: 2026-27 | e-Filing Acknowledgement: 981240182910
Name of Assessee: Neha Rao | PAN: FJSPR8529B
Filing Status: Verified electronically | Form: ITR-4 (Presumptive / Business)
Gross Total Income           : ₹27,23,726
Total Deductions (Chapter VI): ₹6,54,458
Net Taxable Income           : ₹20,69,268
Total Tax and Cess Paid      : ₹5,50,487
```

**[BANK_STATEMENT] current_account_statement.pdf**
```text
AXIS BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Neha Rao | A/C No: 409182390192 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹94,377
  - 31-May-2026 Closing Balance: ₹86,288
  - 30-Jun-2026 Closing Balance: ₹92,579
  - 31-Jul-2026 Closing Balance: ₹84,490
  - 31-Aug-2026 Closing Balance: ₹91,681
  - 30-Sep-2026 Closing Balance: ₹89,883
Business Receipts & Customer Credits (Trailing 6 Months):
  - CR: ₹72,424 (Client Settlement / Enterprise IT Corp)
  - CR: ₹60,354 (Customer Invoice Payment / Apex Logistics)
  - CR: ₹82,771 (Consulting Fee / Zenith Global)
  - CR: ₹48,283 (Vendor Remittance / Skyline Traders)
  - CR: ₹65,527 (Commercial Contract / Alpha Retailers)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Auto Loan EMI]: ₹6,945/month
  - Auto-Debit [Gold Loan EMI]: ₹5,724/month
  - Auto-Debit [Two-Wheeler Loan]: ₹4,498/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Neha Rao | PAN: FJSPR8529B
CIBIL Score: 770 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 3 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 4. Case `CASE-0189` (CLEAR_APPROVE)

- **Applicant**: Aditi Mehta
- **Requested Loan**: ₹730,000 over 48 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Prime salaried profile, FOIR < 40%, clean banking.

#### Attached Synthetic Documents
**[PAYSLIP] salary_slip_latest.pdf**
```text
======================================================================
                    SALARY SLIP — WIPRO TECHNOLOGIES
======================================================================
Employee Name    : Aditi Mehta
Designation      : Manager
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹60354             Provident Fund (EPF) : ₹10864
House Rent Allow : ₹36213             Professional Tax (PT): ₹3621
Special Allowance: ₹24142             Income Tax (TDS)     : ₹9657
----------------------------------------------------------------------
GROSS EARNINGS   : ₹120709
NET TAKE-HOME PAY: ₹96567
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] salary_account_statement.pdf**
```text
KOTAK MAHINDRA BANK — STATEMENT OF ACCOUNT
Account Holder: Aditi Mehta | A/C No: 918239019283 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹89190
Recurring Monthly Salary Credits: ₹96567 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Auto Loan EMI]: ₹9386/month
  - Auto-Debit [Consumer Durable EMI]: ₹6403/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil_credit_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Aditi Mehta | PAN: UAJPM1934G
CIBIL Score: 787 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 5. Case `CASE-0063` (CLEAR_APPROVE)

- **Applicant**: Rohan Rao
- **Requested Loan**: ₹300,000 over 60 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-002, POL-RATE-001`
- **Notes / Rationale**: Prime self-employed applicant with verified ITR-V, FOIR <= 40%, clean banking.

#### Attached Synthetic Documents
**[ITR] itr_v_acknowledgement.pdf**
```text
INDIAN INCOME TAX RETURN VERIFICATION FORM (ITR-V)
Assessment Year: 2026-27 | e-Filing Acknowledgement: 981240182910
Name of Assessee: Rohan Rao | PAN: BKZPR5980Z
Filing Status: Verified electronically | Form: ITR-4 (Presumptive / Business)
Gross Total Income           : Rs. 27,12,381
Total Deductions (Chapter VI): Rs. 7,69,113
Net Taxable Income           : Rs. 19,43,268
Total Tax and Cess Paid      : Rs. 6,55,586
```

**[BANK_STATEMENT] current_account_statement.pdf**
```text
KOTAK MAHINDRA BANK — STATEMENT OF ACCOUNT
Account Holder: Rohan Rao | A/C No: 409182390192 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: Rs. 23,883
  - 31-May-2026 Closing Balance: Rs. 21,836
  - 30-Jun-2026 Closing Balance: Rs. 23,428
  - 31-Jul-2026 Closing Balance: Rs. 21,381
  - 31-Aug-2026 Closing Balance: Rs. 23,201
  - 30-Sep-2026 Closing Balance: Rs. 22,747
Business Receipts & Customer Credits (Trailing 6 Months):
  - CR: Rs. 68,014 (Client Settlement / Enterprise IT Corp)
  - CR: Rs. 56,679 (Customer Invoice Payment / Apex Logistics)
  - CR: Rs. 77,731 (Consulting Fee / Zenith Global)
  - CR: Rs. 45,343 (Vendor Remittance / Skyline Traders)
  - CR: Rs. 61,537 (Commercial Contract / Alpha Retailers)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Gold Loan EMI]: Rs. 10,862/month
  - Auto-Debit [Personal Loan EMI]: Rs. 9,701/month
  - Auto-Debit [Two-Wheeler Loan]: Rs. 9,172/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Rohan Rao | PAN: BKZPR5980Z
CIBIL Score: 750 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 3 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 6. Case `CASE-0077` (REVIEW)

- **Applicant**: Varun Sharma
- **Requested Loan**: ₹390,000 over 48 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Review: CIBIL score in 680-699 review band (POL-BUR-001).

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — APOLLO HOSPITALS ENTERPRISE
======================================================================
Employee Name    : Varun Sharma
Designation      : Analyst
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹41,208.00         Provident Fund (EPF) : ₹6,181.00
House Rent Allow : ₹24,725.00         Professional Tax (PT): ₹2,061.00
Special Allowance: ₹16,483.00         Income Tax (TDS)     : ₹5,494.00
----------------------------------------------------------------------
GROSS EARNINGS   : ₹82,417.00
NET TAKE-HOME PAY: ₹68,681.00
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] statement.pdf**
```text
STATE BANK OF INDIA — STATEMENT OF ACCOUNT
Account Holder: Varun Sharma | A/C No: 981290312019 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹22,586.00
  - 31-May-2026 Closing Balance: ₹20,650.00
  - 30-Jun-2026 Closing Balance: ₹22,155.00
  - 31-Jul-2026 Closing Balance: ₹20,219.00
  - 31-Aug-2026 Closing Balance: ₹21,940.00
  - 30-Sep-2026 Closing Balance: ₹21,510.00
Recurring Monthly Salary Credits: ₹68,681.00 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Consumer Durable EMI]: ₹1,792.00/month
  - Auto-Debit [Auto Loan EMI]: ₹1,792.00/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Varun Sharma | PAN: SJPPS1988R
CIBIL Score: 697 (Rating: Fair)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 7. Case `CASE-0074` (REVIEW)

- **Applicant**: Pooja Banerjee
- **Requested Loan**: ₹500,000 over 48 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Review: CIBIL score in 680-699 review band (POL-BUR-001).

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — FLIPKART INTERNET PVT LTD
======================================================================
Employee Name    : Pooja Banerjee
Designation      : Analyst
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹53690             Provident Fund (EPF) : ₹8054
House Rent Allow : ₹32214             Professional Tax (PT): ₹2684
Special Allowance: ₹21476             Income Tax (TDS)     : ₹7159
----------------------------------------------------------------------
GROSS EARNINGS   : ₹107380
NET TAKE-HOME PAY: ₹89483
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] statement.pdf**
```text
ICICI BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Pooja Banerjee | A/C No: 981290312019 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹27578
Recurring Monthly Salary Credits: ₹89483 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Personal Loan EMI]: ₹827/month
  - Auto-Debit [Two-Wheeler Loan]: ₹828/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Pooja Banerjee | PAN: QVJPB1880E
CIBIL Score: 690 (Rating: Fair)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 8. Case `CASE-0051` (REVIEW)

- **Applicant**: Rahul Reddy
- **Requested Loan**: ₹460,000 over 24 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Review: moderate banking conduct concern (3 bounces in 6m per POL-BANK-001).

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — HCL TECHNOLOGIES
======================================================================
Employee Name    : Rahul Reddy
Designation      : Analyst
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : INR 67,185         Provident Fund (EPF) : INR 10,078
House Rent Allow : INR 40,311         Professional Tax (PT): INR 3,359
Special Allowance: INR 26,874         Income Tax (TDS)     : INR 8,958
----------------------------------------------------------------------
GROSS EARNINGS   : INR 1,34,370
NET TAKE-HOME PAY: INR 1,11,975
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] statement.pdf**
```text
HDFC BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Rahul Reddy | A/C No: 981290312019 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): INR 44,390
Recurring Monthly Salary Credits: INR 1,11,975 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Consumer Durable EMI]: INR 3,726/month
  - Auto-Debit [Gold Loan EMI]: INR 3,064/month
Returned Debit / Mandate Dishonour Log:
  - [14-May-2026] CHQ RETURN (INWARD) — REASON: INSUFFICIENT FUNDS (CHQ-104928)
  - [08-Jun-2026] ECS MANDATE RETURN — REASON: BALANCE INSUFFICIENT (UMRN-81920)
  - [19-Jul-2026] NACH DEBIT BOUNCE — REASON: DRAWEE BALANCE EXHAUSTED (ACH-40192)
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Rahul Reddy | PAN: CXMPR8742G
CIBIL Score: 722 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 9. Case `CASE-0246` (REVIEW)

- **Applicant**: Vikas Patel
- **Requested Loan**: ₹560,000 over 24 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Review: CIBIL score in 680-699 review band (POL-BUR-001).

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — MAHINDRA & MAHINDRA LTD
======================================================================
Employee Name    : Vikas Patel
Designation      : Analyst
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹43,342            Provident Fund (EPF) : ₹6,501
House Rent Allow : ₹26,005            Professional Tax (PT): ₹2,167
Special Allowance: ₹17,337            Income Tax (TDS)     : ₹5,779
----------------------------------------------------------------------
GROSS EARNINGS   : ₹86,684
NET TAKE-HOME PAY: ₹72,237
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] statement.pdf**
```text
STATE BANK OF INDIA — STATEMENT OF ACCOUNT
Account Holder: Vikas Patel | A/C No: 981290312019 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹56,742
  - 31-May-2026 Closing Balance: ₹51,878
  - 30-Jun-2026 Closing Balance: ₹55,661
  - 31-Jul-2026 Closing Balance: ₹50,798
  - 31-Aug-2026 Closing Balance: ₹55,121
  - 30-Sep-2026 Closing Balance: ₹54,040
Recurring Monthly Salary Credits: ₹72,237 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates: None (Zero ongoing auto-debits)
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Vikas Patel | PAN: UVZPP3415G
CIBIL Score: 697 (Rating: Fair)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 10. Case `CASE-0038` (REVIEW)

- **Applicant**: Ananya Mehta
- **Requested Loan**: ₹1,027,749 over 60 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-LIM-001, POL-RATE-001`
- **Notes / Rationale**: Review: requested loan exceeds 10x monthly income per POL-LIM-001; FOIR remains within acceptable ceiling.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — RELIANCE RETAIL LTD
======================================================================
Employee Name    : Ananya Mehta
Designation      : Analyst
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹57,287            Provident Fund (EPF) : ₹8,593
House Rent Allow : ₹34,372            Professional Tax (PT): ₹2,865
Special Allowance: ₹22,915            Income Tax (TDS)     : ₹7,638
----------------------------------------------------------------------
GROSS EARNINGS   : ₹1,14,574
NET TAKE-HOME PAY: ₹95,478
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] statement.pdf**
```text
ICICI BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Ananya Mehta | A/C No: 981290312019 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹48,362
Recurring Monthly Salary Credits: ₹95,478 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Auto Loan EMI]: ₹809/month
  - Auto-Debit [Personal Loan EMI]: ₹810/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Ananya Mehta | PAN: UMXPM2633N
CIBIL Score: 742 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 11. Case `CASE-0172` (CLEAR_DECLINE)

- **Applicant**: Ananya Banerjee
- **Requested Loan**: ₹670,000 over 24 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-FOIR-003, POL-LIM-001, POL-RATE-001`
- **Notes / Rationale**: Declined due to FOIR exceeding 65% hard ceiling.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — LARSEN & TOUBRO INFOTECH
======================================================================
Employee Name    : Ananya Banerjee
Designation      : Executive
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹27,616            Provident Fund (EPF) : ₹4,142
House Rent Allow : ₹16,569            Professional Tax (PT): ₹1,381
Special Allowance: ₹11,046            Income Tax (TDS)     : ₹3,682
----------------------------------------------------------------------
GROSS EARNINGS   : ₹55,231
NET TAKE-HOME PAY: ₹46,026
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
KOTAK MAHINDRA BANK — STATEMENT OF ACCOUNT
Account Holder: Ananya Banerjee | A/C No: 918239019283 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹52,500
  - 31-May-2026 Closing Balance: ₹48,000
  - 30-Jun-2026 Closing Balance: ₹51,500
  - 31-Jul-2026 Closing Balance: ₹47,000
  - 31-Aug-2026 Closing Balance: ₹51,000
  - 30-Sep-2026 Closing Balance: ₹50,000
Recurring Monthly Salary Credits: ₹46,026 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Consumer Durable EMI]: ₹2,474/month
  - Auto-Debit [Auto Loan EMI]: ₹2,526/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Ananya Banerjee | PAN: NBFPB8840C
CIBIL Score: 758 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 12. Case `CASE-0190` (CLEAR_DECLINE)

- **Applicant**: Varun Iyer
- **Requested Loan**: ₹520,000 over 24 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-BUR-002, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Declined due to CIBIL score below 650 hard floor.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — RELIANCE RETAIL LTD
======================================================================
Employee Name    : Varun Iyer
Designation      : Executive
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : Rs. 55,741         Provident Fund (EPF) : Rs. 8,361
House Rent Allow : Rs. 33,445         Professional Tax (PT): Rs. 2,787
Special Allowance: Rs. 22,296         Income Tax (TDS)     : Rs. 7,432
----------------------------------------------------------------------
GROSS EARNINGS   : Rs. 1,11,482
NET TAKE-HOME PAY: Rs. 92,902
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
AXIS BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Varun Iyer | A/C No: 918239019283 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: Rs. 52,500
  - 31-May-2026 Closing Balance: Rs. 48,000
  - 30-Jun-2026 Closing Balance: Rs. 51,500
  - 31-Jul-2026 Closing Balance: Rs. 47,000
  - 31-Aug-2026 Closing Balance: Rs. 51,000
  - 30-Sep-2026 Closing Balance: Rs. 50,000
Recurring Monthly Salary Credits: Rs. 92,902 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Consumer Durable EMI]: Rs. 6,599/month
  - Auto-Debit [Two-Wheeler Loan]: Rs. 5,828/month
  - Auto-Debit [Gold Loan EMI]: Rs. 5,084/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Varun Iyer | PAN: GKLPI6805J
CIBIL Score: 630 (Rating: Poor)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 3 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 13. Case `CASE-0239` (CLEAR_DECLINE)

- **Applicant**: Divya Chatterjee
- **Requested Loan**: ₹520,000 over 24 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-FOIR-003, POL-RATE-001`
- **Notes / Rationale**: Declined due to excessive mandate bounces (>4).

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — MAHINDRA & MAHINDRA LTD
======================================================================
Employee Name    : Divya Chatterjee
Designation      : Executive
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹35,460.00         Provident Fund (EPF) : ₹5,319.00
House Rent Allow : ₹21,276.00         Professional Tax (PT): ₹1,773.00
Special Allowance: ₹14,184.00         Income Tax (TDS)     : ₹4,728.00
----------------------------------------------------------------------
GROSS EARNINGS   : ₹70,919.00
NET TAKE-HOME PAY: ₹59,099.00
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
HDFC BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Divya Chatterjee | A/C No: 918239019283 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹50,000.00
Recurring Monthly Salary Credits: ₹59,099.00 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Education Loan]: ₹9,639.00/month
  - Auto-Debit [Consumer Durable EMI]: ₹9,918.00/month
Returned Debit / Mandate Dishonour Log:
  - [14-May-2026] CHQ RETURN (INWARD) — REASON: INSUFFICIENT FUNDS (CHQ-104928)
  - [08-Jun-2026] ECS MANDATE RETURN — REASON: BALANCE INSUFFICIENT (UMRN-81920)
  - [19-Jul-2026] NACH DEBIT BOUNCE — REASON: DRAWEE BALANCE EXHAUSTED (ACH-40192)
  - [02-Aug-2026] ECS RETURN — REASON: FUNDS INSUFFICIENT (UMRN-81921)
  - [15-Aug-2026] INWARD CHEQUE RETURN — REASON: REFER TO DRAWER (CHQ-104930)
  - [05-Sep-2026] NACH DEBIT BOUNCE — REASON: BALANCE INSUFFICIENT (ACH-40195)
  - [12-Sep-2026] ECS RETURN — REASON: INSUFFICIENT FUNDS (UMRN-81925)
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Divya Chatterjee | PAN: HPHPC7454K
CIBIL Score: 713 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 14. Case `CASE-0143` (CLEAR_DECLINE)

- **Applicant**: Vikas Kumar
- **Requested Loan**: ₹370,000 over 24 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-BUR-002, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Declined due to CIBIL score below 650 hard floor.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — FLIPKART INTERNET PVT LTD
======================================================================
Employee Name    : Vikas Kumar
Designation      : Executive
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : INR 36,381         Provident Fund (EPF) : INR 5,457
House Rent Allow : INR 21,829         Professional Tax (PT): INR 1,819
Special Allowance: INR 14,552         Income Tax (TDS)     : INR 4,851
----------------------------------------------------------------------
GROSS EARNINGS   : INR 72,762
NET TAKE-HOME PAY: INR 60,635
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
KOTAK MAHINDRA BANK — STATEMENT OF ACCOUNT
Account Holder: Vikas Kumar | A/C No: 918239019283 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): INR 50,000
Recurring Monthly Salary Credits: INR 60,635 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Consumer Durable EMI]: INR 7,062/month
  - Auto-Debit [Education Loan]: INR 7,941/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Vikas Kumar | PAN: QQJPK8687K
CIBIL Score: 598 (Rating: Poor)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 15. Case `CASE-0019` (CLEAR_DECLINE)

- **Applicant**: Rahul Nair
- **Requested Loan**: ₹450,000 over 24 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Declined due to excessive mandate bounces (>4).

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — INFOSYS LIMITED
======================================================================
Employee Name    : Rahul Nair
Designation      : Executive
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹54,581            Provident Fund (EPF) : ₹8,187
House Rent Allow : ₹32,749            Professional Tax (PT): ₹2,729
Special Allowance: ₹21,832            Income Tax (TDS)     : ₹7,278
----------------------------------------------------------------------
GROSS EARNINGS   : ₹1,09,162
NET TAKE-HOME PAY: ₹90,968
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
ICICI BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Rahul Nair | A/C No: 918239019283 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹50,000
Recurring Monthly Salary Credits: ₹90,968 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Two-Wheeler Loan]: ₹6,372/month
  - Auto-Debit [Consumer Durable EMI]: ₹5,802/month
Returned Debit / Mandate Dishonour Log:
  - [14-May-2026] CHQ RETURN (INWARD) — REASON: INSUFFICIENT FUNDS (CHQ-104928)
  - [08-Jun-2026] ECS MANDATE RETURN — REASON: BALANCE INSUFFICIENT (UMRN-81920)
  - [19-Jul-2026] NACH DEBIT BOUNCE — REASON: DRAWEE BALANCE EXHAUSTED (ACH-40192)
  - [02-Aug-2026] ECS RETURN — REASON: FUNDS INSUFFICIENT (UMRN-81921)
  - [15-Aug-2026] INWARD CHEQUE RETURN — REASON: REFER TO DRAWER (CHQ-104930)
  - [05-Sep-2026] NACH DEBIT BOUNCE — REASON: BALANCE INSUFFICIENT (ACH-40195)
  - [12-Sep-2026] ECS RETURN — REASON: INSUFFICIENT FUNDS (UMRN-81925)
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Rahul Nair | PAN: GNHPN7228X
CIBIL Score: 755 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 16. Case `CASE-0243` (BOUNDARY)

- **Applicant**: Aarav Kumar
- **Requested Loan**: ₹550,000 over 48 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Boundary case: average bank balance just below proposed monthly EMI (POL-BANK-002).

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — RELIANCE RETAIL LTD
======================================================================
Employee Name    : Aarav Kumar
Designation      : Senior Engineer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : Rs. 63,600         Provident Fund (EPF) : Rs. 9,540
House Rent Allow : Rs. 38,160         Professional Tax (PT): Rs. 3,180
Special Allowance: Rs. 25,440         Income Tax (TDS)     : Rs. 8,480
----------------------------------------------------------------------
GROSS EARNINGS   : Rs. 1,27,200
NET TAKE-HOME PAY: Rs. 1,06,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
KOTAK MAHINDRA BANK — STATEMENT OF ACCOUNT
Account Holder: Aarav Kumar | A/C No: 123098129012 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): Rs. 14,841
Recurring Monthly Salary Credits: Rs. 1,06,000 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Consumer Durable EMI]: Rs. 5,697/month
  - Auto-Debit [Gold Loan EMI]: Rs. 4,240/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] bureau_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Aarav Kumar | PAN: SNRPK6757C
CIBIL Score: 768 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 17. Case `CASE-0221` (BOUNDARY)

- **Applicant**: Rohan Iyer
- **Requested Loan**: ₹590,000 over 36 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Boundary case: exactly 5 bounces (just over >4 limit, triggering decline).

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — LARSEN & TOUBRO INFOTECH
======================================================================
Employee Name    : Rohan Iyer
Designation      : Senior Engineer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹58,800.00         Provident Fund (EPF) : ₹8,820.00
House Rent Allow : ₹35,280.00         Professional Tax (PT): ₹2,940.00
Special Allowance: ₹23,520.00         Income Tax (TDS)     : ₹7,840.00
----------------------------------------------------------------------
GROSS EARNINGS   : ₹1,17,600.00
NET TAKE-HOME PAY: ₹98,000.00
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
KOTAK MAHINDRA BANK — STATEMENT OF ACCOUNT
Account Holder: Rohan Iyer | A/C No: 123098129012 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹40,616.00
Recurring Monthly Salary Credits: ₹98,000.00 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Consumer Durable EMI]: ₹1,589.00/month
  - Auto-Debit [Personal Loan EMI]: ₹1,589.00/month
Returned Debit / Mandate Dishonour Log:
  - [14-May-2026] CHQ RETURN (INWARD) — REASON: INSUFFICIENT FUNDS (CHQ-104928)
  - [08-Jun-2026] ECS MANDATE RETURN — REASON: BALANCE INSUFFICIENT (UMRN-81920)
  - [19-Jul-2026] NACH DEBIT BOUNCE — REASON: DRAWEE BALANCE EXHAUSTED (ACH-40192)
  - [02-Aug-2026] ECS RETURN — REASON: FUNDS INSUFFICIENT (UMRN-81921)
  - [15-Aug-2026] INWARD CHEQUE RETURN — REASON: REFER TO DRAWER (CHQ-104930)
```

**[KYC_ID] bureau_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Rohan Iyer | PAN: VBSPI0700F
CIBIL Score: 782 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 18. Case `CASE-0035` (BOUNDARY)

- **Applicant**: Vikas Reddy
- **Requested Loan**: ₹310,000 over 24 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Boundary case: exactly 5 bounces (just over >4 limit, triggering decline).

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — WIPRO TECHNOLOGIES
======================================================================
Employee Name    : Vikas Reddy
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
AXIS BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Vikas Reddy | A/C No: 123098129012 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹31410
  - 31-May-2026 Closing Balance: ₹28717
  - 30-Jun-2026 Closing Balance: ₹30811
  - 31-Jul-2026 Closing Balance: ₹28119
  - 31-Aug-2026 Closing Balance: ₹30512
  - 30-Sep-2026 Closing Balance: ₹29915
Recurring Monthly Salary Credits: ₹100000 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Education Loan]: ₹1103/month
  - Auto-Debit [Two-Wheeler Loan]: ₹1104/month
Returned Debit / Mandate Dishonour Log:
  - [14-May-2026] CHQ RETURN (INWARD) — REASON: INSUFFICIENT FUNDS (CHQ-104928)
  - [08-Jun-2026] ECS MANDATE RETURN — REASON: BALANCE INSUFFICIENT (UMRN-81920)
  - [19-Jul-2026] NACH DEBIT BOUNCE — REASON: DRAWEE BALANCE EXHAUSTED (ACH-40192)
  - [02-Aug-2026] ECS RETURN — REASON: FUNDS INSUFFICIENT (UMRN-81921)
  - [15-Aug-2026] INWARD CHEQUE RETURN — REASON: REFER TO DRAWER (CHQ-104930)
```

**[KYC_ID] bureau_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Vikas Reddy | PAN: VRKPR3164U
CIBIL Score: 750 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 19. Case `CASE-0007` (BOUNDARY)

- **Applicant**: Aditi Sharma
- **Requested Loan**: ₹540,000 over 48 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Boundary case: CIBIL score is 699 (upper edge of 680-699 review band).

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — RELIANCE RETAIL LTD
======================================================================
Employee Name    : Aditi Sharma
Designation      : Senior Engineer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹56,400.00         Provident Fund (EPF) : ₹8,460.00
House Rent Allow : ₹33,840.00         Professional Tax (PT): ₹2,820.00
Special Allowance: ₹22,560.00         Income Tax (TDS)     : ₹7,520.00
----------------------------------------------------------------------
GROSS EARNINGS   : ₹1,12,800.00
NET TAKE-HOME PAY: ₹94,000.00
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
KOTAK MAHINDRA BANK — STATEMENT OF ACCOUNT
Account Holder: Aditi Sharma | A/C No: 123098129012 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹31,273.00
  - 31-May-2026 Closing Balance: ₹28,593.00
  - 30-Jun-2026 Closing Balance: ₹30,678.00
  - 31-Jul-2026 Closing Balance: ₹27,997.00
  - 31-Aug-2026 Closing Balance: ₹30,380.00
  - 30-Sep-2026 Closing Balance: ₹29,783.00
Recurring Monthly Salary Credits: ₹94,000.00 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Gold Loan EMI]: ₹2,409.00/month
  - Auto-Debit [Auto Loan EMI]: ₹2,410.00/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] bureau_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Aditi Sharma | PAN: TEWPS8426Y
CIBIL Score: 699 (Rating: Fair)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 20. Case `CASE-0042` (BOUNDARY)

- **Applicant**: Sneha Joshi
- **Requested Loan**: ₹530,000 over 24 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Boundary case: CIBIL score is 699 (upper edge of 680-699 review band).

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — APOLLO HOSPITALS ENTERPRISE
======================================================================
Employee Name    : Sneha Joshi
Designation      : Senior Engineer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹46800             Provident Fund (EPF) : ₹7020
House Rent Allow : ₹28080             Professional Tax (PT): ₹2340
Special Allowance: ₹18720             Income Tax (TDS)     : ₹6240
----------------------------------------------------------------------
GROSS EARNINGS   : ₹93600
NET TAKE-HOME PAY: ₹78000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
ICICI BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Sneha Joshi | A/C No: 123098129012 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹51144
Recurring Monthly Salary Credits: ₹78000 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates: None (Zero ongoing auto-debits)
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] bureau_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Sneha Joshi | PAN: LUMPJ1602E
CIBIL Score: 699 (Rating: Fair)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 21. Case `CASE-0075` (CONFLICTING_DOCUMENTS)

- **Applicant**: Pooja Joshi
- **Requested Loan**: ₹350,000 over 36 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-DOC-002, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Discrepancy between declared payslip and bank credit.

#### Attached Synthetic Documents
**[PAYSLIP] payslip_declared.pdf**
```text
======================================================================
                    SALARY SLIP — RELIANCE RETAIL LTD
======================================================================
Employee Name    : Pooja Joshi
Designation      : Lead
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹58,524            Provident Fund (EPF) : ₹10,534
House Rent Allow : ₹35,115            Professional Tax (PT): ₹3,512
Special Allowance: ₹23,410            Income Tax (TDS)     : ₹9,364
----------------------------------------------------------------------
GROSS EARNINGS   : ₹1,17,049
NET TAKE-HOME PAY: ₹93,639
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement_actual.pdf**
```text
ICICI BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Pooja Joshi | A/C No: 901290312019 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹31,624
  - 31-May-2026 Closing Balance: ₹28,913
  - 30-Jun-2026 Closing Balance: ₹31,022
  - 31-Jul-2026 Closing Balance: ₹28,311
  - 31-Aug-2026 Closing Balance: ₹30,720
  - 30-Sep-2026 Closing Balance: ₹30,118
Recurring Monthly Salary Credits: ₹73,780 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Personal Loan EMI]: ₹6,036/month
  - Auto-Debit [Two-Wheeler Loan]: ₹4,023/month
  - Auto-Debit [Education Loan]: ₹5,936/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Pooja Joshi | PAN: XCUPJ7076G
CIBIL Score: 785 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 3 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 22. Case `CASE-0085` (CONFLICTING_DOCUMENTS)

- **Applicant**: Kavita Reddy
- **Requested Loan**: ₹260,000 over 48 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-DOC-002, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Discrepancy between declared payslip and bank credit.

#### Attached Synthetic Documents
**[PAYSLIP] payslip_declared.pdf**
```text
======================================================================
                    SALARY SLIP — RELIANCE RETAIL LTD
======================================================================
Employee Name    : Kavita Reddy
Designation      : Lead
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹67517             Provident Fund (EPF) : ₹12153
House Rent Allow : ₹40510             Professional Tax (PT): ₹4051
Special Allowance: ₹27007             Income Tax (TDS)     : ₹10803
----------------------------------------------------------------------
GROSS EARNINGS   : ₹135034
NET TAKE-HOME PAY: ₹108027
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement_actual.pdf**
```text
AXIS BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Kavita Reddy | A/C No: 901290312019 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹18821
  - 31-May-2026 Closing Balance: ₹17208
  - 30-Jun-2026 Closing Balance: ₹18463
  - 31-Jul-2026 Closing Balance: ₹16849
  - 31-Aug-2026 Closing Balance: ₹18283
  - 30-Sep-2026 Closing Balance: ₹17926
Recurring Monthly Salary Credits: ₹83020 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Gold Loan EMI]: ₹8679/month
  - Auto-Debit [Personal Loan EMI]: ₹8368/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Kavita Reddy | PAN: SEEPR1946Y
CIBIL Score: 788 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 23. Case `CASE-0174` (CONFLICTING_DOCUMENTS)

- **Applicant**: Aarav Mehta
- **Requested Loan**: ₹390,000 over 48 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-DOC-002, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Discrepancy between declared payslip and bank credit.

#### Attached Synthetic Documents
**[PAYSLIP] payslip_declared.pdf**
```text
======================================================================
                    SALARY SLIP — APOLLO HOSPITALS ENTERPRISE
======================================================================
Employee Name    : Aarav Mehta
Designation      : Lead
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : Rs. 56,347         Provident Fund (EPF) : Rs. 10,143
House Rent Allow : Rs. 33,808         Professional Tax (PT): Rs. 3,380
Special Allowance: Rs. 22,539         Income Tax (TDS)     : Rs. 9,016
----------------------------------------------------------------------
GROSS EARNINGS   : Rs. 1,12,694
NET TAKE-HOME PAY: Rs. 90,155
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement_actual.pdf**
```text
HDFC BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Aarav Mehta | A/C No: 901290312019 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): Rs. 26,888
Recurring Monthly Salary Credits: Rs. 68,033 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Auto Loan EMI]: Rs. 3,149/month
  - Auto-Debit [Two-Wheeler Loan]: Rs. 2,203/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Aarav Mehta | PAN: WRFPM3903V
CIBIL Score: 759 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 24. Case `CASE-0009` (CONFLICTING_DOCUMENTS)

- **Applicant**: Suresh Reddy
- **Requested Loan**: ₹380,000 over 36 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-DOC-002, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Discrepancy between declared payslip and bank credit.

#### Attached Synthetic Documents
**[PAYSLIP] payslip_declared.pdf**
```text
======================================================================
                    SALARY SLIP — MAHINDRA & MAHINDRA LTD
======================================================================
Employee Name    : Suresh Reddy
Designation      : Lead
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹60,009            Provident Fund (EPF) : ₹10,802
House Rent Allow : ₹36,005            Professional Tax (PT): ₹3,600
Special Allowance: ₹24,004            Income Tax (TDS)     : ₹9,602
----------------------------------------------------------------------
GROSS EARNINGS   : ₹1,20,018
NET TAKE-HOME PAY: ₹96,014
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement_actual.pdf**
```text
HDFC BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Suresh Reddy | A/C No: 901290312019 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹34,335
  - 31-May-2026 Closing Balance: ₹31,392
  - 30-Jun-2026 Closing Balance: ₹33,681
  - 31-Jul-2026 Closing Balance: ₹30,738
  - 31-Aug-2026 Closing Balance: ₹33,354
  - 30-Sep-2026 Closing Balance: ₹32,700
Recurring Monthly Salary Credits: ₹68,587 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Personal Loan EMI]: ₹3,068/month
  - Auto-Debit [Gold Loan EMI]: ₹2,677/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Suresh Reddy | PAN: RMEPR6790A
CIBIL Score: 747 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 25. Case `CASE-0217` (CONFLICTING_DOCUMENTS)

- **Applicant**: Divya Reddy
- **Requested Loan**: ₹490,000 over 24 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-DOC-002, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Discrepancy between declared payslip and bank credit.

#### Attached Synthetic Documents
**[PAYSLIP] payslip_declared.pdf**
```text
======================================================================
                    SALARY SLIP — FLIPKART INTERNET PVT LTD
======================================================================
Employee Name    : Divya Reddy
Designation      : Lead
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : INR 73,716         Provident Fund (EPF) : INR 13,269
House Rent Allow : INR 44,230         Professional Tax (PT): INR 4,423
Special Allowance: INR 29,486         Income Tax (TDS)     : INR 11,794
----------------------------------------------------------------------
GROSS EARNINGS   : INR 1,47,432
NET TAKE-HOME PAY: INR 1,17,946
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement_actual.pdf**
```text
ICICI BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Divya Reddy | A/C No: 901290312019 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: INR 62,060
  - 31-May-2026 Closing Balance: INR 56,741
  - 30-Jun-2026 Closing Balance: INR 60,878
  - 31-Jul-2026 Closing Balance: INR 55,559
  - 31-Aug-2026 Closing Balance: INR 60,287
  - 30-Sep-2026 Closing Balance: INR 59,105
Recurring Monthly Salary Credits: INR 91,067 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Education Loan]: INR 9,461/month
  - Auto-Debit [Two-Wheeler Loan]: INR 10,485/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Divya Reddy | PAN: TCSPR6077S
CIBIL Score: 738 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 26. Case `CASE-0220` (MISSING_DATA)

- **Applicant**: Riya Nair
- **Requested Loan**: ₹270,000 over 24 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-DOC-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Income documentation missing / unverifiable.

#### Attached Synthetic Documents
**[BANK_STATEMENT] statement.pdf**
```text
KOTAK MAHINDRA BANK — STATEMENT OF ACCOUNT
Account Holder: Riya Nair | A/C No: 1234567890 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹27357
  - 31-May-2026 Closing Balance: ₹25012
  - 30-Jun-2026 Closing Balance: ₹26836
  - 31-Jul-2026 Closing Balance: ₹24491
  - 31-Aug-2026 Closing Balance: ₹26575
  - 30-Sep-2026 Closing Balance: ₹26053
Salary Credits: No recurring corporate salary credits observed
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Auto Loan EMI]: ₹6186/month
  - Auto-Debit [Consumer Durable EMI]: ₹5860/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Riya Nair | PAN: LSUPN4135T
CIBIL Score: 740 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 27. Case `CASE-0149` (MISSING_DATA)

- **Applicant**: Kavita Kumar
- **Requested Loan**: ₹290,000 over 36 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-DOC-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Bank statement missing / unverified.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — MAHINDRA & MAHINDRA LTD
======================================================================
Employee Name    : Kavita Kumar
Designation      : Officer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹40871             Provident Fund (EPF) : ₹7357
House Rent Allow : ₹24523             Professional Tax (PT): ₹2452
Special Allowance: ₹16348             Income Tax (TDS)     : ₹6539
----------------------------------------------------------------------
GROSS EARNINGS   : ₹81742
NET TAKE-HOME PAY: ₹65394
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Kavita Kumar | PAN: ULTPK0475G
CIBIL Score: 767 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 28. Case `CASE-0099` (MISSING_DATA)

- **Applicant**: Rahul Patel
- **Requested Loan**: ₹210,000 over 24 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-DOC-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Bank statement missing / unverified.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — FLIPKART INTERNET PVT LTD
======================================================================
Employee Name    : Rahul Patel
Designation      : Officer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹42,554            Provident Fund (EPF) : ₹7,660
House Rent Allow : ₹25,532            Professional Tax (PT): ₹2,553
Special Allowance: ₹17,022            Income Tax (TDS)     : ₹6,809
----------------------------------------------------------------------
GROSS EARNINGS   : ₹85,108
NET TAKE-HOME PAY: ₹68,086
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Rahul Patel | PAN: HQAPP3969Q
CIBIL Score: 729 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 29. Case `CASE-0156` (MISSING_DATA)

- **Applicant**: Suresh Reddy
- **Requested Loan**: ₹240,000 over 24 months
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
Employee Name    : Suresh Reddy
Designation      : Officer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹48144             Provident Fund (EPF) : ₹8666
House Rent Allow : ₹28887             Professional Tax (PT): ₹2889
Special Allowance: ₹19258             Income Tax (TDS)     : ₹7703
----------------------------------------------------------------------
GROSS EARNINGS   : ₹96289
NET TAKE-HOME PAY: ₹77031
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] statement.pdf**
```text
STATE BANK OF INDIA — STATEMENT OF ACCOUNT
Account Holder: Suresh Reddy | A/C No: 1234567890 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹24318
  - 31-May-2026 Closing Balance: ₹22234
  - 30-Jun-2026 Closing Balance: ₹23855
  - 31-Jul-2026 Closing Balance: ₹21770
  - 31-Aug-2026 Closing Balance: ₹23623
  - 30-Sep-2026 Closing Balance: ₹23160
Recurring Monthly Salary Credits: ₹77031 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Education Loan]: ₹3109/month
  - Auto-Debit [Consumer Durable EMI]: ₹3243/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] pan_card.txt**
```text
GOVERNMENT OF INDIA INCOME TAX DEPARTMENT
Permanent Account Number: FBTPR3455H
Name: Suresh Reddy
```

---

### 30. Case `CASE-0119` (MISSING_DATA)

- **Applicant**: Manish Joshi
- **Requested Loan**: ₹380,000 over 24 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Bureau report missing / ungenerated.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — TATA CONSULTANCY SERVICES LTD
======================================================================
Employee Name    : Manish Joshi
Designation      : Officer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹50,587            Provident Fund (EPF) : ₹9,106
House Rent Allow : ₹30,352            Professional Tax (PT): ₹3,035
Special Allowance: ₹20,235            Income Tax (TDS)     : ₹8,094
----------------------------------------------------------------------
GROSS EARNINGS   : ₹1,01,174
NET TAKE-HOME PAY: ₹80,939
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] statement.pdf**
```text
ICICI BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Manish Joshi | A/C No: 1234567890 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹36,670
Recurring Monthly Salary Credits: ₹80,939 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Gold Loan EMI]: ₹4,251/month
  - Auto-Debit [Education Loan]: ₹4,731/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] pan_card.txt**
```text
GOVERNMENT OF INDIA INCOME TAX DEPARTMENT
Permanent Account Number: REXPJ8216L
Name: Manish Joshi
```

---

