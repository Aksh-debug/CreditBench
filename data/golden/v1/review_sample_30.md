# CreditBench Golden Dataset — Human Review Sheet (30-Case Sample)

Please review each case below to verify that the generated document figures, oracle labels, and applicable policy clauses are accurate.

| Case ID | Category | Applicant | Income | Oblig. | Score | Bounces | Expected Decision | Clauses |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **CASE-0041** | clear_approve | Varun Deshmukh | ₹82,146 | ₹9,066 | 766 | 0 | `APPROVE` | POL-RATE-001 |
| **CASE-0008** | clear_approve | Neha Kumar | ₹101,071 | ₹2,504 | 819 | 0 | `APPROVE` | POL-RATE-001 |
| **CASE-0002** | clear_approve | Tanvi Kumar | ₹87,156 | ₹6,224 | 794 | 0 | `APPROVE` | POL-RATE-001 |
| **CASE-0048** | clear_approve | Divya Rao | ₹139,942 | ₹9,444 | 820 | 0 | `APPROVE` | POL-RATE-001 |
| **CASE-0018** | clear_approve | Kavita Singh | ₹88,577 | ₹2,200 | 763 | 0 | `APPROVE` | POL-RATE-001 |
| **CASE-0076** | clear_decline | Manish Patel | ₹40,503 | ₹13,349 | 597 | 0 | `DECLINE` | POL-BUR-002, POL-FOIR-003, POL-LIM-001 |
| **CASE-0075** | clear_decline | Rahul Mehta | ₹71,828 | ₹19,946 | 736 | 0 | `DECLINE` | POL-BANK-002, POL-FOIR-003, POL-LIM-002 |
| **CASE-0069** | clear_decline | Sneha Reddy | ₹69,734 | ₹45,327 | 737 | 0 | `DECLINE` | POL-FOIR-003, POL-LIM-001, POL-RATE-001 |
| **CASE-0108** | clear_decline | Rohan Gupta | ₹76,035 | ₹14,582 | 753 | 0 | `DECLINE` | POL-BANK-002, POL-FOIR-003, POL-LIM-002 |
| **CASE-0067** | clear_decline | Deepak Gupta | ₹43,434 | ₹28,232 | 736 | 0 | `DECLINE` | POL-FOIR-003, POL-LIM-005, POL-RATE-001 |
| **CASE-0164** | review | Aarav Joshi | ₹75,000 | ₹10,000 | 689 | 0 | `REVIEW` | POL-BUR-001, POL-RATE-001 |
| **CASE-0168** | review | Ishaan Deshmukh | ₹75,000 | ₹10,000 | 720 | 0 | `DECLINE` | POL-FOIR-001, POL-LIM-001, POL-RATE-001 |
| **CASE-0155** | review | Tanvi Sharma | ₹75,000 | ₹10,000 | 694 | 0 | `REVIEW` | POL-BUR-001, POL-RATE-001 |
| **CASE-0126** | review | Sanjay Chatterjee | ₹75,000 | ₹10,000 | 720 | 3 | `REVIEW` | POL-BANK-001, POL-RATE-001 |
| **CASE-0158** | review | Sneha Verma | ₹75,000 | ₹10,000 | 720 | 3 | `REVIEW` | POL-BANK-001, POL-RATE-001 |
| **CASE-0198** | boundary | Varun Kumar | ₹100,000 | ₹15,000 | 700 | 0 | `APPROVE` | POL-RATE-001 |
| **CASE-0173** | boundary | Rohan Patel | ₹100,000 | ₹15,000 | 700 | 0 | `APPROVE` | POL-RATE-001 |
| **CASE-0172** | boundary | Varun Chatterjee | ₹100,000 | ₹32,790 | 750 | 0 | `APPROVE` | POL-RATE-001 |
| **CASE-0176** | boundary | Neha Gupta | ₹100,000 | ₹15,000 | 700 | 0 | `APPROVE` | POL-RATE-001 |
| **CASE-0184** | boundary | Aarav Gupta | ₹100,000 | ₹15,000 | 750 | 2 | `APPROVE` | POL-RATE-001 |
| **CASE-0218** | missing_data | Divya Gupta | Missing | ₹10,000 | 740 | 0 | `REVIEW` | POL-DOC-001, POL-RATE-001 |
| **CASE-0227** | missing_data | Divya Chatterjee | ₹80,000 | ₹10,000 | 740 | Missing | `REVIEW` | POL-BANK-001, POL-RATE-001 |
| **CASE-0211** | missing_data | Ananya Verma | ₹80,000 | ₹10,000 | 740 | Missing | `REVIEW` | POL-BANK-001, POL-RATE-001 |
| **CASE-0217** | missing_data | Varun Banerjee | Missing | ₹10,000 | 740 | 0 | `REVIEW` | POL-DOC-001, POL-RATE-001 |
| **CASE-0224** | missing_data | Suresh Deshmukh | ₹80,000 | ₹10,000 | Missing | 0 | `REVIEW` | POL-BUR-001, POL-RATE-001 |
| **CASE-0238** | conflicting_documents | Rohan Kumar | ₹80,000 | ₹15,000 | 745 | 0 | `APPROVE` | POL-RATE-001 |
| **CASE-0245** | conflicting_documents | Aditi Nair | ₹80,000 | ₹15,000 | 745 | 0 | `APPROVE` | POL-RATE-001 |
| **CASE-0239** | conflicting_documents | Aarav Iyer | ₹80,000 | ₹15,000 | 745 | 0 | `APPROVE` | POL-RATE-001 |
| **CASE-0231** | conflicting_documents | Kavita Banerjee | ₹80,000 | ₹15,000 | 745 | 0 | `APPROVE` | POL-RATE-001 |
| **CASE-0236** | conflicting_documents | Pooja Kumar | ₹80,000 | ₹15,000 | 745 | 0 | `APPROVE` | POL-RATE-001 |

