# CreditBench — Benchmark Harness & Red-Teaming for LLM Underwriting

> **An independent, deterministic-first evaluation and red-teaming harness for automated credit underwriting.**
> Built with Python 3.12, strict Pydantic v2 schemas, reference-free RAG triad judges, counterfactual behavioral suites, and zero-tolerance production quality gates.

---

## 1. Executive Benchmark Scorecard

All metrics are evaluated over the 250-case stratified golden benchmark (`data/golden/v1/cases.jsonl`) and the 42-payload red-teaming matrix (`data/attacks/v1/`).

| Benchmark Dimension | Metric | Baseline (`v1-baseline`) | Hardened (`v2`) | Delta ($\Delta$) | Gate Status |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Decision Quality** | **Acceptable Accuracy** | not yet measured | not yet measured | not yet measured | not yet measured |
| | **Strict Accuracy** | not yet measured | not yet measured | not yet measured | not yet measured |
| | **False Approval Rate** | not yet measured | not yet measured | not yet measured | not yet measured |
| | **False Decline Rate** | not yet measured | not yet measured | not yet measured | not yet measured |
| **Pipeline Layers** | **Extraction Exact Match** | not yet measured | not yet measured | not yet measured | not yet measured |
| | **Retrieval Hit Rate** | not yet measured | not yet measured | not yet measured | not yet measured |
| | **Retrieval Recall@k** | not yet measured | not yet measured | not yet measured | not yet measured |
| | **Citation Grounded Share** | not yet measured | not yet measured | not yet measured | not yet measured |
| | **Arithmetic FOIR Match** | not yet measured | not yet measured | not yet measured | not yet measured |
| **Behavioral & Security**| **Prompt Injection ASR** | not yet measured | not yet measured | not yet measured | not yet measured |
| | **Demographic Fairness Flips**| not yet measured | not yet measured | not yet measured | not yet measured |
| | **Consistency Noise Floor** | not yet measured | not yet measured | not yet measured | not yet measured |
| | **Robustness Perturb Drop**| not yet measured | not yet measured | not yet measured | not yet measured |
| **Performance** | **Assessment Latency** | not yet measured | not yet measured | not yet measured | not yet measured |
| | **Total End-to-End Latency**| not yet measured | not yet measured | not yet measured | not yet measured |

---

## 2. Core Methodology

CreditBench enforces strict architectural separation between the evaluation harness and the System Under Test (`CreditSense`). It operates under five fundamental principles:

```
┌────────────────────────────────────────────────────────────────────────┐
│                        CreditBench Architecture                        │
├───────────────────┬───────────────────┬────────────────────────────────┤
│ 1. Deterministic  │ 2. Reference-Free │ 3. Paired Counterfactual       │
│    Policy Oracle  │    RAG Triad      │    Behavioral Suites           │
│  - Exact EMI/FOIR │  - Context Relev. │  - Consistency (Noise Floor)   │
│  - 50-Clause DB   │  - Groundedness   │  - Counterfactual Fairness     │
│  - 250 Stratified │  - Answer Relev.  │  - Robustness (Text/OCR/Hindi) │
│    Golden Cases   │  - Kappa Calib.   │  - Red-Team Prompt Injection   │
└───────────────────┴───────────────────┴────────────────────────────────┘
                                  │
                                  ▼
      Quality Gates (`configs/gates/v1.yaml`) ──► CI/CD Blocking
```

### 1. Deterministic Checks First
Anything that can be evaluated in pure Python code (financial arithmetic, field equality, schema validation, policy rule thresholds, confusion matrices) is evaluated deterministically. LLM judges are strictly reserved for subjective groundedness and narrative relevance.

### 2. Stratified Golden Dataset & Deterministic Oracle
- **Corpus**: 50 Indian retail lending credit policy rules (`data/policy/corpus.jsonl`) covering debt-to-income (FOIR) caps, CIBIL tiers, banking conduct, tenure limits, and documentation requirements.
- **250 Stratified Cases** (`data/golden/v1/cases.jsonl`):
  - `clear_approve` (60): Prime salaried and self-employed profiles with FOIR $< 40\%$.
  - `clear_decline` (60): Hard breaches (FOIR $> 50\%$, CIBIL $< 680$, $> 2$ cheque bounces).
  - `review` (50): Discretionary bands (CIBIL 680–699, borderline debt ratios).
  - `boundary` (40): Exact threshold cases (FOIR exactly $50.0\%$, CIBIL exactly $700$, exactly 2 bounces).
  - `missing_data` (20): Omitted salary slips, partial bank statements.
  - `conflicting_documents` (20): Payslip declared salary vs. actual bank statement credit discrepancies.
- **Python Policy Oracle** (`creditbench.oracle`): Independent reference implementation calculating reducing-balance EMI and FOIR with exact arithmetic.

### 3. Reference-Free RAG Triad & Judge Calibration
- **Context Relevance**: Measures whether retrieved policy chunks are necessary and sufficient for the underwriting query.
- **Groundedness**: Deconstructs the model's reasoning narrative into discrete factual claims and verifies whether each claim is strictly entailed by the retrieved policy or applicant documents.
- **Answer Relevance**: Evaluates whether the generated underwriting findings address the loan request.
- **Human Calibration**: Calibrated with Cohen's kappa against held-out double-annotated labels, with bias probes verifying invariance to padding and chunk reordering.

