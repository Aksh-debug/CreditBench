# CreditBench Golden Dataset — Human Review Sheet (30-Case Sample)

Please review each case below to verify that the generated document figures, oracle labels, and applicable policy clauses are accurate.

| Case ID | Category | Applicant | Income | Oblig. | Score | Bounces | EMI | FOIR | Decision | Decisive Clauses | Reason |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **CASE-0077** | boundary | Ananya Reddy | ₹100,000 | ₹5,995 | 700 | 0 | ₹13,080 | 19.1% | `APPROVE` | POL-BUR-001, POL-FOIR-001 | Boundary case: CIBIL score is exactly 700 (minimum acceptable prime score). |
| **CASE-0005** | boundary | Amit Kumar | ₹88,000 | ₹5,878 | 791 | 2 | ₹14,616 | 23.3% | `APPROVE` | POL-BUR-001, POL-FOIR-001 | Boundary case: exactly 2 bounces (upper limit of acceptable banking conduct). |
| **CASE-0129** | boundary | Amit Verma | ₹90,000 | ₹5,328 | 775 | 5 | ₹14,475 | 22.0% | `DECLINE` | POL-BANK-001 | Boundary case: exactly 5 bounces (just over >4 limit, triggering decline). |
| **CASE-0109** | boundary | Suresh Kumar | ₹124,000 | ₹7,266 | 679 | 0 | ₹15,440 | 18.3% | `DECLINE` | POL-BUR-001 | Boundary case: CIBIL score is 679 (just below 680 review floor, triggering decline). |
| **CASE-0106** | boundary | Divya Iyer | ₹106,000 | ₹4,444 | 780 | 2 | ₹17,899 | 21.1% | `APPROVE` | POL-BUR-001, POL-FOIR-001 | Boundary case: exactly 2 bounces (upper limit of acceptable banking conduct). |
| **CASE-0041** | missing_data | Tanvi Nair | ₹93,318 | Missing | 745 | Missing | ₹8,605 | 9.2% | `REVIEW` | POL-BANK-001, POL-DOC-001 | Bank statement missing / unverified. |
| **CASE-0018** | missing_data | Ananya Deshmukh | Missing | ₹10,113 | 779 | 0 | ₹8,825 | N/A | `REVIEW` | POL-DOC-001 | Income documentation missing / unverifiable. |
| **CASE-0208** | missing_data | Ananya Rao | Missing | ₹14,868 | 779 | 0 | ₹11,859 | N/A | `REVIEW` | POL-DOC-001 | Income documentation missing / unverifiable. |
| **CASE-0012** | missing_data | Aditi Chatterjee | Missing | ₹5,804 | 743 | 0 | ₹11,583 | N/A | `REVIEW` | POL-DOC-001 | Income documentation missing / unverifiable. |
| **CASE-0126** | missing_data | Kavita Gupta | Missing | ₹9,404 | 746 | 0 | ₹11,859 | N/A | `REVIEW` | POL-DOC-001 | Income documentation missing / unverifiable. |
| **CASE-0006** | conflicting_documents | Pooja Nair | ₹73,821 | ₹9,254 | 765 | 0 | ₹17,899 | 36.8% | `REVIEW` | POL-DOC-002 | Discrepancy between declared payslip and bank credit. |
| **CASE-0003** | conflicting_documents | Riya Reddy | ₹91,368 | ₹10,599 | 768 | 0 | ₹15,440 | 28.5% | `REVIEW` | POL-DOC-002 | Discrepancy between declared payslip and bank credit. |
| **CASE-0052** | conflicting_documents | Suresh Banerjee | ₹82,103 | ₹12,433 | 731 | 0 | ₹12,062 | 29.8% | `REVIEW` | POL-DOC-002 | Discrepancy between declared payslip and bank credit. |
| **CASE-0085** | conflicting_documents | Tanvi Joshi | ₹68,152 | ₹5,869 | 754 | 0 | ₹15,145 | 30.8% | `REVIEW` | POL-DOC-002 | Discrepancy between declared payslip and bank credit. |
| **CASE-0104** | conflicting_documents | Suresh Verma | ₹58,230 | ₹12,244 | 774 | 0 | ₹13,424 | 44.1% | `REVIEW` | POL-DOC-002 | Discrepancy between declared payslip and bank credit. |
| **CASE-0157** | clear_approve | Varun Kumar | ₹132,104 | ₹34,338 | 760 | 0 | ₹14,341 | 36.9% | `APPROVE` | POL-BUR-001, POL-FOIR-001 | Prime salaried profile, FOIR < 40%, clean banking. |
| **CASE-0182** | clear_approve | Riya Chatterjee | ₹163,452 | ₹1,640 | 829 | 0 | ₹7,998 | 5.9% | `APPROVE` | POL-BUR-001, POL-FOIR-001 | Prime salaried profile, FOIR < 40%, clean banking. |
| **CASE-0007** | clear_approve | Divya Verma | ₹97,740 | ₹10,739 | 759 | 0 | ₹25,572 | 37.1% | `APPROVE` | POL-BUR-001, POL-FOIR-001 | Prime salaried profile, FOIR < 40%, clean banking. |
| **CASE-0165** | clear_approve | Sneha Sharma | ₹106,266 | ₹7,496 | 822 | 0 | ₹6,343 | 13.0% | `APPROVE` | POL-BUR-001, POL-FOIR-001 | Prime salaried profile, FOIR < 40%, clean banking. |
| **CASE-0036** | clear_approve | Amit Banerjee | ₹90,095 | ₹0 | 778 | 0 | ₹39,610 | 44.0% | `APPROVE` | POL-BUR-001, POL-FOIR-001 | Prime salaried profile, FOIR < 40%, clean banking. |
| **CASE-0228** | review | Deepak Sharma | ₹117,091 | ₹39,251 | 791 | 0 | ₹22,374 | 52.6% | `DECLINE` | POL-DISC-001, POL-FOIR-001 | Review: FOIR exceeds 50% ceiling but strong compensating factors present (POL-DISC-001). |
| **CASE-0211** | review | Varun Sharma | ₹68,681 | ₹3,584 | 697 | 0 | ₹10,755 | 20.9% | `REVIEW` | POL-BUR-001 | Review: CIBIL score in 680-699 review band (POL-BUR-001). |
| **CASE-0216** | review | Kavita Reddy | ₹110,008 | ₹1,675 | 781 | 0 | ₹28,342 | 27.3% | `REVIEW` | POL-LIM-001 | Review: requested loan exceeds 10x monthly income per POL-LIM-001; FOIR remains within acceptable ceiling. |
| **CASE-0178** | review | Tanvi Mehta | ₹98,527 | ₹3,735 | 684 | 0 | ₹11,015 | 15.0% | `REVIEW` | POL-BUR-001 | Review: CIBIL score in 680-699 review band (POL-BUR-001). |
| **CASE-0136** | review | Ishaan Mehta | ₹80,269 | ₹39 | 691 | 0 | ₹20,308 | 25.4% | `REVIEW` | POL-BUR-001 | Review: CIBIL score in 680-699 review band (POL-BUR-001). |
| **CASE-0062** | clear_decline | Deepak Sharma | ₹13,440 | ₹2,912 | 736 | 0 | ₹4,825 | 57.6% | `DECLINE` | POL-EMP-003, POL-FOIR-001 | Declined: net monthly income below ₹20,000 floor for salaried applicants (POL-EMP-003). |
| **CASE-0114** | clear_decline | Divya Banerjee | ₹78,044 | ₹17,668 | 717 | 7 | ₹22,677 | 51.7% | `DECLINE` | POL-BANK-001, POL-FOIR-001 | Declined due to excessive mandate bounces (>4). |
| **CASE-0151** | clear_decline | Ishaan Sharma | ₹79,437 | ₹16,173 | 739 | 0 | ₹147,161 | 205.6% | `DECLINE` | POL-BANK-002, POL-FOIR-003, POL-LIM-002, POL-LIM-005 | Declined due to loan amount exceeding ₹2,000,000 limit. |
| **CASE-0066** | clear_decline | Sanjay Joshi | ₹91,640 | ₹12,527 | 733 | 0 | ₹80,889 | 101.9% | `DECLINE` | POL-BANK-002, POL-FOIR-003, POL-LIM-002, POL-LIM-005 | Declined due to loan amount exceeding ₹2,000,000 limit. |
| **CASE-0222** | clear_decline | Suresh Nair | ₹52,905 | ₹7,556 | 716 | 0 | ₹19,620 | 51.4% | `DECLINE` | POL-FOIR-002, POL-LIM-001 | Declined: FOIR exceeds 45% ceiling for self-employed without compensating factors (POL-FOIR-002). |

