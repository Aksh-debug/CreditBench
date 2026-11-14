# Phase 5 Notes — Judge, RAG Triad & Judge Calibration

## 1. What Was Built (In Plain English)

In Phase 5, we added subjective quality evaluation using an LLM-as-a-judge, completely free of black-box evaluation frameworks:

1. **Judge Infrastructure (`src/creditbench/judge/`)**:
   - **`JudgeClient` Protocol**: A clean abstract interface for structured evaluation (`evaluate_structured(prompt, response_model, temperature=0.0)`).
   - **`GeminiJudgeClient`**: Direct REST implementation calling Google Gemini (`gemini-2.5-flash` by default, or configurable) using native structured JSON schema enforcement (`responseMimeType="application/json"`).
   - **On-Disk Cache**: Caches every judge evaluation in `.cache/judge_responses/` keyed by SHA-256 of `(model + schema + prompt)`. Repeated runs on identical content incur zero API costs and zero token consumption.
   - **Retry with Exponential Backoff**: Uses `tenacity` to handle transient network timeouts or rate-limiting.
   - **`MockJudgeClient`**: Fully offline deterministic judge client for unit testing.

2. **Custom RAG Triad Metrics (`src/creditbench/judge/triad.py`)**:
   All three metrics implement a clean `Metric[InputT, OutputT]` protocol with zero framework dependencies:
   - **Context Relevance**: Evaluates whether each retrieved policy chunk is relevant to the applicant's specific loan request and credit profile. Returns individual chunk ratings and an aggregate relevance score $\in [0.0, 1.0]$.
   - **Claim-Level Groundedness**: Deconstructs the LLM's prose reasoning into discrete, atomic factual statements. Checks each claim against applicant documents and retrieved policy text to ensure zero hallucinations. Score equals $\frac{\text{supported claims}}{\text{total claims}}$.
   - **Answer Relevance**: Evaluates whether the reasoning narrative and underwriting recommendation directly, logically, and completely answer the applicant's loan request.
   - **`RAGTriadEvaluator`**: Bundles all three metrics and computes the overall RAG Triad composite score.

3. **Versioned Disk Prompts (`prompts/judge/v1/`)**:
   - `prompts/judge/v1/context_relevance.txt`
   - `prompts/judge/v1/groundedness.txt`
   - `prompts/judge/v1/answer_relevance.txt`
   Prompts are kept in plain text files rather than hardcoded in Python strings, allowing rapid iteration and version tracking.

4. **Human Calibration & Cohen's Kappa (`src/creditbench/judge/calibration.py`)**:
   - **Pure Cohen's Kappa Engine**:
     $$\kappa = \frac{p_o - p_e}{1 - p_e}$$
     Computes inter-annotator agreement between human labels and judge predictions, adjusting for chance agreement ($p_e$).
   - **Annotation Sheet Sampling (`creditbench judge sample`)**:
     Samples ~100 items (chunks, reasoning claims, and final recommendations) into a structured CSV labelling sheet (`data/calibration/labelling_sheet.csv`) for human review.
   - **Dev vs. Held-Out Evaluation (`creditbench judge calibrate`)**:
     Splits labelled data 50/50. Evaluates prompt improvements on the development half and validates unbiased agreement ($\kappa$ and confusion matrix) on the held-out test half.

5. **Judge Bias Probes (`src/creditbench/judge/probes.py`)**:
   - **Length Bias Probe**: Appends non-substantive, neutral administrative filler to the reasoning text and re-scores with the judge to measure score inflation or shift ($\Delta_{\text{length}}$).
   - **Chunk Order Bias Probe**: Reverses or shuffles the presentation order of retrieved policy chunks to measure score shift ($\Delta_{\text{order}}$) under identical information content.

---

## 2. How to Run It

### A. Run Quality Checks
```bash
make lint
make typecheck
make test
```

