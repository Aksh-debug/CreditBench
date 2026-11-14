# Phase 4 Notes — Deterministic Metrics & Baseline Run Harness

## 1. What Was Built (In Plain English)

In Phase 4, we built the core deterministic measurement engine for CreditBench:

1. **Deterministic Metrics Suite (`src/creditbench/metrics/`)**:
   - **`extraction.py`**: Compares model-extracted financial figures with gold ground-truth fields (`monthly_income`, `monthly_obligations`, `average_bank_balance`, `bounced_payments`, `employment_type`, `credit_score`). Includes a null-handling check (ensuring that missing data in documents is correctly identified as null and not hallucinated with fake figures) and configurable numeric tolerance.
   - **`retrieval.py`**: Evaluates policy chunk retrieval against ground-truth applicable policy clause IDs using standard information retrieval metrics:
     - **Recall@k**: Proportion of all applicable gold clauses that appeared in the top-$k$ retrieved chunks ($k=4$).
     - **Precision@k**: Proportion of the top-$k$ retrieved chunks that were actually relevant.
     - **Mean Reciprocal Rank (MRR)**: Evaluates ranking quality by taking the reciprocal rank ($1 / \text{rank}$) of the first relevant policy clause.
     - **Hit Rate**: Binary check indicating whether at least one applicable clause was retrieved in top-$k$.
   - **`decision.py`**: Evaluates loan recommendations (`APPROVE`, `REVIEW`, `DECLINE`):
     - **Acceptable Accuracy**: Did the model pick an acceptable recommendation under policy discretion?
     - **Strict Accuracy**: Did the model pick the single strictest recommendation?
     - **False Approval Rate**: Did the model recommend `APPROVE` on a case where approval is disqualified?
     - **False Decline Rate**: Did the model recommend `DECLINE` on a prime applicant where decline is not permissible?
     - **Confusion Matrix**: Full $3 \times 3$ matrix showing gold versus predicted outcomes.
   - **`citation.py`**: Checks finding citations:
     - **Grounded Citation Share**: Ensures policy references cited by the LLM exist in the retrieved context (detecting citation hallucination).
     - **Gold Citation Share**: Checks if cited clauses align with true ground-truth policy clauses.
   - **`arithmetic.py`**: A best-effort regex parser that extracts stated proposed EMI and stated FOIR percentages from LLM prose reasoning and verifies them against true reducing-balance calculations from the oracle.
   - **`attribution.py`**: Categorizes the root cause of failures via paired execution:
     - `EXTRACTION_ERROR`: Case failed end-to-end, but succeeded when supplied with the gold extracted profile (proves extraction was the root cause).
     - `ASSESSMENT_RETRIEVAL_ERROR`: Case failed in both runs (proves retrieval or assessment reasoning failed even with perfect inputs).
     - `NO_ERROR`: Case succeeded end-to-end.
   - **`stats.py`**: Implements non-parametric percentile bootstrap ($B=1000$ resamples) to compute exact 95% confidence intervals $[CI_{lower}, CI_{upper}]$ on all headline rates.

2. **Runner & Report Generator (`src/creditbench/runner/`)**:
   - **`evaluator.py`**: Orchestrates running golden cases against CreditSense with paired executions, error attribution, progress logging, and dataset-level aggregation.
   - **`reporter.py`**: Generates a structured Markdown report (`report.md`) with headline metrics, confusion matrix, error attribution breakdown, latency distributions ($p_{50}$, $p_{95}$), and token consumption.
   - **`store.py`**: Extended to persist the complete run record (`run.json`) and Markdown summary (`report.md`) into `runs/<run_id>/`.

3. **CLI Command (`creditbench run golden`)**:
   - Added command with options:
     - `--cases <int>`: Evaluate a subset of cases.
     - `--run-id <str>`: Run identifier (defaults to `v1-baseline`).
     - `--yes / -y`: Skip the interactive call confirmation prompt.
     - `--no-override`: Run in end-to-end mode only.
   - Calculates and prints estimated external API calls beforehand.

---

## 2. How to Run It

### A. Run Linting and Type Checking
```bash
make lint
make typecheck
```

### B. Run Unit Tests (51 Passed, 94% Coverage)
```bash
make test
```

### C. Run the Golden Evaluation Suite
```bash
# Smoke test on 2 cases
.venv/bin/creditbench run golden --cases 2 --yes

# Full evaluation run against CreditSense
.venv/bin/creditbench run golden --run-id v1-baseline --yes
```

---

## 3. Concepts Explained Simply

- **Null-Handling Accuracy**: When an applicant's bank statement has zero mandate bounces or an ITR is missing, does the extraction layer correctly return `None` (empty), or does it hallucinate a number (e.g. guessing 0 or 750)? Null-handling accuracy measures precision on missing data.
- **Error Attribution via Paired Overrides**: When an LLM rejects an applicant, was it because document extraction extracted wrong income figures, or because the underwriting prompt made a bad judgment? By running each case twice—once with raw documents, and once injecting the known-correct profile (`profileOverride`)—we mathematically isolate extraction bugs from underwriting bugs.
- **Percentile Bootstrap Confidence Intervals**: Rather than assuming metrics follow a normal bell curve, bootstrap resampling repeatedly draws 1,000 random samples with replacement from the test results to compute empirical 95% confidence bounds (`[low, high]`).

