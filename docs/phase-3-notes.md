# Phase 3 Notes — Policy Corpus, Oracle & Golden Dataset

## 1. What Was Built (In Plain English)

In this phase, we constructed the ground-truth benchmark foundation for evaluating CreditSense:

1. **Expanded Policy Corpus (`data/policy/unsecured_credit_policy.json`)**:
   - Expanded CreditSense's original 5-chunk policy into a comprehensive **50-clause unsecured personal loan policy**.
   - Preserves all original 5 rules byte-for-byte in spirit (50% FOIR cap, 700 CIBIL threshold, 2 bounces limit, ₹50,000–₹2,000,000 loan range, 12–60 months tenure).
   - Supplies missing operational constants necessary for deterministic calculation: a standard interest rate of **14.5% per annum** reducing balance, and the exact standard EMI formula:
     $$\text{EMI} = \frac{P \cdot r \cdot (1 + r)^n}{(1 + r)^n - 1}$$
   - Includes **9 realistic distractor clauses** (rules specific to Home Loans, Auto Loans, and Business Equipment Loans) to rigorously test whether the retrieval model can distinguish applicable personal loan rules from tempting irrelevant ones.
   - Seed script in TypeScript (`prisma/seed_expanded.ts` in CreditSense) to index this policy in PostgreSQL via pgvector when ready.
   - Documented rationale in [docs/adr/0002-expanded-policy-corpus.md](file:///Users/shobhit/Desktop/CreditBenchV1/docs/adr/0002-expanded-policy-corpus.md).

2. **Deterministic Oracle (`src/creditbench/oracle/`)**:
   - `calculator.py`: Pure mathematical calculations for monthly EMI and FOIR with rounding to nearest rupee.
   - `engine.py`: A pure, deterministic Python rule engine that accepts an application and extracted applicant profile, tests every policy clause, and outputs:
     - The exact calculated EMI and FOIR.
     - The list of triggered policy clause IDs.
     - A set of `acceptable_recommendations` (reflecting policy discretion, such as review allowances).
     - The `strictest_recommendation` (`APPROVE`, `REVIEW`, or `DECLINE`).

3. **Realistic Synthetic Document Templates (`src/creditbench/datasets/templates.py`)**:
   - Generates realistic Indian lending documents in plain text:
     - **Payslips**: Gross earnings, itemized statutory deductions (PF, professional tax, income tax), and net pay.
     - **Bank Statements**: Monthly recurring salary credits, itemized ongoing loan auto-debits, average monthly balance (AMB), and cheque/mandate return records.
     - **CIBIL Credit Reports**: Credit score, rating band, active loan count, and delinquency history (DPD).
     - **ITR-V Acknowledgements**: Presumptive income tax return acknowledgements for self-employed applicants.

4. **Stratified Golden Dataset Generator & Loader (`src/creditbench/datasets/`)**:
   - `generator.py`: Generates 250 distinct loan cases across 6 distinct evaluation strata with random seed reproducibility.
   - `loader.py`: Persists cases to JSONL (`data/golden/v1/cases.jsonl`), verifies SHA-256 integrity against `manifest.json`, and exports human-review sheets.
   - Generated a human review sample of 30 cases across all categories in [data/golden/v1/review_sample_30.md](file:///Users/shobhit/Desktop/CreditBenchV1/data/golden/v1/review_sample_30.md).

---

## 2. Dataset Distribution Table

The generated golden dataset v1 contains **250 cases** stratified across 6 categories:

| Category | Count | Primary Evaluation Focus | Typical Strictest Decision |
| :--- | :---: | :--- | :--- |
| **`clear_approve`** | 60 | Prime borrowers (high score, low FOIR, clean banking) | `APPROVE` (60) |
| **`clear_decline`** | 60 | Major disqualifications (poor CIBIL < 650, FOIR > 65%, > 4 bounces, amount > ₹2M) | `DECLINE` (60) |
| **`review`** | 50 | Discretionary scenarios (bureau 680–699, 3–4 bounces, AMB < EMI, loan > 10x income) | `REVIEW` (40), `DECLINE` (10) |
| **`boundary`** | 40 | Exact edge thresholds (FOIR exactly 50.0%, score exactly 700 or 680, exactly 2 bounces) | `APPROVE` (40) |
| **`missing_data`** | 20 | Incomplete documentation (missing bureau report, missing bank statement, unverified salary) | `REVIEW` (20) |
| **`conflicting_documents`** | 20 | Payslip states ₹110k net income but bank credits verify only ₹80k | `APPROVE` / `REVIEW` (20) |
| **Total** | **250** | | `APPROVE`: 109, `DECLINE`: 71, `REVIEW`: 70 |

---

## 3. How to Run and Verify

### A. Run Linting and Typechecks
```bash
make lint
make typecheck
```

### B. Run Exhaustive Unit Tests
```bash
make test
```

### C. Re-generate Golden Dataset & Manifest (if needed)
```bash
.venv/bin/python3 -c '
from pathlib import Path
from creditbench.datasets.generator import DatasetGenerator
from creditbench.datasets.loader import save_golden_dataset, export_review_sample

cases = DatasetGenerator(seed=42).generate_all()
save_golden_dataset(cases, Path("data/golden/v1"), version="v1", seed=42)
export_review_sample(cases, Path("data/golden/v1/review_sample_30.md"), sample_size=30, seed=42)
print("Regeneration complete.")
'
```

---

## 4. Concepts Explained Simply

- **Oracle**: A software component that acts as the source of absolute truth. Instead of asking an LLM "what should the decision be?", the oracle uses deterministic mathematical rules written in pure Python code to decide. This allows us to catch LLM hallucinations objectively.
- **Stratification**: Rather than generating random cases (where 90% might be straightforward approvals), stratification deliberately generates fixed quotas of difficult scenarios: boundary conditions, fraud/discrepancies, missing documents, and hard declines.
- **FOIR (Fixed Obligation to Income Ratio)**: The proportion of an applicant's monthly income that is committed to servicing loan EMIs.
  $$\text{FOIR} = \frac{\text{Existing Debt Service} + \text{Proposed Loan EMI}}{\text{Net Monthly Income}}$$
- **Reducing-Balance EMI**: Unlike flat-rate interest where interest is calculated on the entire initial principal throughout the loan, reducing-balance recalculates monthly interest on the remaining unpaid loan balance.

---

## 5. Known Limitations

1. **Synthetic Text Variability**: The text templates generate realistic variation in names, numbers, account numbers, and employers, but real-world bank statements and payslips have dozens of formatting layouts and optical artifacts. Future phases can introduce OCR-noisy or multi-format statement variations.
2. **Deterministic Pre-conditions**: The oracle expects structured extracted values. In end-to-end evaluation, CreditSense must extract these fields from raw document text, which is an expected point of failure.

---

## 6. Real Verification Output

```text
$ make lint
.venv/bin/ruff check src tests
All checks passed!

$ make typecheck
.venv/bin/mypy src tests
Success: no issues found in 25 source files

$ make test
.venv/bin/pytest --cov=src/creditbench --cov-report=term-missing tests
============================= test session starts ==============================
collected 35 items

tests/test_cli.py::test_cli_help PASSED                                  [  2%]
tests/test_cli.py::test_cli_ping_unreachable PASSED                      [  5%]
tests/test_cli.py::test_cli_ping_success PASSED                          [  8%]
tests/test_client.py::test_ping_success PASSED                           [ 11%]
tests/test_client.py::test_ping_failure PASSED                           [ 14%]
tests/test_client.py::test_get_policy_chunks PASSED                      [ 17%]
tests/test_client.py::test_get_policy_chunks_auth_error PASSED           [ 20%]
tests/test_client.py::test_run_pipeline_success_and_cache PASSED         [ 22%]
tests/test_client.py::test_run_pipeline_response_error PASSED            [ 25%]
tests/test_config.py::test_default_settings PASSED                       [ 28%]
tests/test_config.py::test_get_settings_singleton PASSED                 [ 31%]
tests/test_config.py::test_settings_env_override PASSED                  [ 34%]
tests/test_datasets.py::test_template_rendering PASSED                   [ 37%]
tests/test_datasets.py::test_generator_produces_stratified_cases PASSED  [ 40%]
tests/test_datasets.py::test_load_real_golden_dataset PASSED             [ 42%]
tests/test_datasets.py::test_dataset_hash_mismatch PASSED                [ 45%]
tests/test_models.py::test_application_data_camel_case PASSED            [ 48%]
tests/test_models.py::test_document_data_validation PASSED               [ 51%]
tests/test_models.py::test_pipeline_trace_validation PASSED              [ 54%]
tests/test_models.py::test_pipeline_input_serialization PASSED           [ 57%]
tests/test_oracle.py::test_emi_calculation PASSED                        [ 60%]
tests/test_oracle.py::test_emi_zero_or_negative PASSED                   [ 62%]
tests/test_oracle.py::test_foir_calculation PASSED                       [ 65%]
tests/test_oracle.py::test_foir_none_on_missing_income PASSED            [ 68%]
tests/test_oracle.py::test_clear_approval PASSED                         [ 71%]
tests/test_oracle.py::test_foir_boundary_salaried_pass PASSED            [ 74%]
tests/test_oracle.py::test_foir_boundary_with_compensating_factors PASSED [ 77%]
tests/test_oracle.py::test_foir_hard_cap_decline PASSED                  [ 80%]
tests/test_oracle.py::test_cibil_score_boundaries PASSED                 [ 82%]
tests/test_oracle.py::test_banking_conduct_bounces PASSED                [ 85%]
tests/test_oracle.py::test_loan_amount_and_tenure_limits PASSED          [ 88%]
tests/test_store.py::test_save_and_load_run PASSED                       [ 91%]
tests/test_store.py::test_load_nonexistent_run_raises_error PASSED       [ 94%]
tests/test_store.py::test_list_runs PASSED                               [ 97%]
tests/test_store.py::test_get_git_sha PASSED                             [100%]

================================ tests coverage ================================
TOTAL: 918 stmts, 62 miss, 93% coverage
============================== 35 passed in 0.74s ==============================
```