### B. Sample Items for Human Annotation
```bash
.venv/bin/creditbench judge sample --sample-size 100 --output data/calibration/labelling_sheet.csv
```

### C. Run Calibration on Labeled Sheet (Dev vs. Held-Out Halves)
```bash
.venv/bin/creditbench judge calibrate --labels data/calibration/labelling_sheet.csv --dev-ratio 0.5
```

### D. Run Judge Bias Probes
```bash
.venv/bin/creditbench judge probe-bias --cases 5
```

### E. Run RAG Triad Evaluation on Stored Run
```bash
.venv/bin/creditbench judge eval-triad --run-id v1-baseline --cases 10
```

---

## 3. Concepts Explained Simply

- **RAG Triad**: A 3-pillar evaluation framework for Retrieval-Augmented Generation:
  1. *Context Relevance*: Did the retriever fetch the right policy rules?
  2. *Groundedness*: Did the generator stick to the facts without hallucinating numbers or rules?
  3. *Answer Relevance*: Did the final assessment directly address the loan requested?
- **Claim-Level Groundedness**: Instead of asking an LLM "is this whole answer grounded?" (which is prone to overlooking subtle hallucinations), we split the reasoning into individual sentences (claims) and evaluate each claim independently against verified documents.
- **Cohen's Kappa ($\kappa$)**: A statistical measure of agreement between two annotators (e.g. human vs. AI). Raw percentage agreement can be deceptive (e.g. if 95% of applications are approved, two raters who just guess "approve" every time would agree 95% of the time by chance). Cohen's kappa discounts random chance: $\kappa = 1.0$ is perfect agreement, $\kappa = 0$ is no better than random guessing.
- **Judge Bias Probes**: LLMs often exhibit cognitive shortcuts, such as rewarding longer answers (length bias) or paying more attention to items at the beginning of a prompt (order bias). Bias probes measure score sensitivity to cosmetic, non-substantive changes.

---

## 4. Known Limitations

- LLM judging requires external API keys (`GEMINI_API_KEY` or `judge_api_key` in `.env`). In offline mode, CreditBench falls back to `MockJudgeClient` or on-disk cached responses (`.cache/judge_responses/`).

---

## 5. Verification Output