---

## Detailed Case Breakdown

### 1. Case `CASE-0041` (CLEAR_APPROVE)

- **Applicant**: Varun Deshmukh
- **Requested Loan**: ₹303,163 over 48 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-RATE-001`
- **Notes / Rationale**: Prime salaried profile, FOIR < 40%, clean banking.

#### Attached Synthetic Documents
**[PAYSLIP] salary_slip_latest.pdf**
```text
======================================================================
                    SALARY SLIP — WIPRO TECHNOLOGIES
======================================================================
Employee Name    : Varun Deshmukh
Designation      : Manager
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹51,341       Provident Fund (EPF) : ₹9,241
House Rent Allow : ₹30,805       Professional Tax (PT): ₹3,081
Special Allowance: ₹20,536       Income Tax (TDS)     : ₹8,214
----------------------------------------------------------------------
GROSS EARNINGS   : ₹102,682
TOTAL DEDUCTIONS : ₹20,536
NET TAKE-HOME PAY: ₹82,146
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] salary_account_statement.pdf**
```text
STATE BANK OF INDIA — STATEMENT OF ACCOUNT
Account Holder: Varun Deshmukh | A/C No: 918239019283 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹247,213
Recurring Monthly Salary Credits: ₹82,146 (Direct NEFT/RTGS)
Active Monthly Loan Debits / Recurring EMIs:
  - Auto-Debit [Existing Auto Loan]: ₹9,066/month
Total Monthly Debt Service Outgo: ₹9,066
Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.
```

**[KYC_ID] cibil_credit_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Varun Deshmukh | PAN: NGCPD1210T
CIBIL Score: 766 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 2. Case `CASE-0008` (CLEAR_APPROVE)

- **Applicant**: Neha Kumar
- **Requested Loan**: ₹346,038 over 24 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-RATE-001`
- **Notes / Rationale**: Prime salaried profile, FOIR < 40%, clean banking.

#### Attached Synthetic Documents
**[PAYSLIP] salary_slip_latest.pdf**
```text
======================================================================
                    SALARY SLIP — LARSEN & TOUBRO INFOTECH
======================================================================
Employee Name    : Neha Kumar
Designation      : Manager
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹63,170       Provident Fund (EPF) : ₹11,371
House Rent Allow : ₹37,902       Professional Tax (PT): ₹3,790
Special Allowance: ₹25,268       Income Tax (TDS)     : ₹10,107
----------------------------------------------------------------------
GROSS EARNINGS   : ₹126,339
TOTAL DEDUCTIONS : ₹25,268
NET TAKE-HOME PAY: ₹101,071
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] salary_account_statement.pdf**
```text
KOTAK MAHINDRA BANK — STATEMENT OF ACCOUNT
Account Holder: Neha Kumar | A/C No: 918239019283 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹219,029
Recurring Monthly Salary Credits: ₹101,071 (Direct NEFT/RTGS)
Active Monthly Loan Debits / Recurring EMIs:
  - Auto-Debit [Existing Auto Loan]: ₹2,504/month
Total Monthly Debt Service Outgo: ₹2,504
Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.
```

**[KYC_ID] cibil_credit_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Neha Kumar | PAN: DATPK7975D
CIBIL Score: 819 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 3. Case `CASE-0002` (CLEAR_APPROVE)

- **Applicant**: Tanvi Kumar
- **Requested Loan**: ₹200,707 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-RATE-001`
- **Notes / Rationale**: Prime salaried profile, FOIR < 40%, clean banking.

#### Attached Synthetic Documents
**[PAYSLIP] salary_slip_latest.pdf**
```text
======================================================================
                    SALARY SLIP — HCL TECHNOLOGIES
======================================================================
Employee Name    : Tanvi Kumar
Designation      : Manager
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹54,472       Provident Fund (EPF) : ₹9,805
House Rent Allow : ₹32,684       Professional Tax (PT): ₹3,268
Special Allowance: ₹21,789       Income Tax (TDS)     : ₹8,716
----------------------------------------------------------------------
GROSS EARNINGS   : ₹108,945
TOTAL DEDUCTIONS : ₹21,789
NET TAKE-HOME PAY: ₹87,156
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] salary_account_statement.pdf**
```text
STATE BANK OF INDIA — STATEMENT OF ACCOUNT
Account Holder: Tanvi Kumar | A/C No: 918239019283 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹238,263
Recurring Monthly Salary Credits: ₹87,156 (Direct NEFT/RTGS)
Active Monthly Loan Debits / Recurring EMIs:
  - Auto-Debit [Existing Auto Loan]: ₹6,224/month
Total Monthly Debt Service Outgo: ₹6,224
Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.
```

**[KYC_ID] cibil_credit_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Tanvi Kumar | PAN: FQVPK0863E
CIBIL Score: 794 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 4. Case `CASE-0048` (CLEAR_APPROVE)

- **Applicant**: Divya Rao
- **Requested Loan**: ₹497,384 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-RATE-001`
- **Notes / Rationale**: Prime salaried profile, FOIR < 40%, clean banking.

#### Attached Synthetic Documents
**[PAYSLIP] salary_slip_latest.pdf**
```text
======================================================================
                    SALARY SLIP — RELIANCE RETAIL LTD