---

## Detailed Case Breakdown

### 1. Case `CASE-0077` (BOUNDARY)

- **Applicant**: Ananya Reddy
- **Requested Loan**: ₹380,000 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Boundary case: CIBIL score is exactly 700 (minimum acceptable prime score).

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — WIPRO TECHNOLOGIES
======================================================================
Employee Name    : Ananya Reddy
Designation      : Senior Engineer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : INR 60,000         Provident Fund (EPF) : INR 9,000
House Rent Allow : INR 36,000         Professional Tax (PT): INR 3,000
Special Allowance: INR 24,000         Income Tax (TDS)     : INR 8,000
----------------------------------------------------------------------
GROSS EARNINGS   : INR 1,20,000
NET TAKE-HOME PAY: INR 1,00,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
KOTAK MAHINDRA BANK — STATEMENT OF ACCOUNT
Account Holder: Ananya Reddy | A/C No: 123098129012 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): INR 26,160
Recurring Monthly Salary Credits: INR 1,00,000 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Consumer Durable EMI]: INR 3,075/month
  - Auto-Debit [Two-Wheeler Loan]: INR 2,920/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] bureau_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Ananya Reddy | PAN: NHAPR6313J
CIBIL Score: 700 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 2. Case `CASE-0005` (BOUNDARY)

- **Applicant**: Amit Kumar
- **Requested Loan**: ₹530,000 over 48 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Boundary case: exactly 2 bounces (upper limit of acceptable banking conduct).

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — MAHINDRA & MAHINDRA LTD
======================================================================
Employee Name    : Amit Kumar
Designation      : Senior Engineer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹52,800            Provident Fund (EPF) : ₹7,920
House Rent Allow : ₹31,680            Professional Tax (PT): ₹2,640
Special Allowance: ₹21,120            Income Tax (TDS)     : ₹7,040
----------------------------------------------------------------------
GROSS EARNINGS   : ₹1,05,600
NET TAKE-HOME PAY: ₹88,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
ICICI BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Amit Kumar | A/C No: 123098129012 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹25,232
  - 31-May-2026 Closing Balance: ₹31,732
  - 30-Jun-2026 Closing Balance: ₹27,732
  - 31-Jul-2026 Closing Balance: ₹34,232
  - 31-Aug-2026 Closing Balance: ₹23,232
  - 30-Sep-2026 Closing Balance: ₹33,232
Recurring Monthly Salary Credits: ₹88,000 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Consumer Durable EMI]: ₹2,701/month
  - Auto-Debit [Two-Wheeler Loan]: ₹3,177/month
Returned Debit / Mandate Dishonour Log:
  - [14-May-2026] CHQ RETURN (INWARD) — REASON: INSUFFICIENT FUNDS (CHQ-104928)
  - [08-Jun-2026] ECS MANDATE RETURN — REASON: BALANCE INSUFFICIENT (UMRN-81920)
