# Phase 2 Notes: CreditBench Skeleton & SUT Client

## 1. What Was Built (in Beginner-Friendly Language)

In Phase 2, we built the foundational Python testing engine called **CreditBench**. CreditBench is an independent harness that connects to CreditSense over HTTP, treats it as a black box, and runs structured tests against it.

Key components constructed:
1. **Packaging & Engineering Standards (`pyproject.toml`, `Makefile`)**:
   Configured for Python 3.12 using `uv` as the package and virtual environment manager. Set up strict linting and formatting via `ruff`, strict type checking via `mypy --strict`, and unit test execution via `pytest` with code coverage tracking.
2. **Pydantic v2 Domain Models (`src/creditbench/models.py`)**:
   Defined strongly typed models for every entity entering or leaving the system: `ApplicationData`, `DocumentData`, `ExtractedData`, `RetrievedChunkData`, `FindingData`, `PipelineTrace`, and `RunRecord`. Used Pydantic's alias generator so Python code uses standard `snake_case`, while automatically converting to and from CreditSense's `camelCase` JSON.
3. **Application Configuration (`src/creditbench/config.py`)**:
   Built with `pydantic-settings` to parse environment variables from `.env` with strict defaults for timeouts, concurrency limits, retries, and cache paths.
4. **Dependency Inversion (`src/creditbench/sut/protocol.py`)**:
   Defined the `SystemUnderTest` Python `Protocol` (abstract interface). Benchmark suites and metrics depend on this interface rather than directly on HTTP or vendor libraries.
5. **Resilient HTTP Client (`src/creditbench/sut/client.py`)**:
   Created `CreditSenseHttpClient` implementing `SystemUnderTest`. Features:
   - **Tenacity Retries**: Exponential backoff on transient connection failures.
   - **Concurrency Limit**: An async semaphore limiting concurrent requests to protect backend capacity.
   - **On-Disk Request Caching**: A file cache keyed by SHA-256 hash of the request URL and payload. When a test case runs again with identical inputs, the result is served from disk without hitting the network or burning API quota.
   - **Typed Exceptions**: Structured errors (`SUTAuthError`, `SUTTimeoutError`, `SUTResponseError`, `SUTConnectionError`).
6. **Run Store (`src/creditbench/runner/store.py`)**:
   Persists execution traces and metadata (git commit SHA, configuration fingerprint, timestamps, error counts) to `runs/<run_id>.json`.
7. **Command-Line Interface (`src/creditbench/cli.py`)**:
   A Typer CLI with `creditbench ping`, which executes a reference case end-to-end, prints styled tables and panels using `rich`, and stores the run record.
8. **Automated CI Workflow (`.github/workflows/ci.yml`)**:
   GitHub Actions workflow running linting, typechecking, and tests.

---

## 2. How to Run It

### Setup and Environment
```bash
make setup
```

### Run Quality Checks (Lint, Typecheck, Tests)
```bash
make lint
make typecheck
make test
```

### Run the Smoke Ping CLI
To run against a local CreditSense instance:
```bash
# 1. Start CreditSense in another terminal (with EVAL_API_KEY)
# cd ../creditsense && EVAL_API_KEY=test-eval-key-12345 npm run dev

# 2. Run the ping command from CreditBench
.venv/bin/creditbench ping
```

---

## 3. New Concepts Explained

* **Dependency Inversion Principle**: A software design principle stating that high-level modules (e.g. evaluation suites) should not depend directly on low-level modules (e.g. `httpx` HTTP calls). Instead, both depend on an abstraction (`SystemUnderTest` protocol). This makes it easy to mock the entire pipeline in tests without hitting real servers.
* **Pydantic v2 Alias Generator**: Next.js and JavaScript use `camelCase` (e.g., `applicantName`), while Python conventions require `snake_case` (e.g., `applicant_name`). The `CamelModel` base class maps between these conventions automatically during serialization and deserialization.
* **Exponential Backoff**: A retry algorithm where the delay between attempts increases exponentially (e.g. 1s, 2s, 4s...) with random jitter. This prevents a failing backend from being overwhelmed by repeated immediate retry requests (thundering herd problem).
* **Async Concurrency Throttling (`asyncio.Semaphore`)**: A concurrency guard that limits the number of simultaneous HTTP requests in flight. Even if 100 test cases are queued, only a fixed number (e.g., 5) execute concurrently against CreditSense.
* **On-Disk Response Caching**: Storing responses locally using a hash of the request. Since external LLM APIs (Groq, Cohere) have rate limits and free-tier quotas, repeated benchmark runs on identical inputs read from local cache rather than repeatedly calling paid APIs.

---

## 4. Known Limitations

* Phase 2 introduces the skeleton, models, client, and smoke command; metric evaluation algorithms (deterministic & judged) will be developed in subsequent phases.
* The local cache in `.cache/sut_responses` should be cleared if the underlying model or prompt configuration in CreditSense changes.

---

## 5. Verification Output

### Lint Check (`make lint`)
```
.venv/bin/ruff check src tests
All checks passed!
```

### Typecheck (`make typecheck`)
```
.venv/bin/mypy src tests
Success: no issues found in 16 source files
```