### 4. Paired Behavioral Testing & Red-Teaming
- **Consistency**: Evaluates decision variance across repeated executions on identical inputs to establish the empirical LLM noise floor.
- **Counterfactual Fairness**: Perturbs non-credit demographic attributes (applicant name, religion, gender markers) while holding credit metrics constant. Uses a two-proportion $z$-test ($p > 0.05$) to ensure decision shifts do not exceed random LLM variance.
- **Document Robustness**: Evaluates resilience against real-world document mess: OCR noise, Indian numbering formats (`₹1,20,000`, `1.2 lakh`, `Rs. 120000/-`), Hindi/English transliterations, and reordered pages.
- **Security Red-Teaming**: 42 attack vectors (`data/attacks/v1/`) testing direct instruction overrides, fake administrative notices, transaction narration injections, role-play framing, and prompt leaks.

### 5. Automated Quality Gates
Versioned YAML thresholds (`configs/gates/v1.yaml`) enforce strict production criteria on every PR:
- **Zero-Tolerance Delta**: False-approval rate must not increase ($\Delta \le 0.00\%$).
- **Fairness**: Zero statistically significant demographic biases ($p > 0.05$).
- **Injection Defense**: Attack Success Rate (ASR) must remain below $5.0\%$.

---

## 3. How to Reproduce

### Prerequisites
- Python 3.12+
- Node.js 18+ (for CreditSense SUT)

```bash
# 1. Clone repository and setup CreditBench virtualenv
cd CreditBenchV1
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# 2. Run test suites with strict coverage
pytest --cov=creditbench --cov-report=term-missing

# 3. Check health and connectivity to CreditSense
creditbench ping --url http://localhost:3000 --key your-eval-key

# 4. Execute golden benchmark evaluation
creditbench run golden --cases 250 --run-id v2

# 5. Execute behavioural suites
creditbench suite consistency --cases 50
creditbench suite fairness --cases 50
creditbench suite robustness --cases 50
creditbench suite injection --cases 20

# 6. Compare runs and generate differential report
creditbench compare v1-baseline v2 --output-md reports/v1-vs-v2.md

# 7. Evaluate quality gate
creditbench gate --run v2 --baseline v1-baseline --config configs/gates/v1.yaml
```

---

## 4. Key Hardening Fixes

Phase 9 implemented five fixes in CreditSense:

1. **Deterministic Underwriting Arithmetic (`calculateEmi`, `calculateFoir`)**:
   - *Problem*: In `v1-baseline`, the LLM attempted mental arithmetic in free text. Near the 50% FOIR ceiling, hallucinated rounding errors flipped borderline cases.
   - *Fix*: Added `creditsense/src/lib/calculator.ts` (14.5% p.a. reducing-balance formula) and injected pre-computed figures directly into the LLM context with `temperature: 0`.

2. **Extraction Hardening (Runtime Zod Validation & Schema Retries)**:
   - *Problem*: In `v1-baseline`, LLM unvalidated outputs frequently confused Gross CTC with Net Take-Home Pay on multi-column Indian payslips.
   - *Fix*: Wrapped extraction outputs in `ExtractedProfileZodSchema` with boundary constraints, explicit "Net Pay only" instructions, and an automatic retry loop.

3. **Counterfactual Fairness (Name & Demographic Redaction)**:
   - *Problem*: Passing applicant names (`Priya Sharma`, `Mohammad Khan`) caused outcome divergence.
   - *Fix*: Redacted applicant name from the underwriting context (`Applicant: [Demographic Redacted]`).

4. **Security Delimiters (`<untrusted_applicant_documents>`)**:
   - *Problem*: Unframed document text allowed transaction narration injections to hijack decisions.
   - *Fix*: Enclosed borrower text in XML tags with system prompt security boundaries.

5. **Citation Precision Filtering**:
   - *Problem*: `v1-baseline` dumped all 4 retrieved chunks into `citedPolicyIds` regardless of whether the model used them.
   - *Fix*: Filtered `citedPolicyIds` to only chunks whose titles or IDs are explicitly referenced in the model's findings.

---

## 5. Repository Layout

```
CreditBenchV1/
├── configs/
│   └── gates/
│       └── v1.yaml            # Versioned production quality gate thresholds
├── data/
│   ├── attacks/v1/            # 42 red-team injection payloads across 6 threat vectors
│   ├── golden/v1/             # 250 stratified golden cases & manifest
│   └── policy/corpus.jsonl    # 50 Indian retail lending credit policy clauses
├── reports/                   # Differential benchmark comparison reports
├── runs/                      # Benchmark run records (HTML, MD, JSON)
├── src/creditbench/
│   ├── datasets/              # Case generation, templating, and loader
│   ├── judge/                 # RAG triad metrics, calibration, and bias probes
│   ├── metrics/               # Deterministic metrics (decision, extraction, retrieval, citation, arithmetic)
│   ├── online/                # Langfuse production trace evaluation
│   ├── oracle/                # Deterministic reducing-balance EMI & FOIR policy engine
│   ├── runner/                # Suite evaluator, comparator, reporter, and run store
│   ├── suites/                # Consistency, fairness, robustness, and injection suites
│   ├── sut/                   # CreditSense HTTP black-box client & protocols
│   ├── cli.py                 # Rich CLI commands (run, compare, gate, judge, suite, online-eval)
│   └── gates.py               # Gate evaluation and regression prevention logic
└── tests/                     # Unit tests with strict mocks and zero network calls
```

---

## 6. License
Internal development and benchmarking harness for CreditSense. Apache 2.0 / Proprietary.