```

**[KYC_ID] bureau_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Amit Kumar | PAN: JAFPK9967E
CIBIL Score: 791 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 3. Case `CASE-0129` (BOUNDARY)

- **Applicant**: Amit Verma
- **Requested Loan**: ₹300,000 over 24 months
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
Employee Name    : Amit Verma
Designation      : Senior Engineer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹54,000.00         Provident Fund (EPF) : ₹8,100.00
House Rent Allow : ₹32,400.00         Professional Tax (PT): ₹2,700.00
Special Allowance: ₹21,600.00         Income Tax (TDS)     : ₹7,200.00
----------------------------------------------------------------------
GROSS EARNINGS   : ₹1,08,000.00
NET TAKE-HOME PAY: ₹90,000.00
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
ICICI BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Amit Verma | A/C No: 123098129012 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹28,950.00
Recurring Monthly Salary Credits: ₹90,000.00 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Education Loan]: ₹2,836.00/month
  - Auto-Debit [Personal Loan EMI]: ₹2,492.00/month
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
Subject: Amit Verma | PAN: GDRPV8322W
CIBIL Score: 775 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 4. Case `CASE-0109` (BOUNDARY)

- **Applicant**: Suresh Kumar
- **Requested Loan**: ₹320,000 over 24 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Boundary case: CIBIL score is 679 (just below 680 review floor, triggering decline).

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — WIPRO TECHNOLOGIES
======================================================================
Employee Name    : Suresh Kumar
Designation      : Senior Engineer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : Rs. 74,400         Provident Fund (EPF) : Rs. 11,160
House Rent Allow : Rs. 44,640         Professional Tax (PT): Rs. 3,720
Special Allowance: Rs. 29,760         Income Tax (TDS)     : Rs. 9,920
----------------------------------------------------------------------
GROSS EARNINGS   : Rs. 1,48,800
NET TAKE-HOME PAY: Rs. 1,24,000
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
AXIS BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Suresh Kumar | A/C No: 123098129012 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: Rs. 26,880
  - 31-May-2026 Closing Balance: Rs. 33,380
  - 30-Jun-2026 Closing Balance: Rs. 29,380
  - 31-Jul-2026 Closing Balance: Rs. 35,880
  - 31-Aug-2026 Closing Balance: Rs. 24,880
  - 30-Sep-2026 Closing Balance: Rs. 34,880
Recurring Monthly Salary Credits: Rs. 1,24,000 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Education Loan]: Rs. 4,059/month
  - Auto-Debit [Auto Loan EMI]: Rs. 3,207/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] bureau_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Suresh Kumar | PAN: UVQPK6036C
CIBIL Score: 679 (Rating: Poor)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 5. Case `CASE-0106` (BOUNDARY)

- **Applicant**: Divya Iyer
- **Requested Loan**: ₹520,000 over 36 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Boundary case: exactly 2 bounces (upper limit of acceptable banking conduct).

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — RELIANCE RETAIL LTD
======================================================================
Employee Name    : Divya Iyer
Designation      : Senior Engineer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹63,600.00         Provident Fund (EPF) : ₹9,540.00
House Rent Allow : ₹38,160.00         Professional Tax (PT): ₹3,180.00
Special Allowance: ₹25,440.00         Income Tax (TDS)     : ₹8,480.00
----------------------------------------------------------------------
GROSS EARNINGS   : ₹1,27,200.00
NET TAKE-HOME PAY: ₹1,06,000.00
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
STATE BANK OF INDIA — STATEMENT OF ACCOUNT
Account Holder: Divya Iyer | A/C No: 123098129012 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹35,798.00
Recurring Monthly Salary Credits: ₹1,06,000.00 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Gold Loan EMI]: ₹2,222.00/month
  - Auto-Debit [Education Loan]: ₹2,222.00/month
Returned Debit / Mandate Dishonour Log:
  - [14-May-2026] CHQ RETURN (INWARD) — REASON: INSUFFICIENT FUNDS (CHQ-104928)
  - [08-Jun-2026] ECS MANDATE RETURN — REASON: BALANCE INSUFFICIENT (UMRN-81920)
```

**[KYC_ID] bureau_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Divya Iyer | PAN: VJRPI5801H
CIBIL Score: 780 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 6. Case `CASE-0041` (MISSING_DATA)

- **Applicant**: Tanvi Nair
- **Requested Loan**: ₹250,000 over 36 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-DOC-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Bank statement missing / unverified.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — BHARTI AIRTEL LIMITED
======================================================================
Employee Name    : Tanvi Nair
Designation      : Officer
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : INR 58,324         Provident Fund (EPF) : INR 10,498
House Rent Allow : INR 34,994         Professional Tax (PT): INR 3,500
Special Allowance: INR 23,330         Income Tax (TDS)     : INR 9,332
----------------------------------------------------------------------
GROSS EARNINGS   : INR 1,16,648
NET TAKE-HOME PAY: INR 93,318
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Tanvi Nair | PAN: CMHPN3069H
CIBIL Score: 745 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 7. Case `CASE-0018` (MISSING_DATA)

- **Applicant**: Ananya Deshmukh
- **Requested Loan**: ₹320,000 over 48 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-DOC-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Income documentation missing / unverifiable.

#### Attached Synthetic Documents
**[BANK_STATEMENT] statement.pdf**
```text
ICICI BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Ananya Deshmukh | A/C No: 1234567890 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: Rs. 13,650
  - 31-May-2026 Closing Balance: Rs. 20,150
  - 30-Jun-2026 Closing Balance: Rs. 16,150
  - 31-Jul-2026 Closing Balance: Rs. 22,650
  - 31-Aug-2026 Closing Balance: Rs. 11,650
  - 30-Sep-2026 Closing Balance: Rs. 21,650
Salary Credits: No recurring corporate salary credits observed
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Gold Loan EMI]: Rs. 5,681/month
  - Auto-Debit [Auto Loan EMI]: Rs. 4,432/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Ananya Deshmukh | PAN: TKZPD2917D
CIBIL Score: 779 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 8. Case `CASE-0208` (MISSING_DATA)

- **Applicant**: Ananya Rao
- **Requested Loan**: ₹430,000 over 48 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-DOC-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Income documentation missing / unverifiable.

#### Attached Synthetic Documents
**[BANK_STATEMENT] statement.pdf**
```text
HDFC BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Ananya Rao | A/C No: 1234567890 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹23,718
Salary Credits: No recurring corporate salary credits observed
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Auto Loan EMI]: ₹7,860/month
  - Auto-Debit [Personal Loan EMI]: ₹7,008/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Ananya Rao | PAN: RAVPR3793P