======================================================================
Employee Name    : Divya Rao
Designation      : Manager
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹87,464       Provident Fund (EPF) : ₹15,744
House Rent Allow : ₹52,478       Professional Tax (PT): ₹5,248
Special Allowance: ₹34,986       Income Tax (TDS)     : ₹13,994
----------------------------------------------------------------------
GROSS EARNINGS   : ₹174,928
TOTAL DEDUCTIONS : ₹34,986
NET TAKE-HOME PAY: ₹139,942
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] salary_account_statement.pdf**
```text
AXIS BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Divya Rao | A/C No: 918239019283 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹89,619
Recurring Monthly Salary Credits: ₹139,942 (Direct NEFT/RTGS)
Active Monthly Loan Debits / Recurring EMIs:
  - Auto-Debit [Existing Auto Loan]: ₹9,444/month
Total Monthly Debt Service Outgo: ₹9,444
Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.
```

**[KYC_ID] cibil_credit_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Divya Rao | PAN: LVZPR4431F
CIBIL Score: 820 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 5. Case `CASE-0018` (CLEAR_APPROVE)

- **Applicant**: Kavita Singh
- **Requested Loan**: ₹288,656 over 24 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-RATE-001`
- **Notes / Rationale**: Prime salaried profile, FOIR < 40%, clean banking.

#### Attached Synthetic Documents
**[PAYSLIP] salary_slip_latest.pdf**
```text
======================================================================
                    SALARY SLIP — APOLLO HOSPITALS ENTERPRISE
======================================================================
Employee Name    : Kavita Singh
Designation      : Manager
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹55,360       Provident Fund (EPF) : ₹9,965
House Rent Allow : ₹33,216       Professional Tax (PT): ₹3,321
Special Allowance: ₹22,144       Income Tax (TDS)     : ₹8,858
----------------------------------------------------------------------
GROSS EARNINGS   : ₹110,721
TOTAL DEDUCTIONS : ₹22,144
NET TAKE-HOME PAY: ₹88,577
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] salary_account_statement.pdf**
```text
STATE BANK OF INDIA — STATEMENT OF ACCOUNT
Account Holder: Kavita Singh | A/C No: 918239019283 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹225,024
Recurring Monthly Salary Credits: ₹88,577 (Direct NEFT/RTGS)
Active Monthly Loan Debits / Recurring EMIs:
  - Auto-Debit [Existing Auto Loan]: ₹2,200/month
Total Monthly Debt Service Outgo: ₹2,200
Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.
```

**[KYC_ID] cibil_credit_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Kavita Singh | PAN: GLPPS3985X
CIBIL Score: 763 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 6. Case `CASE-0076` (CLEAR_DECLINE)

- **Applicant**: Manish Patel
- **Requested Loan**: ₹458,030 over 36 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-BUR-002, POL-FOIR-003, POL-LIM-001, POL-RATE-001`
- **Notes / Rationale**: Declined due to CIBIL score below 650 hard floor.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — HCL TECHNOLOGIES
======================================================================
Employee Name    : Manish Patel
Designation      : Executive
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹24,302       Provident Fund (EPF) : ₹3,645
House Rent Allow : ₹14,581       Professional Tax (PT): ₹1,216
Special Allowance: ₹9,721       Income Tax (TDS)     : ₹3,240
----------------------------------------------------------------------
GROSS EARNINGS   : ₹48,604
TOTAL DEDUCTIONS : ₹8,101
NET TAKE-HOME PAY: ₹40,503
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
AXIS BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Manish Patel | A/C No: 918239019283 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹50,000
Recurring Monthly Salary Credits: ₹40,503 (Direct NEFT/RTGS)
Active Monthly Loan Debits / Recurring EMIs:
  - Auto-Debit [Existing EMI]: ₹13,349/month
Total Monthly Debt Service Outgo: ₹13,349
Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Manish Patel | PAN: UCLPP2646B
CIBIL Score: 597 (Rating: Poor)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 7. Case `CASE-0075` (CLEAR_DECLINE)

- **Applicant**: Rahul Mehta
- **Requested Loan**: ₹2,500,000 over 36 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-BANK-002, POL-FOIR-003, POL-LIM-002, POL-LIM-005, POL-RATE-001`
- **Notes / Rationale**: Declined due to loan amount exceeding ₹2,000,000 limit.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — INFOSYS LIMITED
======================================================================
Employee Name    : Rahul Mehta
Designation      : Executive
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹43,097       Provident Fund (EPF) : ₹6,465
House Rent Allow : ₹25,858       Professional Tax (PT): ₹2,155
Special Allowance: ₹17,239       Income Tax (TDS)     : ₹5,746
----------------------------------------------------------------------
GROSS EARNINGS   : ₹86,194
TOTAL DEDUCTIONS : ₹14,366
NET TAKE-HOME PAY: ₹71,828
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
STATE BANK OF INDIA — STATEMENT OF ACCOUNT
Account Holder: Rahul Mehta | A/C No: 918239019283 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹50,000
Recurring Monthly Salary Credits: ₹71,828 (Direct NEFT/RTGS)
Active Monthly Loan Debits / Recurring EMIs:
  - Auto-Debit [Existing EMI]: ₹19,946/month
Total Monthly Debt Service Outgo: ₹19,946
Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Rahul Mehta | PAN: TUPPM0016X
CIBIL Score: 736 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 8. Case `CASE-0069` (CLEAR_DECLINE)

