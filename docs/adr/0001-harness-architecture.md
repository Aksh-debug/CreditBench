# ADR 0001: CreditBench Harness Architecture & Dependency Inversion

## Context
CreditSense is an LLM-assisted credit underwriting application written in TypeScript (Next.js). We need an automated evaluation, regression, and red-teaming harness to benchmark its pipeline stages (extraction, policy retrieval, agentic assessment), detect failures, and verify improvements over time.

Because Groq and Cohere API tiers are rate-limited and quota-constrained, and because CreditSense may undergo future refactoring or transport changes, the evaluation harness must not couple metric computation or test suites to specific HTTP clients, databases, or LLM vendors.

## Decision
1. **Black-box evaluation over HTTP**: CreditBench interacts with CreditSense exclusively via HTTP endpoints (`/api/eval/run`, `/api/eval/policy`), treating the application as an isolated system.
2. **Dependency Inversion with Protocols**: Metrics, suites, and runners depend on a `SystemUnderTest` abstract protocol and a `JudgeClient` abstract protocol.
3. **Pydantic v2 Models**: All internal entities (applications, documents, profiles, traces, metrics, run records) are strictly validated Pydantic models. No unvalidated dictionaries cross architectural boundaries.
4. **Resilience & Caching**: The HTTP client implements exponential backoff retries via `tenacity`, concurrency limits via async semaphores, and an on-disk cache keyed by request hash to ensure reproducibility and prevent burning external quotas.
5. **Deterministic First**: Precision, recall, arithmetic agreement, and schema conformance are computed deterministically in code before using an independent judge model.

## Consequences
- Evaluation runs are fully reproducible and independent of CreditSense internals.
- Quotas are protected through multiple layers of on-disk caching.
- Test suites can run entirely offline by swapping `SystemUnderTest` with a mock implementation.