CIBIL Score: 779 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 9. Case `CASE-0012` (MISSING_DATA)

- **Applicant**: Aditi Chatterjee
- **Requested Loan**: ₹420,000 over 48 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-DOC-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Income documentation missing / unverifiable.

#### Attached Synthetic Documents
**[BANK_STATEMENT] statement.pdf**
```text
KOTAK MAHINDRA BANK — STATEMENT OF ACCOUNT
Account Holder: Aditi Chatterjee | A/C No: 1234567890 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: INR 19,166
  - 31-May-2026 Closing Balance: INR 25,666
  - 30-Jun-2026 Closing Balance: INR 21,666
  - 31-Jul-2026 Closing Balance: INR 28,166
  - 31-Aug-2026 Closing Balance: INR 17,166
  - 30-Sep-2026 Closing Balance: INR 27,166
Salary Credits: No recurring corporate salary credits observed
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Auto Loan EMI]: INR 3,183/month
  - Auto-Debit [Two-Wheeler Loan]: INR 2,621/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Aditi Chatterjee | PAN: YEAPC1106N
CIBIL Score: 743 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 10. Case `CASE-0126` (MISSING_DATA)

- **Applicant**: Kavita Gupta
- **Requested Loan**: ₹430,000 over 48 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-DOC-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Income documentation missing / unverifiable.

#### Attached Synthetic Documents
**[BANK_STATEMENT] statement.pdf**
```text
STATE BANK OF INDIA — STATEMENT OF ACCOUNT
Account Holder: Kavita Gupta | A/C No: 1234567890 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: INR 19,718
  - 31-May-2026 Closing Balance: INR 26,218
  - 30-Jun-2026 Closing Balance: INR 22,218
  - 31-Jul-2026 Closing Balance: INR 28,718
  - 31-Aug-2026 Closing Balance: INR 17,718
  - 30-Sep-2026 Closing Balance: INR 27,718
Salary Credits: No recurring corporate salary credits observed
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Two-Wheeler Loan]: INR 4,640/month
  - Auto-Debit [Gold Loan EMI]: INR 4,764/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Kavita Gupta | PAN: TRVPG2065V
CIBIL Score: 746 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 11. Case `CASE-0006` (CONFLICTING_DOCUMENTS)

- **Applicant**: Pooja Nair
- **Requested Loan**: ₹520,000 over 36 months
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
Employee Name    : Pooja Nair
Designation      : Lead
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : INR 60,292         Provident Fund (EPF) : INR 10,853
House Rent Allow : INR 36,175         Professional Tax (PT): INR 3,617
Special Allowance: INR 24,117         Income Tax (TDS)     : INR 9,647
----------------------------------------------------------------------
GROSS EARNINGS   : INR 1,20,584
NET TAKE-HOME PAY: INR 96,467
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement_actual.pdf**
```text
KOTAK MAHINDRA BANK — STATEMENT OF ACCOUNT
Account Holder: Pooja Nair | A/C No: 901290312019 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): INR 44,748
Recurring Monthly Salary Credits: INR 73,821 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Education Loan]: INR 5,545/month
  - Auto-Debit [Gold Loan EMI]: INR 3,709/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Pooja Nair | PAN: KFFPN0595C
CIBIL Score: 765 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 12. Case `CASE-0003` (CONFLICTING_DOCUMENTS)

- **Applicant**: Riya Reddy
- **Requested Loan**: ₹320,000 over 24 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-DOC-002, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Discrepancy between declared payslip and bank credit.

#### Attached Synthetic Documents
**[PAYSLIP] payslip_declared.pdf**
```text
======================================================================
                    SALARY SLIP — LARSEN & TOUBRO INFOTECH
======================================================================
Employee Name    : Riya Reddy
Designation      : Lead
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹82076             Provident Fund (EPF) : ₹14774
House Rent Allow : ₹49245             Professional Tax (PT): ₹4924
Special Allowance: ₹32830             Income Tax (TDS)     : ₹13132
----------------------------------------------------------------------
GROSS EARNINGS   : ₹164151
NET TAKE-HOME PAY: ₹131321
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement_actual.pdf**
```text
AXIS BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Riya Reddy | A/C No: 901290312019 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹34600
  - 31-May-2026 Closing Balance: ₹41100
  - 30-Jun-2026 Closing Balance: ₹37100
  - 31-Jul-2026 Closing Balance: ₹43600
  - 31-Aug-2026 Closing Balance: ₹32600
  - 30-Sep-2026 Closing Balance: ₹42600
Recurring Monthly Salary Credits: ₹91368 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Consumer Durable EMI]: ₹4909/month
  - Auto-Debit [Two-Wheeler Loan]: ₹5690/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Riya Reddy | PAN: DJJPR6295B
CIBIL Score: 768 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 13. Case `CASE-0052` (CONFLICTING_DOCUMENTS)

- **Applicant**: Suresh Banerjee
- **Requested Loan**: ₹250,000 over 24 months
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
Employee Name    : Suresh Banerjee
Designation      : Lead
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : Rs. 65,727         Provident Fund (EPF) : Rs. 11,831
House Rent Allow : Rs. 39,436         Professional Tax (PT): Rs. 3,944
Special Allowance: Rs. 26,291         Income Tax (TDS)     : Rs. 10,516
----------------------------------------------------------------------
GROSS EARNINGS   : Rs. 1,31,454
NET TAKE-HOME PAY: Rs. 1,05,163
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement_actual.pdf**
```text
ICICI BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Suresh Banerjee | A/C No: 901290312019 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): Rs. 30,155
Recurring Monthly Salary Credits: Rs. 82,103 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Education Loan]: Rs. 7,241/month
  - Auto-Debit [Two-Wheeler Loan]: Rs. 5,192/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Suresh Banerjee | PAN: DVLPB7179Y
CIBIL Score: 731 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 14. Case `CASE-0085` (CONFLICTING_DOCUMENTS)

- **Applicant**: Tanvi Joshi
- **Requested Loan**: ₹440,000 over 36 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-DOC-002, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Discrepancy between declared payslip and bank credit.