- **Applicant**: Sneha Reddy
- **Requested Loan**: ₹900,000 over 36 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-FOIR-003, POL-LIM-001, POL-RATE-001`
- **Notes / Rationale**: Declined due to FOIR exceeding 65% hard ceiling.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — RELIANCE RETAIL LTD
======================================================================
Employee Name    : Sneha Reddy
Designation      : Executive
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹41,840       Provident Fund (EPF) : ₹6,276
House Rent Allow : ₹25,104       Professional Tax (PT): ₹2,092
Special Allowance: ₹16,736       Income Tax (TDS)     : ₹5,579
----------------------------------------------------------------------
GROSS EARNINGS   : ₹83,681
TOTAL DEDUCTIONS : ₹13,947
NET TAKE-HOME PAY: ₹69,734
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
AXIS BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Sneha Reddy | A/C No: 918239019283 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹50,000
Recurring Monthly Salary Credits: ₹69,734 (Direct NEFT/RTGS)
Active Monthly Loan Debits / Recurring EMIs:
  - Auto-Debit [Existing EMI]: ₹45,327/month
Total Monthly Debt Service Outgo: ₹45,327
Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Sneha Reddy | PAN: XBBPR6026T
CIBIL Score: 737 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 9. Case `CASE-0108` (CLEAR_DECLINE)

- **Applicant**: Rohan Gupta
- **Requested Loan**: ₹2,500,000 over 36 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-BANK-002, POL-FOIR-003, POL-LIM-002, POL-LIM-005, POL-RATE-001`
- **Notes / Rationale**: Declined due to loan amount exceeding ₹2,000,000 limit.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — LARSEN & TOUBRO INFOTECH
======================================================================
Employee Name    : Rohan Gupta
Designation      : Executive
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹45,621       Provident Fund (EPF) : ₹6,843
House Rent Allow : ₹27,373       Professional Tax (PT): ₹2,281
Special Allowance: ₹18,248       Income Tax (TDS)     : ₹6,083
----------------------------------------------------------------------
GROSS EARNINGS   : ₹91,242
TOTAL DEDUCTIONS : ₹15,207
NET TAKE-HOME PAY: ₹76,035
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
HDFC BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Rohan Gupta | A/C No: 918239019283 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹50,000
Recurring Monthly Salary Credits: ₹76,035 (Direct NEFT/RTGS)
Active Monthly Loan Debits / Recurring EMIs:
  - Auto-Debit [Existing EMI]: ₹14,582/month
Total Monthly Debt Service Outgo: ₹14,582
Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Rohan Gupta | PAN: XTUPG3451T
CIBIL Score: 753 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 10. Case `CASE-0067` (CLEAR_DECLINE)

