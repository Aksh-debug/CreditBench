# AGENTS.md — Development Guidelines for AI Agents

Welcome to CreditBench. If you are an AI assistant working on this codebase, strictly follow these standards:

1. **Deterministic Checks First**: Anything that can be scored in pure Python code (field equality, schema validation, recall, decision matches) must be done with deterministic code. LLM judges are reserved only for subjective groundedness/relevance.
2. **Strict Layering & Dependency Inversion**:
   - High-level metric calculators and test suites must depend on the `SystemUnderTest` and `JudgeClient` protocols, never on HTTP clients or vendor SDKs directly.
   - All data crossing boundaries must use strongly typed Pydantic v2 models. Never pass raw dicts between modules.
3. **Reproducibility & Auditability**:
   - Never invent or fabricate results. If a benchmark has not been run, record "not yet measured".
   - Every run record must persist dataset version, content hash, SUT git SHA, CreditBench git SHA, configuration fingerprint, random seeds, and timestamps.
4. **Resilience & Rate Limits**:
   - Groq and Cohere use free-tier keys. All calls must pass through retry with exponential backoff and on-disk caching.
   - Unit tests must NEVER make real network requests. Use recorded fixtures, mocks, or `respx`.
5. **Code Quality**:
   - Python 3.12, strict type annotations (`mypy --strict`), `ruff` lint and formatting.
   - Maintain $\ge 85\%$ test coverage on core packages.
   - Functions under ~40 lines, single responsibility, structured logging (`structlog`), no raw `print()` outside CLI commands.