#### Attached Synthetic Documents
**[PAYSLIP] payslip_declared.pdf**
```text
======================================================================
                    SALARY SLIP — WIPRO TECHNOLOGIES
======================================================================
Employee Name    : Tanvi Joshi
Designation      : Lead
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : Rs. 59,518         Provident Fund (EPF) : Rs. 10,713
House Rent Allow : Rs. 35,711         Professional Tax (PT): Rs. 3,571
Special Allowance: Rs. 23,807         Income Tax (TDS)     : Rs. 9,523
----------------------------------------------------------------------
GROSS EARNINGS   : Rs. 1,19,036
NET TAKE-HOME PAY: Rs. 95,229
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement_actual.pdf**
```text
HDFC BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Tanvi Joshi | A/C No: 901290312019 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: Rs. 33,862
  - 31-May-2026 Closing Balance: Rs. 40,362
  - 30-Jun-2026 Closing Balance: Rs. 36,362
  - 31-Jul-2026 Closing Balance: Rs. 42,862
  - 31-Aug-2026 Closing Balance: Rs. 31,862
  - 30-Sep-2026 Closing Balance: Rs. 41,862
Recurring Monthly Salary Credits: Rs. 68,152 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Consumer Durable EMI]: Rs. 2,700/month
  - Auto-Debit [Auto Loan EMI]: Rs. 3,169/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Tanvi Joshi | PAN: QZSPJ6395J
CIBIL Score: 754 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 15. Case `CASE-0104` (CONFLICTING_DOCUMENTS)

- **Applicant**: Suresh Verma
- **Requested Loan**: ₹390,000 over 36 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-DOC-002, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Discrepancy between declared payslip and bank credit.

#### Attached Synthetic Documents
**[PAYSLIP] payslip_declared.pdf**
```text
======================================================================
                    SALARY SLIP — BHARTI AIRTEL LIMITED
======================================================================
Employee Name    : Suresh Verma
Designation      : Lead
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : Rs. 45,400         Provident Fund (EPF) : Rs. 8,172
House Rent Allow : Rs. 27,240         Professional Tax (PT): Rs. 2,724
Special Allowance: Rs. 18,160         Income Tax (TDS)     : Rs. 7,264
----------------------------------------------------------------------
GROSS EARNINGS   : Rs. 90,800
NET TAKE-HOME PAY: Rs. 72,640
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement_actual.pdf**
```text
KOTAK MAHINDRA BANK — STATEMENT OF ACCOUNT
Account Holder: Suresh Verma | A/C No: 901290312019 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: Rs. 29,560
  - 31-May-2026 Closing Balance: Rs. 36,060
  - 30-Jun-2026 Closing Balance: Rs. 32,060
  - 31-Jul-2026 Closing Balance: Rs. 38,560
  - 31-Aug-2026 Closing Balance: Rs. 27,560
  - 30-Sep-2026 Closing Balance: Rs. 37,560
Recurring Monthly Salary Credits: Rs. 58,230 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Personal Loan EMI]: Rs. 6,357/month
  - Auto-Debit [Gold Loan EMI]: Rs. 5,887/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Suresh Verma | PAN: LVBPV9537T
CIBIL Score: 774 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 16. Case `CASE-0157` (CLEAR_APPROVE)

- **Applicant**: Varun Kumar
- **Requested Loan**: ₹520,000 over 48 months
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
Employee Name    : Varun Kumar
Designation      : Manager
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹82,565            Provident Fund (EPF) : ₹14,862
House Rent Allow : ₹49,539            Professional Tax (PT): ₹4,954
Special Allowance: ₹33,026            Income Tax (TDS)     : ₹13,210
----------------------------------------------------------------------
GROSS EARNINGS   : ₹1,65,130
NET TAKE-HOME PAY: ₹1,32,104
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] salary_account_statement.pdf**
```text
HDFC BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Varun Kumar | A/C No: 918239019283 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹50,618
  - 31-May-2026 Closing Balance: ₹57,118
  - 30-Jun-2026 Closing Balance: ₹53,118
  - 31-Jul-2026 Closing Balance: ₹59,618
  - 31-Aug-2026 Closing Balance: ₹48,618
  - 30-Sep-2026 Closing Balance: ₹58,618
Recurring Monthly Salary Credits: ₹1,32,104 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Gold Loan EMI]: ₹16,593/month
  - Auto-Debit [Personal Loan EMI]: ₹17,745/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil_credit_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Varun Kumar | PAN: TLCPK0386Y
CIBIL Score: 760 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 17. Case `CASE-0182` (CLEAR_APPROVE)

- **Applicant**: Riya Chatterjee
- **Requested Loan**: ₹290,000 over 48 months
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
Employee Name    : Riya Chatterjee
Designation      : Manager
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : Rs. 1,02,158       Provident Fund (EPF) : Rs. 18,388
House Rent Allow : Rs. 61,294         Professional Tax (PT): Rs. 6,130
Special Allowance: Rs. 40,863         Income Tax (TDS)     : Rs. 16,345
----------------------------------------------------------------------
GROSS EARNINGS   : Rs. 2,04,315
NET TAKE-HOME PAY: Rs. 1,63,452
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] salary_account_statement.pdf**
```text
KOTAK MAHINDRA BANK — STATEMENT OF ACCOUNT
Account Holder: Riya Chatterjee | A/C No: 918239019283 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: Rs. 30,392
  - 31-May-2026 Closing Balance: Rs. 36,892
  - 30-Jun-2026 Closing Balance: Rs. 32,892
  - 31-Jul-2026 Closing Balance: Rs. 39,392
  - 31-Aug-2026 Closing Balance: Rs. 28,392
  - 30-Sep-2026 Closing Balance: Rs. 38,392
Recurring Monthly Salary Credits: Rs. 1,63,452 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Personal Loan EMI]: Rs. 820/month
  - Auto-Debit [Education Loan]: Rs. 820/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil_credit_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Riya Chatterjee | PAN: VJUPC0546X
CIBIL Score: 829 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 18. Case `CASE-0007` (CLEAR_APPROVE)

