# ADR 0002: Policy Corpus Expansion and Baseline Measurement

## Context
In the original CreditSense codebase, `prisma/seed.ts` indexed only 5 policy chunks in PostgreSQL with pgvector. At assessment time, CreditSense queries the vector store with `top-k = 4`.

Because $4$ out of $5$ total policy chunks were retrieved on every query (80% of the entire knowledge base), the retrieval system was effectively trivial: nearly everything was returned regardless of query precision, making it impossible to evaluate ranking quality, precision@k, recall@k, or hallucinated policy citations. Furthermore, the 5 original chunks lacked computable formulas—specifically, the credit policy stated that the proposed EMI is counted in FOIR, but omitted any interest rate or formula for computing the proposed EMI.

## Decision
1. **Expand the Credit Policy Corpus**: Expand the policy corpus from 5 chunks to 50 clauses covering unsecured personal loans across all relevant dimensions (eligibility, FOIR, bureau, banking conduct, employment, limits, KYC, documentation, and discretion).
2. **Plausible Distractor Clauses**: Include 9 deliberately similar distractor clauses covering secured home loans, auto loans, and commercial MSME loans. These distractors test whether the vector retrieval mechanism can distinguish between retail unsecured loans and other credit products.
3. **Preserve Original Rule Semantics**: Ensure the 5 original seed rules remain byte-and-logic intact within the expanded corpus:
   - Salaried FOIR ceiling at 50%, self-employed at 45%
   - CIBIL score minimum at 700; 680–699 for review; below 680 decline; missing score review
   - Bounces > 2 review; > 4 decline; balance < 1x EMI review
   - Salaried vintage >= 12 months (6 months in current role); self-employed 2+ years
   - Loan cap ₹2,000,000; tenure cap 60 months; loan > 10x monthly income review
4. **Define Explicit Computable Financial Parameters**:
   - Standard interest rate: 14.50% per annum ($r = 0.145 / 12$ monthly)
   - Standard reducing-balance annuity EMI formula: $E = \frac{P \cdot r \cdot (1+r)^n}{(1+r)^n - 1}$
5. **Baseline Measurement on Expanded Corpus**:
   The baseline evaluation of CreditSense will be measured directly against this expanded 50-clause corpus. Testing against 5 chunks would yield falsely inflated retrieval metrics, whereas the 50-clause corpus provides realistic discrimination benchmarks.

## Consequences
- Retrieval evaluation tests genuine semantic ranking and distractor filtering.
- Proposed EMI and FOIR calculations are mathematically deterministic and verifiable.
- CreditSense can seed this expanded corpus via an expanded seed script without schema changes.