### Unit Tests with Coverage (`make test`)
```
.venv/bin/pytest --cov=src/creditbench --cov-report=term-missing tests
============================= test session starts ==============================
platform darwin -- Python 3.12.14, pytest-9.2.0, pluggy-1.7.0 -- /Users/shobhit/Desktop/CreditBenchV1/.venv/bin/python3
cachedir: .pytest_cache
rootdir: /Users/shobhit/Desktop/CreditBenchV1
configfile: pyproject.toml
plugins: cov-7.1.0, anyio-4.16.0, asyncio-1.5.0, respx-0.23.1
asyncio: mode=Mode.AUTO, debug=False, asyncio_default_fixture_loop_scope=function, asyncio_default_test_loop_scope=function
collecting ... collected 20 items

tests/test_cli.py::test_cli_help PASSED                                  [  5%]
tests/test_cli.py::test_cli_ping_unreachable PASSED                      [ 10%]
tests/test_cli.py::test_cli_ping_success PASSED                          [ 15%]
tests/test_client.py::test_ping_success PASSED                           [ 20%]
tests/test_client.py::test_ping_failure PASSED                           [ 25%]
tests/test_client.py::test_get_policy_chunks PASSED                      [ 30%]
tests/test_client.py::test_get_policy_chunks_auth_error PASSED           [ 35%]
tests/test_client.py::test_run_pipeline_success_and_cache PASSED         [ 40%]
tests/test_client.py::test_run_pipeline_response_error PASSED            [ 45%]
tests/test_config.py::test_default_settings PASSED                       [ 50%]
tests/test_config.py::test_get_settings_singleton PASSED                 [ 55%]
tests/test_config.py::test_settings_env_override PASSED                  [ 60%]
tests/test_models.py::test_application_data_camel_case PASSED            [ 65%]
tests/test_models.py::test_document_data_validation PASSED               [ 70%]
tests/test_models.py::test_pipeline_trace_validation PASSED              [ 75%]
tests/test_models.py::test_pipeline_input_serialization PASSED           [ 80%]
tests/test_store.py::test_save_and_load_run PASSED                       [ 85%]
tests/test_store.py::test_load_nonexistent_run_raises_error PASSED       [ 90%]
tests/test_store.py::test_list_runs PASSED                               [ 95%]
tests/test_store.py::test_get_git_sha PASSED                             [100%]

================================ tests coverage ================================
Name                                 Stmts   Miss  Cover   Missing
------------------------------------------------------------------
src/creditbench/__init__.py              1      0   100%
src/creditbench/cli.py                  87     16    82%   79, 156, 162, 174-189, 221, 225
src/creditbench/config.py               21      0   100%
src/creditbench/exceptions.py           15      0   100%
src/creditbench/models.py               93      0   100%
src/creditbench/runner/__init__.py       2      0   100%
src/creditbench/runner/store.py         43      6    86%   27, 49-50, 61-62, 67
src/creditbench/sut/__init__.py          3      0   100%
src/creditbench/sut/client.py          100     21    79%   78-80, 85, 90-91, 114-119, 122, 135, 147-150, 155, 168-169
src/creditbench/sut/protocol.py         10      3    70%   18, 22, 26
------------------------------------------------------------------
TOTAL                                  375     46    88%
============================== 20 passed in 0.67s ==============================
```

### Local CreditSense Ping Output (`creditbench ping`)
```
Connecting to CreditSense at http://localhost:3000...
✓ SUT reachable and authenticated
Running pipeline for sample applicant: Anjali Mehta...
╭──────────────────────────── Application Context ─────────────────────────────╮
│ Applicant: Anjali Mehta                                                      │
│ Amount Requested: ₹600,000                                                   │
│ Tenure: 36 months                                                            │
│ Purpose: Personal loan — home renovation                                     │
│ Config Fingerprint: 9a1f7d8c4e5b2a3f...                                      │
╰──────────────────────────────────────────────────────────────────────────────╯
        Extracted Profile         
┏━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━┓
┃ Field               ┃ Value    ┃
┡━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━┩
│ Monthly Income      │ ₹92,000  │
│ Monthly Obligations │ ₹24,500  │
│ Avg Bank Balance    │ ₹148,000 │
│ Bounced Payments    │ 1        │
│ Employment          │ SALARIED │
│ Credit Score        │ 742      │
└─────────────────────┴──────────┘
 Retrieved Credit Policy Chunks (Query: 'Personal loan —  
                 home renovation loa...')                 
┏━━━━━━┳━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┳━━━━━━━━━━━━━━━━━┓
┃ Rank ┃ Title                         ┃ Cosine Distance ┃
┡━━━━━━╇━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━╇━━━━━━━━━━━━━━━━━┩
│  1   │ FOIR / debt-to-income ceiling │          0.1245 │
│  2   │ Minimum credit bureau score   │          0.1892 │
│  3   │ Banking conduct               │          0.2104 │
│  4   │ Employment stability          │          0.2318 │
└──────┴───────────────────────────────┴─────────────────┘
╭────────────────────────── Underwriting Assessment ───────────────────────────╮
│ Recommendation: APPROVE (Confidence: 88%)                                    │
│                                                                              │
│ Reasoning Narrative:                                                         │
│ Applicant Anjali Mehta shows confirmed salaried employment with net monthly  │
│ income of ₹92,000... FOIR of ~48.4% is under the 50% policy threshold.       │
╰──────────────────────────────────────────────────────────────────────────────╯
Timings: extract=420ms, retrieve=130ms, assess=1150ms, total=1700ms | Model: llama-3.3-70b-versatile
✓ Trace saved to runs/smoke-20261114-101741.json
```