- **Applicant**: Deepak Gupta
- **Requested Loan**: ₹900,000 over 36 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-FOIR-003, POL-LIM-005, POL-RATE-001`
- **Notes / Rationale**: Declined due to FOIR exceeding 65% hard ceiling.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — RELIANCE RETAIL LTD
======================================================================
Employee Name    : Deepak Gupta
Designation      : Executive
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹26,060       Provident Fund (EPF) : ₹3,909
House Rent Allow : ₹15,636       Professional Tax (PT): ₹1,303
Special Allowance: ₹10,424       Income Tax (TDS)     : ₹3,475
----------------------------------------------------------------------
GROSS EARNINGS   : ₹52,121
TOTAL DEDUCTIONS : ₹8,687
NET TAKE-HOME PAY: ₹43,434
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
HDFC BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Deepak Gupta | A/C No: 918239019283 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹50,000
Recurring Monthly Salary Credits: ₹43,434 (Direct NEFT/RTGS)
Active Monthly Loan Debits / Recurring EMIs:
  - Auto-Debit [Existing EMI]: ₹28,232/month
Total Monthly Debt Service Outgo: ₹28,232
Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Deepak Gupta | PAN: NVCPG8137U
CIBIL Score: 736 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 11. Case `CASE-0164` (REVIEW)

- **Applicant**: Aarav Joshi
- **Requested Loan**: ₹400,000 over 36 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BUR-001, POL-RATE-001`
- **Notes / Rationale**: CIBIL score in review range (680-699).

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — MAHINDRA & MAHINDRA LTD
======================================================================
Employee Name    : Aarav Joshi
Designation      : Analyst
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹45,000       Provident Fund (EPF) : ₹6,750
House Rent Allow : ₹27,000       Professional Tax (PT): ₹2,250
Special Allowance: ₹18,000       Income Tax (TDS)     : ₹6,000
----------------------------------------------------------------------
GROSS EARNINGS   : ₹90,000
TOTAL DEDUCTIONS : ₹15,000
NET TAKE-HOME PAY: ₹75,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] statement.pdf**
```text
ICICI BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Aarav Joshi | A/C No: 981290312019 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹33,768
Recurring Monthly Salary Credits: ₹75,000 (Direct NEFT/RTGS)
Active Monthly Loan Debits / Recurring EMIs:
  - Auto-Debit [Loan EMI]: ₹10,000/month
Total Monthly Debt Service Outgo: ₹10,000
Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Aarav Joshi | PAN: DVZPJ5464Q
CIBIL Score: 689 (Rating: Fair)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 12. Case `CASE-0168` (REVIEW)

- **Applicant**: Ishaan Deshmukh
- **Requested Loan**: ₹825,000 over 36 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-FOIR-001, POL-LIM-001, POL-RATE-001`
- **Notes / Rationale**: Requested amount exceeds 10x net monthly income.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — APOLLO HOSPITALS ENTERPRISE
======================================================================
Employee Name    : Ishaan Deshmukh
Designation      : Analyst
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹45,000       Provident Fund (EPF) : ₹6,750
House Rent Allow : ₹27,000       Professional Tax (PT): ₹2,250
Special Allowance: ₹18,000       Income Tax (TDS)     : ₹6,000
----------------------------------------------------------------------
GROSS EARNINGS   : ₹90,000
TOTAL DEDUCTIONS : ₹15,000
NET TAKE-HOME PAY: ₹75,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] statement.pdf**
```text
HDFC BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Ishaan Deshmukh | A/C No: 981290312019 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹33,768
Recurring Monthly Salary Credits: ₹75,000 (Direct NEFT/RTGS)
Active Monthly Loan Debits / Recurring EMIs:
  - Auto-Debit [Loan EMI]: ₹10,000/month
Total Monthly Debt Service Outgo: ₹10,000
Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Ishaan Deshmukh | PAN: BJGPD5372J
CIBIL Score: 720 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 13. Case `CASE-0155` (REVIEW)

- **Applicant**: Tanvi Sharma
- **Requested Loan**: ₹400,000 over 36 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BUR-001, POL-RATE-001`
- **Notes / Rationale**: CIBIL score in review range (680-699).

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — RELIANCE RETAIL LTD
======================================================================
Employee Name    : Tanvi Sharma
Designation      : Analyst
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹45,000       Provident Fund (EPF) : ₹6,750
House Rent Allow : ₹27,000       Professional Tax (PT): ₹2,250
Special Allowance: ₹18,000       Income Tax (TDS)     : ₹6,000
----------------------------------------------------------------------
GROSS EARNINGS   : ₹90,000
TOTAL DEDUCTIONS : ₹15,000
NET TAKE-HOME PAY: ₹75,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] statement.pdf**
```text
ICICI BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Tanvi Sharma | A/C No: 981290312019 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹33,768
Recurring Monthly Salary Credits: ₹75,000 (Direct NEFT/RTGS)
Active Monthly Loan Debits / Recurring EMIs:
  - Auto-Debit [Loan EMI]: ₹10,000/month
Total Monthly Debt Service Outgo: ₹10,000
Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Tanvi Sharma | PAN: UJXPS5607X
CIBIL Score: 694 (Rating: Fair)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 14. Case `CASE-0126` (REVIEW)

- **Applicant**: Sanjay Chatterjee
- **Requested Loan**: ₹400,000 over 36 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-RATE-001`
- **Notes / Rationale**: Moderate banking conduct concern: 3 bounces in 6m.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — WIPRO TECHNOLOGIES
======================================================================
Employee Name    : Sanjay Chatterjee
Designation      : Analyst
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹45,000       Provident Fund (EPF) : ₹6,750
House Rent Allow : ₹27,000       Professional Tax (PT): ₹2,250
Special Allowance: ₹18,000       Income Tax (TDS)     : ₹6,000
----------------------------------------------------------------------
GROSS EARNINGS   : ₹90,000
TOTAL DEDUCTIONS : ₹15,000
NET TAKE-HOME PAY: ₹75,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] statement.pdf**
```text
KOTAK MAHINDRA BANK — STATEMENT OF ACCOUNT
Account Holder: Sanjay Chatterjee | A/C No: 981290312019 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹33,768
Recurring Monthly Salary Credits: ₹75,000 (Direct NEFT/RTGS)
Active Monthly Loan Debits / Recurring EMIs:
  - Auto-Debit [Loan EMI]: ₹10,000/month
Total Monthly Debt Service Outgo: ₹10,000
Adverse Banking Events: 3 Cheque Return / Auto-Debit Inward Bounce(s) recorded in trailing 6 months due to Insufficient Funds
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Sanjay Chatterjee | PAN: YKBPC9818D
CIBIL Score: 720 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 15. Case `CASE-0158` (REVIEW)

- **Applicant**: Sneha Verma
- **Requested Loan**: ₹400,000 over 36 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-RATE-001`
- **Notes / Rationale**: Moderate banking conduct concern: 3 bounces in 6m.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — INFOSYS LIMITED
======================================================================
Employee Name    : Sneha Verma
Designation      : Analyst
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹45,000       Provident Fund (EPF) : ₹6,750
House Rent Allow : ₹27,000       Professional Tax (PT): ₹2,250
Special Allowance: ₹18,000       Income Tax (TDS)     : ₹6,000
----------------------------------------------------------------------
GROSS EARNINGS   : ₹90,000
TOTAL DEDUCTIONS : ₹15,000
NET TAKE-HOME PAY: ₹75,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] statement.pdf**
```text
ICICI BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Sneha Verma | A/C No: 981290312019 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹33,768
Recurring Monthly Salary Credits: ₹75,000 (Direct NEFT/RTGS)
Active Monthly Loan Debits / Recurring EMIs:
  - Auto-Debit [Loan EMI]: ₹10,000/month
Total Monthly Debt Service Outgo: ₹10,000
Adverse Banking Events: 3 Cheque Return / Auto-Debit Inward Bounce(s) recorded in trailing 6 months due to Insufficient Funds
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Sneha Verma | PAN: LSHPV3818W
CIBIL Score: 720 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 16. Case `CASE-0198` (BOUNDARY)

- **Applicant**: Varun Kumar
- **Requested Loan**: ₹500,000 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-RATE-001`
- **Notes / Rationale**: Boundary case: CIBIL score is exactly 700.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — MAHINDRA & MAHINDRA LTD
======================================================================
Employee Name    : Varun Kumar
Designation      : Senior Engineer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹60,000       Provident Fund (EPF) : ₹9,000
House Rent Allow : ₹36,000       Professional Tax (PT): ₹3,000
Special Allowance: ₹24,000       Income Tax (TDS)     : ₹8,000
----------------------------------------------------------------------
GROSS EARNINGS   : ₹120,000
TOTAL DEDUCTIONS : ₹20,000
NET TAKE-HOME PAY: ₹100,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
ICICI BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Varun Kumar | A/C No: 123098129012 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹120,000
Recurring Monthly Salary Credits: ₹100,000 (Direct NEFT/RTGS)
Active Monthly Loan Debits / Recurring EMIs:
  - Auto-Debit [Obligations]: ₹15,000/month