- **Applicant**: Divya Verma
- **Requested Loan**: ₹530,000 over 24 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Prime salaried profile, FOIR < 40%, clean banking.

#### Attached Synthetic Documents
**[PAYSLIP] salary_slip_latest.pdf**
```text
======================================================================
                    SALARY SLIP — HCL TECHNOLOGIES
======================================================================
Employee Name    : Divya Verma
Designation      : Manager
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : Rs. 61,088         Provident Fund (EPF) : Rs. 10,996
House Rent Allow : Rs. 36,652         Professional Tax (PT): Rs. 3,665
Special Allowance: Rs. 24,435         Income Tax (TDS)     : Rs. 9,774
----------------------------------------------------------------------
GROSS EARNINGS   : Rs. 1,22,175
NET TAKE-HOME PAY: Rs. 97,740
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] salary_account_statement.pdf**
```text
HDFC BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Divya Verma | A/C No: 918239019283 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: Rs. 70,362
  - 31-May-2026 Closing Balance: Rs. 76,862
  - 30-Jun-2026 Closing Balance: Rs. 72,862
  - 31-Jul-2026 Closing Balance: Rs. 79,362
  - 31-Aug-2026 Closing Balance: Rs. 68,362
  - 30-Sep-2026 Closing Balance: Rs. 78,362
Recurring Monthly Salary Credits: Rs. 97,740 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Gold Loan EMI]: Rs. 5,580/month
  - Auto-Debit [Consumer Durable EMI]: Rs. 5,159/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil_credit_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Divya Verma | PAN: NCNPV9378E
CIBIL Score: 759 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 19. Case `CASE-0165` (CLEAR_APPROVE)

- **Applicant**: Sneha Sharma
- **Requested Loan**: ₹230,000 over 48 months
- **Strictest Recommendation**: `APPROVE`
- **Acceptable Recommendations**: `APPROVE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Prime salaried profile, FOIR < 40%, clean banking.

#### Attached Synthetic Documents
**[PAYSLIP] salary_slip_latest.pdf**
```text
======================================================================
                    SALARY SLIP — HCL TECHNOLOGIES
======================================================================
Employee Name    : Sneha Sharma
Designation      : Manager
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹66416             Provident Fund (EPF) : ₹11955
House Rent Allow : ₹39850             Professional Tax (PT): ₹3985
Special Allowance: ₹26566             Income Tax (TDS)     : ₹10626
----------------------------------------------------------------------
GROSS EARNINGS   : ₹132832
NET TAKE-HOME PAY: ₹106266
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] salary_account_statement.pdf**
```text
ICICI BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Sneha Sharma | A/C No: 918239019283 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹15828
  - 31-May-2026 Closing Balance: ₹22328
  - 30-Jun-2026 Closing Balance: ₹18328
  - 31-Jul-2026 Closing Balance: ₹24828
  - 31-Aug-2026 Closing Balance: ₹13828
  - 30-Sep-2026 Closing Balance: ₹23828
Recurring Monthly Salary Credits: ₹106266 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Consumer Durable EMI]: ₹4236/month
  - Auto-Debit [Personal Loan EMI]: ₹3260/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil_credit_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Sneha Sharma | PAN: TBYPS2090A
CIBIL Score: 822 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 20. Case `CASE-0036` (CLEAR_APPROVE)

- **Applicant**: Amit Banerjee
- **Requested Loan**: ₹440,000 over 12 months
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
Employee Name    : Amit Banerjee
Designation      : Manager
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : Rs. 56,310         Provident Fund (EPF) : Rs. 10,136
House Rent Allow : Rs. 33,786         Professional Tax (PT): Rs. 3,378
Special Allowance: Rs. 22,524         Income Tax (TDS)     : Rs. 9,010
----------------------------------------------------------------------
GROSS EARNINGS   : Rs. 1,12,619
NET TAKE-HOME PAY: Rs. 90,095
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] salary_account_statement.pdf**
```text
STATE BANK OF INDIA — STATEMENT OF ACCOUNT
Account Holder: Amit Banerjee | A/C No: 918239019283 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): Rs. 1,91,960
Recurring Monthly Salary Credits: Rs. 90,095 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates: None (Zero ongoing auto-debits)
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil_credit_report.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Amit Banerjee | PAN: HTEPB1595J
CIBIL Score: 778 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 1 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 21. Case `CASE-0228` (REVIEW)

- **Applicant**: Deepak Sharma
- **Requested Loan**: ₹650,000 over 36 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `REVIEW, DECLINE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-DISC-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Review: FOIR exceeds 50% ceiling but strong compensating factors present (POL-DISC-001).

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — WIPRO TECHNOLOGIES
======================================================================
Employee Name    : Deepak Sharma
Designation      : Analyst
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹70254             Provident Fund (EPF) : ₹10538
House Rent Allow : ₹42153             Professional Tax (PT): ₹3513
Special Allowance: ₹28102             Income Tax (TDS)     : ₹9367
----------------------------------------------------------------------
GROSS EARNINGS   : ₹140509
NET TAKE-HOME PAY: ₹117091
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] statement.pdf**
```text
AXIS BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Deepak Sharma | A/C No: 981290312019 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹85855
  - 31-May-2026 Closing Balance: ₹92355
  - 30-Jun-2026 Closing Balance: ₹88355
  - 31-Jul-2026 Closing Balance: ₹94855
  - 31-Aug-2026 Closing Balance: ₹83855
  - 30-Sep-2026 Closing Balance: ₹93855
Recurring Monthly Salary Credits: ₹117091 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Consumer Durable EMI]: ₹18722/month
  - Auto-Debit [Personal Loan EMI]: ₹20529/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Deepak Sharma | PAN: QQRPS4840N
CIBIL Score: 791 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 22. Case `CASE-0211` (REVIEW)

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
  - 30-Apr-2026 Closing Balance: ₹17,510.00
  - 31-May-2026 Closing Balance: ₹24,010.00
  - 30-Jun-2026 Closing Balance: ₹20,010.00
  - 31-Jul-2026 Closing Balance: ₹26,510.00
  - 31-Aug-2026 Closing Balance: ₹15,510.00
  - 30-Sep-2026 Closing Balance: ₹25,510.00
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