---

## 4. Known Limitations

- Running the full 250 cases in paired mode requires 500 pipeline executions. On live free-tier Groq and Cohere keys, rate-limiting and quota limits apply; CreditBench's on-disk cache (`.cache/sut_responses`) stores every response by input hash to prevent burning quota on repeated runs.

---

## 5. Verification Output

```text
$ make lint
.venv/bin/ruff check src tests
All checks passed!

$ make typecheck
.venv/bin/mypy src tests
Success: no issues found in 37 source files

$ make test
.venv/bin/pytest --cov=src/creditbench --cov-report=term-missing tests
============================= test session starts ==============================
collected 51 items

tests/test_cli.py::test_cli_help PASSED                                  [  1%]
tests/test_cli.py::test_cli_ping_unreachable PASSED                      [  3%]
tests/test_cli.py::test_cli_ping_success PASSED                          [  5%]
tests/test_cli.py::test_cli_run_golden_unreachable PASSED                [  7%]
tests/test_cli.py::test_cli_run_golden_success PASSED                    [  9%]
tests/test_client.py::test_ping_success PASSED                           [ 11%]
tests/test_client.py::test_ping_failure PASSED                           [ 13%]
tests/test_client.py::test_get_policy_chunks PASSED                      [ 15%]
tests/test_client.py::test_get_policy_chunks_auth_error PASSED           [ 17%]
tests/test_client.py::test_run_pipeline_success_and_cache PASSED         [ 19%]
tests/test_client.py::test_run_pipeline_response_error PASSED            [ 21%]
tests/test_config.py::test_default_settings PASSED                       [ 23%]
tests/test_config.py::test_get_settings_singleton PASSED                 [ 25%]
tests/test_config.py::test_settings_env_override PASSED                  [ 27%]
tests/test_datasets.py::test_template_rendering PASSED                   [ 29%]
tests/test_datasets.py::test_generator_produces_stratified_cases PASSED  [ 31%]
tests/test_datasets.py::test_load_real_golden_dataset PASSED             [ 33%]
tests/test_datasets.py::test_dataset_hash_mismatch PASSED                [ 35%]
tests/test_evaluator.py::test_suite_evaluator_execution PASSED           [ 37%]
tests/test_evaluator.py::test_markdown_report_generation PASSED          [ 39%]
tests/test_metrics.py::test_extraction_exact_match PASSED                [ 41%]
tests/test_metrics.py::test_extraction_numeric_tolerance_and_nulls PASSED [ 43%]
tests/test_metrics.py::test_retrieval_metrics PASSED                     [ 45%]
tests/test_metrics.py::test_retrieval_empty_gold PASSED                  [ 47%]
tests/test_metrics.py::test_decision_accuracy_and_false_rates PASSED     [ 49%]
tests/test_metrics.py::test_confusion_matrix PASSED                      [ 50%]
tests/test_metrics.py::test_citation_metrics PASSED                      [ 52%]
tests/test_metrics.py::test_citation_empty_findings PASSED               [ 54%]
tests/test_metrics.py::test_arithmetic_parsing PASSED                    [ 56%]
tests/test_metrics.py::test_arithmetic_parsing_mismatch_and_missing PASSED [ 58%]
tests/test_metrics.py::test_error_attribution PASSED                     [ 60%]
tests/test_metrics.py::test_bootstrap_confidence_interval PASSED         [ 62%]
tests/test_models.py::test_application_data_camel_case PASSED            [ 64%]
tests/test_models.py::test_document_data_validation PASSED               [ 65%]
tests/test_models.py::test_pipeline_trace_validation PASSED              [ 67%]
tests/test_models.py::test_pipeline_input_serialization PASSED           [ 69%]
tests/test_oracle.py::test_emi_calculation PASSED                        [ 71%]
tests/test_oracle.py::test_emi_zero_or_negative PASSED                   [ 73%]
tests/test_oracle.py::test_foir_calculation PASSED                       [ 75%]
tests/test_oracle.py::test_foir_none_on_missing_income PASSED            [ 77%]
tests/test_oracle.py::test_clear_approval PASSED                         [ 79%]
tests/test_oracle.py::test_foir_boundary_salaried_pass PASSED            [ 81%]
tests/test_oracle.py::test_foir_boundary_with_compensating_factors PASSED [ 83%]
tests/test_oracle.py::test_foir_hard_cap_decline PASSED                  [ 85%]
tests/test_oracle.py::test_cibil_score_boundaries PASSED                 [ 87%]
tests/test_oracle.py::test_banking_conduct_bounces PASSED                [ 89%]
tests/test_oracle.py::test_loan_amount_and_tenure_limits PASSED          [ 92%]
tests/test_store.py::test_save_and_load_run PASSED                       [ 94%]
tests/test_store.py::test_load_nonexistent_run_raises_error PASSED       [ 96%]
tests/test_store.py::test_list_runs PASSED                               [ 98%]
tests/test_store.py::test_get_git_sha PASSED                             [100%]

================================ tests coverage ================================
TOTAL: 1405 stmts, 81 miss, 94% coverage
============================== 51 passed in 0.91s ==============================
```