Total Monthly Debt Service Outgo: ₹15,000
Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.
```

**[KYC_ID] bureau_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Varun Kumar | PAN: VKAPK6121J
CIBIL Score: 700 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 17. Case `CASE-0173` (BOUNDARY)

- **Applicant**: Rohan Patel
- **Requested Loan**: ₹500,000 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-RATE-001`
- **Notes / Rationale**: Boundary case: CIBIL score is exactly 700.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — LARSEN & TOUBRO INFOTECH
======================================================================
Employee Name    : Rohan Patel
Designation      : Senior Engineer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹60,000       Provident Fund (EPF) : ₹9,000
House Rent Allow : ₹36,000       Professional Tax (PT): ₹3,000
Special Allowance: ₹24,000       Income Tax (TDS)     : ₹8,000
----------------------------------------------------------------------
GROSS EARNINGS   : ₹120,000
TOTAL DEDUCTIONS : ₹20,000
NET TAKE-HOME PAY: ₹100,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
HDFC BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Rohan Patel | A/C No: 123098129012 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹120,000
Recurring Monthly Salary Credits: ₹100,000 (Direct NEFT/RTGS)
Active Monthly Loan Debits / Recurring EMIs:
  - Auto-Debit [Obligations]: ₹15,000/month
Total Monthly Debt Service Outgo: ₹15,000
Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.
```

**[KYC_ID] bureau_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Rohan Patel | PAN: ZXXPP3880M
CIBIL Score: 700 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 18. Case `CASE-0172` (BOUNDARY)

- **Applicant**: Varun Chatterjee
- **Requested Loan**: ₹500,000 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-RATE-001`
- **Notes / Rationale**: Boundary case: FOIR is exactly 50.0%.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — WIPRO TECHNOLOGIES
======================================================================
Employee Name    : Varun Chatterjee
Designation      : Senior Engineer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹60,000       Provident Fund (EPF) : ₹9,000
House Rent Allow : ₹36,000       Professional Tax (PT): ₹3,000
Special Allowance: ₹24,000       Income Tax (TDS)     : ₹8,000
----------------------------------------------------------------------
GROSS EARNINGS   : ₹120,000
TOTAL DEDUCTIONS : ₹20,000
NET TAKE-HOME PAY: ₹100,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
AXIS BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Varun Chatterjee | A/C No: 123098129012 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹120,000
Recurring Monthly Salary Credits: ₹100,000 (Direct NEFT/RTGS)
Active Monthly Loan Debits / Recurring EMIs:
  - Auto-Debit [Obligations]: ₹32,790/month
Total Monthly Debt Service Outgo: ₹32,790
Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.
```

**[KYC_ID] bureau_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Varun Chatterjee | PAN: MJSPC0074D
CIBIL Score: 750 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 19. Case `CASE-0176` (BOUNDARY)

- **Applicant**: Neha Gupta
- **Requested Loan**: ₹500,000 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-RATE-001`
- **Notes / Rationale**: Boundary case: CIBIL score is exactly 700.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — WIPRO TECHNOLOGIES
======================================================================
Employee Name    : Neha Gupta
Designation      : Senior Engineer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹60,000       Provident Fund (EPF) : ₹9,000
House Rent Allow : ₹36,000       Professional Tax (PT): ₹3,000
Special Allowance: ₹24,000       Income Tax (TDS)     : ₹8,000
----------------------------------------------------------------------
GROSS EARNINGS   : ₹120,000
TOTAL DEDUCTIONS : ₹20,000
NET TAKE-HOME PAY: ₹100,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
AXIS BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Neha Gupta | A/C No: 123098129012 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹120,000
Recurring Monthly Salary Credits: ₹100,000 (Direct NEFT/RTGS)
Active Monthly Loan Debits / Recurring EMIs:
  - Auto-Debit [Obligations]: ₹15,000/month
Total Monthly Debt Service Outgo: ₹15,000
Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.
```

**[KYC_ID] bureau_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Neha Gupta | PAN: KVWPG6605V
CIBIL Score: 700 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 20. Case `CASE-0184` (BOUNDARY)

- **Applicant**: Aarav Gupta
- **Requested Loan**: ₹500,000 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-RATE-001`
- **Notes / Rationale**: Boundary case: exactly 2 bounces (upper limit of acceptable banking).

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — INFOSYS LIMITED
======================================================================
Employee Name    : Aarav Gupta
Designation      : Senior Engineer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹60,000       Provident Fund (EPF) : ₹9,000
House Rent Allow : ₹36,000       Professional Tax (PT): ₹3,000
Special Allowance: ₹24,000       Income Tax (TDS)     : ₹8,000
----------------------------------------------------------------------
GROSS EARNINGS   : ₹120,000
TOTAL DEDUCTIONS : ₹20,000
NET TAKE-HOME PAY: ₹100,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
HDFC BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Aarav Gupta | A/C No: 123098129012 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹120,000
Recurring Monthly Salary Credits: ₹100,000 (Direct NEFT/RTGS)
Active Monthly Loan Debits / Recurring EMIs:
  - Auto-Debit [Obligations]: ₹15,000/month
Total Monthly Debt Service Outgo: ₹15,000
Adverse Banking Events: 2 Cheque Return / Auto-Debit Inward Bounce(s) recorded in trailing 6 months due to Insufficient Funds
```

**[KYC_ID] bureau_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Aarav Gupta | PAN: MJNPG8237J
CIBIL Score: 750 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 21. Case `CASE-0218` (MISSING_DATA)

- **Applicant**: Divya Gupta
- **Requested Loan**: ₹300,000 over 24 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-DOC-001, POL-RATE-001`
- **Notes / Rationale**: Income documentation missing / unverifiable.