### 23. Case `CASE-0216` (REVIEW)

- **Applicant**: Kavita Reddy
- **Requested Loan**: ₹1,204,600 over 60 months
- **Strictest Recommendation**: `REVIEW`
- **Acceptable Recommendations**: `REVIEW`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-LIM-001, POL-RATE-001`
- **Notes / Rationale**: Review: requested loan exceeds 10x monthly income per POL-LIM-001; FOIR remains within acceptable ceiling.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — MAHINDRA & MAHINDRA LTD
======================================================================
Employee Name    : Kavita Reddy
Designation      : Analyst
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹66005             Provident Fund (EPF) : ₹9901
House Rent Allow : ₹39603             Professional Tax (PT): ₹3300
Special Allowance: ₹26402             Income Tax (TDS)     : ₹8801
----------------------------------------------------------------------
GROSS EARNINGS   : ₹132010
NET TAKE-HOME PAY: ₹110008
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] statement.pdf**
```text
KOTAK MAHINDRA BANK — STATEMENT OF ACCOUNT
Account Holder: Kavita Reddy | A/C No: 981290312019 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹56684
Recurring Monthly Salary Credits: ₹110008 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Auto Loan EMI]: ₹837/month
  - Auto-Debit [Two-Wheeler Loan]: ₹838/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Kavita Reddy | PAN: XHCPR5300K
CIBIL Score: 781 (Rating: Excellent)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 24. Case `CASE-0178` (REVIEW)

- **Applicant**: Tanvi Mehta
- **Requested Loan**: ₹320,000 over 36 months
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
Employee Name    : Tanvi Mehta
Designation      : Analyst
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : INR 59,116         Provident Fund (EPF) : INR 8,867
House Rent Allow : INR 35,470         Professional Tax (PT): INR 2,956
Special Allowance: INR 23,646         Income Tax (TDS)     : INR 7,882
----------------------------------------------------------------------
GROSS EARNINGS   : INR 1,18,232
NET TAKE-HOME PAY: INR 98,527
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] statement.pdf**
```text
KOTAK MAHINDRA BANK — STATEMENT OF ACCOUNT
Account Holder: Tanvi Mehta | A/C No: 981290312019 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): INR 22,030
Recurring Monthly Salary Credits: INR 98,527 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Consumer Durable EMI]: INR 1,867/month
  - Auto-Debit [Two-Wheeler Loan]: INR 1,868/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Tanvi Mehta | PAN: MDSPM6366J
CIBIL Score: 684 (Rating: Fair)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 25. Case `CASE-0136` (REVIEW)

- **Applicant**: Ishaan Mehta
- **Requested Loan**: ₹590,000 over 36 months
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
Employee Name    : Ishaan Mehta
Designation      : Analyst
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹48,162            Provident Fund (EPF) : ₹7,224
House Rent Allow : ₹28,897            Professional Tax (PT): ₹2,408
Special Allowance: ₹19,265            Income Tax (TDS)     : ₹6,422
----------------------------------------------------------------------
GROSS EARNINGS   : ₹96,323
NET TAKE-HOME PAY: ₹80,269
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] statement.pdf**
```text
ICICI BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Ishaan Mehta | A/C No: 981290312019 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹40,616
Recurring Monthly Salary Credits: ₹80,269 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Auto Loan EMI]: ₹19/month
  - Auto-Debit [Consumer Durable EMI]: ₹20/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Ishaan Mehta | PAN: PHQPM4547G
CIBIL Score: 691 (Rating: Fair)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 26. Case `CASE-0062` (CLEAR_DECLINE)

- **Applicant**: Deepak Sharma
- **Requested Loan**: ₹100,000 over 24 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-EMP-003, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Declined: net monthly income below ₹20,000 floor for salaried applicants (POL-EMP-003).

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — RELIANCE RETAIL LTD
======================================================================
Employee Name    : Deepak Sharma
Designation      : Executive
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹8,064             Provident Fund (EPF) : ₹1,210
House Rent Allow : ₹4,838             Professional Tax (PT): ₹403
Special Allowance: ₹3,226             Income Tax (TDS)     : ₹1,075
----------------------------------------------------------------------
GROSS EARNINGS   : ₹16,128
NET TAKE-HOME PAY: ₹13,440
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
STATE BANK OF INDIA — STATEMENT OF ACCOUNT
Account Holder: Deepak Sharma | A/C No: 918239019283 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: ₹46,000
  - 31-May-2026 Closing Balance: ₹52,500
  - 30-Jun-2026 Closing Balance: ₹48,500
  - 31-Jul-2026 Closing Balance: ₹55,000
  - 31-Aug-2026 Closing Balance: ₹44,000
  - 30-Sep-2026 Closing Balance: ₹54,000
Recurring Monthly Salary Credits: ₹13,440 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Consumer Durable EMI]: ₹1,456/month
  - Auto-Debit [Gold Loan EMI]: ₹1,456/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Deepak Sharma | PAN: ZZDPS6846K
CIBIL Score: 736 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 27. Case `CASE-0114` (CLEAR_DECLINE)

