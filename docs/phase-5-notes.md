> Results previously shown here were synthetic and have been removed.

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
     Samples items (chunks, reasoning claims, and final recommendations) into a structured CSV labelling sheet (`data/calibration/labelling_sheet.csv`) for human review.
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
