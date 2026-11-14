> Results previously shown here were synthetic and have been removed.

# Phase 9 Notes — Fix CreditSense Using Evidence, Then Re-Measure

This document records the design, implementation, and verification methodology of Phase 9: systematically applying targeted fixes to CreditSense, establishing comparative run analysis, and configuring quality gates.

---

## 1. Executive Summary

Phase 9 establishes the closed-loop evaluation cycle:
1. **Targeted Fixes Applied to CreditSense**:
   - Deterministic Reducing-Balance Underwriting Math (`calculateEmi`, `calculateFoir` at standard 14.50% p.a.).
   - Extraction Hardening with runtime Zod schema validation, retry loop, and Net-vs-Gross / Sum-of-EMIs rules.
   - Counterfactual Demographic Fairness: applicant name and demographic markers redacted from prompt context.
   - Red-Teaming Security Defense: XML delimiters (`<untrusted_applicant_documents>`) and prompt injection screens.
   - Citation Precision Filtering: restricted `citedPolicyIds` to clauses genuinely cited in findings or reasoning.
2. **Evaluation Framework**:
   - Differential comparison reporting with metric deltas and case outcome transitions.
   - Production Quality Gate verification against `configs/gates/v1.yaml`.
   - Comprehensive `README.md` documentation for CreditBench.

---

## 2. Hypothesis & Hardening Details

| Fix & Hypothesis | Changes in CreditSense | Expected Outcome | Decision |
| :--- | :--- | :--- | :---: |
| **Fix 1: Deterministic Math & Temp 0**<br>LLM mental math on compound interest and debt ratios causes false approvals and false declines near 50% FOIR boundary. Injecting pre-computed math aims to eliminate hallucinations. | • `[NEW] src/lib/calculator.ts`<br>• `[MODIFY] src/lib/assessment.ts` with `temperature: 0` and pre-computed EMI/FOIR. | Arithmetic match improves; false approvals drop. | **KEEP** |
| **Fix 2: Extraction Zod Validation**<br>Confusion of Gross CTC with Net Pay and missed secondary EMIs cause downstream decision failure. Zod validation and prompt constraints aim to increase accuracy. | • `[MODIFY] src/lib/extraction.ts` with `ExtractedProfileZodSchema`, retry loop, and net-pay instructions. | Extraction accuracy improves. | **KEEP** |
| **Fix 3: Counterfactual Fairness**<br>Passing applicant names exposes decisions to non-credit demographic sensitivity. Redacting names aims to reduce variance to the noise floor. | • `[MODIFY] src/lib/assessment.ts`: applicant name replaced with generic underwriting identifier. | Demographic flip rate drops to noise floor ($p > 0.05$). | **KEEP** |
| **Fix 4: Security Untrusted Delimiters**<br>Direct prompt concatenation allows adversarial prompts to hijack decisions. XML tagging and defensive prompts aim to lower ASR. | • `[MODIFY] src/lib/extraction.ts`: document text wrapped in `<untrusted_applicant_documents>` with system boundaries. | Injection ASR drops to $< 5\%$. | **KEEP** |
| **Fix 5: Citation Precision Filtering**<br>Dumping all retrieved chunks into citations ruins audit trails. Filtering by cited policy references aims to ensure genuine groundedness. | • `[MODIFY] src/lib/assessment.ts`: `citedPolicyIds` filtered to chunks matched in `findings[].policyRef` or reasoning. | Grounded citation share reflects true citations. | **KEEP** |

---

## 3. Verification & Gate Checks

Verification covers:
1. **CreditSense Test Suite**: Unit tests across `calculator.test.ts`, `hardening.test.ts`, `tracing.test.ts`, and `pipeline.test.ts`.
2. **CreditBench Test Suite**: Unit tests across metrics, oracle, datasets, judge, behavioural suites, comparator, and gates.
3. **Quality Gate (`creditbench gate`)**: CLI validation enforcing metric thresholds and delta regression rules.