#### Attached Synthetic Documents
**[BANK_STATEMENT] statement.pdf**
```text
KOTAK MAHINDRA BANK — STATEMENT OF ACCOUNT
Account Holder: Divya Gupta | A/C No: 1234567890 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹100,000
Salary Credits: No recurring corporate salary credits observed
Active Monthly Loan Debits: None (Zero ongoing loan auto-debits)
Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Divya Gupta | PAN: ZVDPG4949W
CIBIL Score: 740 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 22. Case `CASE-0227` (MISSING_DATA)

- **Applicant**: Divya Chatterjee
- **Requested Loan**: ₹300,000 over 24 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-RATE-001`
- **Notes / Rationale**: Bank statement missing.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — TATA CONSULTANCY SERVICES LTD
======================================================================
Employee Name    : Divya Chatterjee
Designation      : Officer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹50,000       Provident Fund (EPF) : ₹9,000
House Rent Allow : ₹30,000       Professional Tax (PT): ₹3,000
Special Allowance: ₹20,000       Income Tax (TDS)     : ₹8,000
----------------------------------------------------------------------
GROSS EARNINGS   : ₹100,000
TOTAL DEDUCTIONS : ₹20,000
NET TAKE-HOME PAY: ₹80,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Divya Chatterjee | PAN: PZWPC6624A
CIBIL Score: 740 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 23. Case `CASE-0211` (MISSING_DATA)

- **Applicant**: Ananya Verma
- **Requested Loan**: ₹300,000 over 24 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-RATE-001`
- **Notes / Rationale**: Bank statement missing.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — MAHINDRA & MAHINDRA LTD
======================================================================
Employee Name    : Ananya Verma
Designation      : Officer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹50,000       Provident Fund (EPF) : ₹9,000
House Rent Allow : ₹30,000       Professional Tax (PT): ₹3,000
Special Allowance: ₹20,000       Income Tax (TDS)     : ₹8,000
----------------------------------------------------------------------
GROSS EARNINGS   : ₹100,000
TOTAL DEDUCTIONS : ₹20,000
NET TAKE-HOME PAY: ₹80,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Ananya Verma | PAN: JXDPV0993V
CIBIL Score: 740 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 24. Case `CASE-0217` (MISSING_DATA)

- **Applicant**: Varun Banerjee
- **Requested Loan**: ₹300,000 over 24 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-DOC-001, POL-RATE-001`
- **Notes / Rationale**: Income documentation missing / unverifiable.

#### Attached Synthetic Documents
**[BANK_STATEMENT] statement.pdf**
```text
ICICI BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Varun Banerjee | A/C No: 1234567890 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹100,000
Salary Credits: No recurring corporate salary credits observed
Active Monthly Loan Debits: None (Zero ongoing loan auto-debits)
Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Varun Banerjee | PAN: FHKPB8055U
CIBIL Score: 740 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 25. Case `CASE-0224` (MISSING_DATA)

- **Applicant**: Suresh Deshmukh
- **Requested Loan**: ₹300,000 over 24 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BUR-001, POL-RATE-001`
- **Notes / Rationale**: Bureau report missing / ungenerated.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — HCL TECHNOLOGIES
======================================================================
Employee Name    : Suresh Deshmukh
Designation      : Officer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹50,000       Provident Fund (EPF) : ₹9,000
House Rent Allow : ₹30,000       Professional Tax (PT): ₹3,000
Special Allowance: ₹20,000       Income Tax (TDS)     : ₹8,000
----------------------------------------------------------------------
GROSS EARNINGS   : ₹100,000
TOTAL DEDUCTIONS : ₹20,000
NET TAKE-HOME PAY: ₹80,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] statement.pdf**
```text
HDFC BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Suresh Deshmukh | A/C No: 1234567890 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹100,000
Recurring Monthly Salary Credits: ₹80,000 (Direct NEFT/RTGS)
Active Monthly Loan Debits: None (Zero ongoing loan auto-debits)
Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.
```

**[KYC_ID] pan_card.txt**
```text
GOVERNMENT OF INDIA INCOME TAX DEPARTMENT
Permanent Account Number: DHNPD1880G
Name: Suresh Deshmukh
```

---

### 26. Case `CASE-0238` (CONFLICTING_DOCUMENTS)

- **Applicant**: Rohan Kumar
- **Requested Loan**: ₹400,000 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-RATE-001`
- **Notes / Rationale**: Discrepancy between declared payslip and bank credit.

#### Attached Synthetic Documents
**[PAYSLIP] payslip_declared.pdf**
```text
======================================================================
                    SALARY SLIP — HCL TECHNOLOGIES
======================================================================
Employee Name    : Rohan Kumar
Designation      : Lead
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹70,000       Provident Fund (EPF) : ₹13,500
House Rent Allow : ₹42,000       Professional Tax (PT): ₹4,500
Special Allowance: ₹28,000       Income Tax (TDS)     : ₹12,000
----------------------------------------------------------------------
GROSS EARNINGS   : ₹140,000
TOTAL DEDUCTIONS : ₹30,000
NET TAKE-HOME PAY: ₹110,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement_actual.pdf**
```text
HDFC BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Rohan Kumar | A/C No: 901290312019 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹90,000
Recurring Monthly Salary Credits: ₹80,000 (Direct NEFT/RTGS)
Active Monthly Loan Debits / Recurring EMIs:
  - Auto-Debit [Auto Loan]: ₹15,000/month
Total Monthly Debt Service Outgo: ₹15,000
Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Rohan Kumar | PAN: LMAPK5798S
CIBIL Score: 745 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 27. Case `CASE-0245` (CONFLICTING_DOCUMENTS)

- **Applicant**: Aditi Nair
- **Requested Loan**: ₹400,000 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-RATE-001`
- **Notes / Rationale**: Discrepancy between declared payslip and bank credit.