- **Applicant**: Divya Banerjee
- **Requested Loan**: ₹470,000 over 24 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-RATE-001`
- **Notes / Rationale**: Declined due to excessive mandate bounces (>4).

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — LARSEN & TOUBRO INFOTECH
======================================================================
Employee Name    : Divya Banerjee
Designation      : Executive
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : ₹46826             Provident Fund (EPF) : ₹7024
House Rent Allow : ₹28096             Professional Tax (PT): ₹2341
Special Allowance: ₹18731             Income Tax (TDS)     : ₹6244
----------------------------------------------------------------------
GROSS EARNINGS   : ₹93653
NET TAKE-HOME PAY: ₹78044
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
AXIS BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Divya Banerjee | A/C No: 918239019283 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹50000
Recurring Monthly Salary Credits: ₹78044 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Gold Loan EMI]: ₹7453/month
  - Auto-Debit [Consumer Durable EMI]: ₹4442/month
  - Auto-Debit [Personal Loan EMI]: ₹5773/month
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
Subject: Divya Banerjee | PAN: TWGPB0269L
CIBIL Score: 717 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 3 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 28. Case `CASE-0151` (CLEAR_DECLINE)

- **Applicant**: Ishaan Sharma
- **Requested Loan**: ₹3,050,000 over 24 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-FOIR-003, POL-LIM-002, POL-LIM-005, POL-RATE-001`
- **Notes / Rationale**: Declined due to loan amount exceeding ₹2,000,000 limit.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — TATA CONSULTANCY SERVICES LTD
======================================================================
Employee Name    : Ishaan Sharma
Designation      : Executive
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : INR 47,662         Provident Fund (EPF) : INR 7,149
House Rent Allow : INR 28,597         Professional Tax (PT): INR 2,383
Special Allowance: INR 19,065         Income Tax (TDS)     : INR 6,355
----------------------------------------------------------------------
GROSS EARNINGS   : INR 95,324
NET TAKE-HOME PAY: INR 79,437
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
ICICI BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Ishaan Sharma | A/C No: 918239019283 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): INR 50,000
Recurring Monthly Salary Credits: INR 79,437 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Education Loan]: INR 8,917/month
  - Auto-Debit [Personal Loan EMI]: INR 7,256/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Ishaan Sharma | PAN: LLKPS2564Z
CIBIL Score: 739 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 29. Case `CASE-0066` (CLEAR_DECLINE)

- **Applicant**: Sanjay Joshi
- **Requested Loan**: ₹2,350,000 over 36 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-001, POL-FOIR-003, POL-LIM-002, POL-LIM-005, POL-RATE-001`
- **Notes / Rationale**: Declined due to loan amount exceeding ₹2,000,000 limit.

#### Attached Synthetic Documents
**[PAYSLIP] payslip.pdf**
```text
======================================================================
                    SALARY SLIP — HCL TECHNOLOGIES
======================================================================
Employee Name    : Sanjay Joshi
Designation      : Executive
Pay Period       : August 2026
Tenure           : 3 years (Confirmed, Full-time)
----------------------------------------------------------------------
EARNINGS                          DEDUCTIONS
Basic Salary     : Rs. 54,984         Provident Fund (EPF) : Rs. 8,248
House Rent Allow : Rs. 32,990         Professional Tax (PT): Rs. 2,749
Special Allowance: Rs. 21,994         Income Tax (TDS)     : Rs. 7,331
----------------------------------------------------------------------
GROSS EARNINGS   : Rs. 1,09,968
NET TAKE-HOME PAY: Rs. 91,640
Payment Mode     : Direct Electronic Bank Credit
======================================================================
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
HDFC BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Sanjay Joshi | A/C No: 918239019283 | Period: Apr - Sep 2026
Monthly Statement Closing Balances (Trailing 6 Months):
  - 30-Apr-2026 Closing Balance: Rs. 46,000
  - 31-May-2026 Closing Balance: Rs. 52,500
  - 30-Jun-2026 Closing Balance: Rs. 48,500
  - 31-Jul-2026 Closing Balance: Rs. 55,000
  - 31-Aug-2026 Closing Balance: Rs. 44,000
  - 30-Sep-2026 Closing Balance: Rs. 54,000
Recurring Monthly Salary Credits: Rs. 91,640 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Auto Loan EMI]: Rs. 7,409/month
  - Auto-Debit [Gold Loan EMI]: Rs. 5,118/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] bureau.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Sanjay Joshi | PAN: FPKPJ1537K
CIBIL Score: 733 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

### 30. Case `CASE-0222` (CLEAR_DECLINE)

- **Applicant**: Suresh Nair
- **Requested Loan**: ₹570,000 over 36 months
- **Strictest Recommendation**: `DECLINE`
- **Acceptable Recommendations**: `DECLINE`
- **Triggered Clause IDs**: `POL-BANK-001, POL-BANK-002, POL-BUR-001, POL-FOIR-002, POL-LIM-001, POL-RATE-001`
- **Notes / Rationale**: Declined: FOIR exceeds 45% ceiling for self-employed without compensating factors (POL-FOIR-002).

#### Attached Synthetic Documents
**[ITR] itr_v_acknowledgement.pdf**
```text
INDIAN INCOME TAX RETURN VERIFICATION FORM (ITR-V)
Assessment Year: 2026-27 | e-Filing Acknowledgement: 981240182910
Name of Assessee: Suresh Nair | PAN: AWBPN3373C
Filing Status: Verified electronically | Form: ITR-4 (Presumptive / Business)
Gross Total Income           : ₹8,25,318
Total Deductions (Chapter VI): ₹1,90,458
Net Taxable Income           : ₹6,34,860
Derived Monthly Net Income   : ₹52,905
Total Tax and Cess Paid      : ₹1,52,366
```

**[BANK_STATEMENT] bank_statement.pdf**
```text
ICICI BANK LTD — STATEMENT OF ACCOUNT
Account Holder: Suresh Nair | A/C No: 409182390192 | Period: Apr - Sep 2026
Average Monthly Balance (AMB): ₹29,430
Recurring Monthly Salary Credits: ₹52,905 (Direct NEFT/RTGS Corporate Payroll)
Active Monthly Loan Debits / Recurring Mandates:
  - Auto-Debit [Gold Loan EMI]: ₹4,512/month
  - Auto-Debit [Consumer Durable EMI]: ₹3,044/month
Returned Debit / Mandate Dishonour Log: 0 unpaid return items recorded. Conduct clean.
```

**[KYC_ID] cibil.pdf**
```text
TRANSUNION CIBIL CREDIT INFORMATION REPORT
Subject: Suresh Nair | PAN: AWBPN3373C
CIBIL Score: 716 (Rating: Good)
Scoring Model: CIBIL Score Version 3.0 (Scale: 300 - 900)
Active Accounts: 2 | Days Past Due (DPD) 12m: 000/000/000
Recent Enquiries (Trailing 90 Days): 1
Derogatory Records (Write-Off / Suit Filed): None
```

---