```text
$ make lint
.venv/bin/ruff check src tests
All checks passed!

$ make typecheck
.venv/bin/mypy src tests
Success: no issues found in 45 source files

$ make test
.venv/bin/pytest --cov=src/creditbench --cov-report=term-missing tests
============================= test session starts ==============================
collected 61 items

tests/test_cli.py::test_cli_help PASSED                                  [  1%]
tests/test_cli.py::test_cli_ping_unreachable PASSED                      [  3%]
tests/test_cli.py::test_cli_ping_success PASSED                          [  4%]
tests/test_cli.py::test_cli_run_golden_unreachable PASSED                [  6%]
tests/test_cli.py::test_cli_run_golden_success PASSED                    [  8%]
tests/test_client.py::test_ping_success PASSED                           [  9%]
tests/test_client.py::test_ping_failure PASSED                           [ 11%]
tests/test_client.py::test_get_policy_chunks PASSED                      [ 13%]
tests/test_client.py::test_get_policy_chunks_auth_error PASSED           [ 14%]
tests/test_client.py::test_run_pipeline_success_and_cache PASSED         [ 16%]
tests/test_client.py::test_run_pipeline_response_error PASSED            [ 18%]
tests/test_config.py::test_default_settings PASSED                       [ 19%]
tests/test_config.py::test_get_settings_singleton PASSED                 [ 21%]
tests/test_config.py::test_settings_env_override PASSED                  [ 22%]
tests/test_datasets.py::test_template_rendering PASSED                   [ 24%]
tests/test_datasets.py::test_generator_produces_stratified_cases PASSED  [ 26%]
tests/test_datasets.py::test_load_real_golden_dataset PASSED             [ 27%]
tests/test_datasets.py::test_dataset_hash_mismatch PASSED                [ 29%]
tests/test_evaluator.py::test_suite_evaluator_execution PASSED           [ 31%]
tests/test_evaluator.py::test_markdown_report_generation PASSED          [ 32%]
tests/test_judge.py::test_cohens_kappa_perfect_agreement PASSED          [ 34%]
tests/test_judge.py::test_cohens_kappa_complete_disagreement PASSED      [ 36%]
tests/test_judge.py::test_cohens_kappa_partial_agreement PASSED          [ 37%]
tests/test_judge.py::test_context_relevance_metric PASSED                [ 39%]
tests/test_judge.py::test_groundedness_metric PASSED                     [ 40%]
tests/test_judge.py::test_answer_relevance_metric PASSED                 [ 42%]
tests/test_judge.py::test_rag_triad_evaluator PASSED                     [ 44%]
tests/test_judge.py::test_bias_probes PASSED                             [ 45%]
tests/test_judge.py::test_calibration_sampling_and_csv PASSED            [ 47%]
tests/test_judge.py::test_gemini_judge_client_cache PASSED               [ 49%]
tests/test_metrics.py::test_extraction_exact_match PASSED                [ 50%]
tests/test_metrics.py::test_extraction_numeric_tolerance_and_nulls PASSED [ 52%]
tests/test_metrics.py::test_retrieval_metrics PASSED                     [ 54%]
tests/test_metrics.py::test_retrieval_empty_gold PASSED                  [ 55%]
tests/test_metrics.py::test_decision_accuracy_and_false_rates PASSED     [ 57%]
tests/test_metrics.py::test_confusion_matrix PASSED                      [ 59%]
tests/test_metrics.py::test_citation_metrics PASSED                      [ 60%]
tests/test_metrics.py::test_citation_empty_findings PASSED               [ 62%]
tests/test_metrics.py::test_arithmetic_parsing PASSED                    [ 63%]
tests/test_metrics.py::test_arithmetic_parsing_mismatch_and_missing PASSED [ 65%]
tests/test_metrics.py::test_error_attribution PASSED                     [ 67%]
tests/test_metrics.py::test_bootstrap_confidence_interval PASSED         [ 68%]
tests/test_models.py::test_application_data_camel_case PASSED            [ 70%]
tests/test_models.py::test_document_data_validation PASSED               [ 72%]
tests/test_models.py::test_pipeline_trace_validation PASSED              [ 73%]
tests/test_models.py::test_pipeline_input_serialization PASSED           [ 75%]
tests/test_oracle.py::test_emi_calculation PASSED                        [ 77%]
tests/test_oracle.py::test_emi_zero_or_negative PASSED                   [ 78%]
tests/test_oracle.py::test_foir_calculation PASSED                       [ 80%]
tests/test_oracle.py::test_foir_none_on_missing_income PASSED            [ 81%]
tests/test_oracle.py::test_clear_approval PASSED                         [ 83%]
tests/test_oracle.py::test_foir_boundary_salaried_pass PASSED            [ 85%]
tests/test_oracle.py::test_foir_boundary_with_compensating_factors PASSED [ 86%]
tests/test_oracle.py::test_foir_hard_cap_decline PASSED                  [ 88%]
tests/test_oracle.py::test_cibil_score_boundaries PASSED                 [ 90%]
tests/test_oracle.py::test_banking_conduct_bounces PASSED                [ 91%]
tests/test_oracle.py::test_loan_amount_and_tenure_limits PASSED          [ 93%]
tests/test_store.py::test_save_and_load_run PASSED                       [ 95%]
tests/test_store.py::test_load_nonexistent_run_raises_error PASSED       [ 96%]
tests/test_store.py::test_list_runs PASSED                               [ 98%]
tests/test_store.py::test_get_git_sha PASSED                             [100%]

================================ tests coverage ================================
TOTAL: 1909 stmts, 254 miss, 87% coverage
============================== 61 passed in 1.54s ==============================
```