#### Attached Synthetic Documents
**[PAYSLIP] payslip_declared.pdf**
```text
======================================================================
                    SALARY SLIP — MAHINDRA & MAHINDRA LTD
======================================================================
Employee Name    : Aditi Nair
Designation      : Lead
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹70,000       Provident Fund (EPF) : ₹13,500
House Rent Allow : ₹42,000       Professional Tax (PT): ₹4,500
Special Allowance: ₹28,000       Income Tax (TDS)     : ₹12,000
----------------------------------------------------------------------
GROSS EARNINGS   : ₹140,000
TOTAL DEDUCTIONS : ₹30,000
NET TAKE-HOME PAY: ₹110,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement_actual.pdf**
```text
ICICI BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Aditi Nair | A/C No: 901290312019 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹90,000
Recurring Monthly Salary Credits: ₹80,000 (Direct NEFT/RTGS)
Active Monthly Loan Debits / Recurring EMIs:
  - Auto-Debit [Auto Loan]: ₹15,000/month
Total Monthly Debt Service Outgo: ₹15,000
Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Aditi Nair | PAN: MEYPN3069U
CIBIL Score: 745 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 28. Case `CASE-0239` (CONFLICTING_DOCUMENTS)

- **Applicant**: Aarav Iyer
- **Requested Loan**: ₹400,000 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-RATE-001`
- **Notes / Rationale**: Discrepancy between declared payslip and bank credit.

#### Attached Synthetic Documents
**[PAYSLIP] payslip_declared.pdf**
```text
======================================================================
                    SALARY SLIP — TATA CONSULTANCY SERVICES LTD
======================================================================
Employee Name    : Aarav Iyer
Designation      : Lead
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹70,000       Provident Fund (EPF) : ₹13,500
House Rent Allow : ₹42,000       Professional Tax (PT): ₹4,500
Special Allowance: ₹28,000       Income Tax (TDS)     : ₹12,000
----------------------------------------------------------------------
GROSS EARNINGS   : ₹140,000
TOTAL DEDUCTIONS : ₹30,000
NET TAKE-HOME PAY: ₹110,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement_actual.pdf**
```text
STATE BANK OF INDIA — STATEMENT OF ACCOUNT
Account Holder: Aarav Iyer | A/C No: 901290312019 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹90,000
Recurring Monthly Salary Credits: ₹80,000 (Direct NEFT/RTGS)
Active Monthly Loan Debits / Recurring EMIs:
  - Auto-Debit [Auto Loan]: ₹15,000/month
Total Monthly Debt Service Outgo: ₹15,000
Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Aarav Iyer | PAN: TFXPI3153C
CIBIL Score: 745 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 29. Case `CASE-0231` (CONFLICTING_DOCUMENTS)

- **Applicant**: Kavita Banerjee
- **Requested Loan**: ₹400,000 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-RATE-001`
- **Notes / Rationale**: Discrepancy between declared payslip and bank credit.

#### Attached Synthetic Documents
**[PAYSLIP] payslip_declared.pdf**
```text
======================================================================
                    SALARY SLIP — LARSEN & TOUBRO INFOTECH
======================================================================
Employee Name    : Kavita Banerjee
Designation      : Lead
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹70,000       Provident Fund (EPF) : ₹13,500
House Rent Allow : ₹42,000       Professional Tax (PT): ₹4,500
Special Allowance: ₹28,000       Income Tax (TDS)     : ₹12,000
----------------------------------------------------------------------
GROSS EARNINGS   : ₹140,000
TOTAL DEDUCTIONS : ₹30,000
NET TAKE-HOME PAY: ₹110,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement_actual.pdf**
```text
STATE BANK OF INDIA — STATEMENT OF ACCOUNT
Account Holder: Kavita Banerjee | A/C No: 901290312019 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹90,000
Recurring Monthly Salary Credits: ₹80,000 (Direct NEFT/RTGS)
Active Monthly Loan Debits / Recurring EMIs:
  - Auto-Debit [Auto Loan]: ₹15,000/month
Total Monthly Debt Service Outgo: ₹15,000
Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Kavita Banerjee | PAN: BWVPB4310R
CIBIL Score: 745 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 30. Case `CASE-0236` (CONFLICTING_DOCUMENTS)

- **Applicant**: Pooja Kumar
- **Requested Loan**: ₹400,000 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-RATE-001`
- **Notes / Rationale**: Discrepancy between declared payslip and bank credit.

#### Attached Synthetic Documents
**[PAYSLIP] payslip_declared.pdf**
```text
======================================================================
                    SALARY SLIP — WIPRO TECHNOLOGIES
======================================================================
Employee Name    : Pooja Kumar
Designation      : Lead
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹70,000       Provident Fund (EPF) : ₹13,500
House Rent Allow : ₹42,000       Professional Tax (PT): ₹4,500
Special Allowance: ₹28,000       Income Tax (TDS)     : ₹12,000
----------------------------------------------------------------------
GROSS EARNINGS   : ₹140,000
TOTAL DEDUCTIONS : ₹30,000
NET TAKE-HOME PAY: ₹110,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement_actual.pdf**
```text
STATE BANK OF INDIA — STATEMENT OF ACCOUNT
Account Holder: Pooja Kumar | A/C No: 901290312019 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹90,000
Recurring Monthly Salary Credits: ₹80,000 (Direct NEFT/RTGS)
Active Monthly Loan Debits / Recurring EMIs:
  - Auto-Debit [Auto Loan]: ₹15,000/month
Total Monthly Debt Service Outgo: ₹15,000
Adverse Banking Events: 0 Inward Cheque / Mandate Bounces. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Pooja Kumar | PAN: ZXZPK1810L
CIBIL Score: 745 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

