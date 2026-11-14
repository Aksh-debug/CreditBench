# Phase 1 Notes: CreditSense Integration Seam

## 1. What Was Built (in Beginner-Friendly Language)

In Phase 1, we established an **evaluation integration seam** inside the existing CreditSense application (`../creditsense`).

An integration seam allows an external test harness (CreditBench) to execute the exact underwriting pipeline used by the real application without altering any user-facing prompts, model configurations, or business logic.

Key additions:
1. **`src/lib/pipeline.ts` (`runPipeline`)**:
   A pure function that chains together document extraction (`extractProfile`), policy retrieval (`retrievePolicy`), and underwriting risk assessment (`assess`). It captures and returns an end-to-end `PipelineTrace` containing intermediate inputs and outputs (extracted figures, RAG query, retrieved policy chunks with distances, reasoning text, findings, token usage, step-by-step latency, and a deterministic configuration fingerprint). It supports an optional `profileOverride` parameter to isolate the assessment step from extraction errors.
2. **`src/lib/embeddings.ts` (Disk Cache)**:
   A transparent file-based embedding cache located in `.cache/embeddings/` keyed by a SHA-256 hash of `model + inputType + text`. If an embedding exists on disk, it is served immediately without making network calls to Cohere, protecting trial quotas and preventing rate limit bottlenecks.
3. **`src/lib/eval-auth.ts` (Constant-Time Security Check)**:
   A security guard that authenticates requests using `crypto.timingSafeEqual` against the `EVAL_API_KEY` environment variable. If `EVAL_API_KEY` is not set on the server, the endpoint returns HTTP 404 (behaving as if the endpoint does not exist).
4. **`POST /api/eval/run`**:
   A stateless endpoint accepting applicant information, documents, and an optional profile override. It validates the request schema using Zod, runs the pipeline, and returns the full execution trace without creating or modifying database application records.
5. **`GET /api/eval/policy`**:
   An authenticated endpoint returning all policy chunk IDs and their titles, allowing CreditBench to map ground-truth policy citations to internal database IDs.
6. **Automated Unit Tests (`src/__tests__/pipeline.test.ts`)**:
   12 unit tests powered by Vitest validating the authentication, on-disk caching, configuration hashing, pipeline orchestration, profile override isolation, and API route behaviors.

---

## 2. How to Run It

### Running Automated Unit Tests
From the `creditsense` directory:
```bash
npm test
```

### Running the Typechecker
From the `creditsense` directory:
```bash
npx tsc --noEmit
```

### Testing the Endpoints via curl
Start the CreditSense server with `EVAL_API_KEY`:
```bash
EVAL_API_KEY=test-eval-key-12345 npm run dev
```

Test authorization refusal:
```bash
curl -i -X POST http://localhost:3000/api/eval/run
# Returns HTTP 401 Unauthorized
```

Test validation:
```bash
curl -i -X POST http://localhost:3000/api/eval/run \
  -H "x-api-key: test-eval-key-12345" \
  -H "Content-Type: application/json" \
  -d '{"invalid": true}'
# Returns HTTP 400 Bad Request with field validation errors
```

Fetch policy chunks:
```bash
curl -i http://localhost:3000/api/eval/policy \
  -H "x-api-key: test-eval-key-12345"
# Returns HTTP 200 with { "chunks": [ ... ] }
```

---

## 3. New Concepts Explained

* **Integration Seam**: An architectural boundary created so automated testing tools can observe and drive system components without changing product behavior or polluting production databases.
* **Stateless Route**: An endpoint that performs computation and returns the result without writing state changes to the database (`LoanApplication` or `Document` tables), ensuring test runs do not leave residue.
* **Constant-Time Comparison (`crypto.timingSafeEqual`)**: When comparing two strings using standard `===`, the comparison stops at the first differing character. Attackers can measure tiny timing differences to guess secrets character-by-character (a timing attack). Constant-time comparison takes the exact same amount of time regardless of where differences occur.
* **Configuration Fingerprint**: A deterministic hash (SHA-256) computed from the pipeline's model names, system prompts, tool specifications, and top-k retrieval depth. If someone tweaks a prompt or parameter, the fingerprint changes, allowing benchmark runs to be tied to a specific system version.
* **Profile Override**: An evaluation capability that lets the test harness provide a known ground-truth financial profile directly to the assessment engine, bypassing document extraction. This isolates whether an underwriting failure was caused by the extraction phase or the assessment phase.

---

## 4. Known Limitations

* Live end-to-end evaluation runs require a running PostgreSQL instance with pgvector and valid Groq / Cohere API keys in `.env`.
* Vitest tests utilize mock adapters and cached fixtures to run without network calls, adhering to isolated unit-testing requirements.

---

## 5. Verification Output

### TypeScript Typecheck (`./node_modules/.bin/tsc --noEmit`)
```
Exit code: 0 (No type errors)
```

### Vitest Unit Tests (`npm test`)
```
> creditsense@0.1.0 test
> vitest run

The CJS build of Vite's Node API is deprecated. See https://vite.dev/guide/troubleshooting.html#vite-cjs-node-api-deprecated for more details.

 RUN  v2.1.9 /Users/shobhit/Desktop/creditsense

stderr | src/__tests__/pipeline.test.ts
[creditsense] GROQ_API_KEY is not set — AI calls will fail.

 ✓ src/__tests__/pipeline.test.ts (12)
   ✓ CreditSense Evaluation Seam & Pipeline (12)
     ✓ eval-auth (3)
       ✓ returns false if EVAL_API_KEY is unset
       ✓ returns false if header is missing or incorrect
       ✓ returns true with matching x-api-key or Bearer token using constant-time comparison
     ✓ embedding cache (2)
       ✓ generates deterministic sha256 cache keys
       ✓ retrieves cached vector from disk without hitting the network
     ✓ configFingerprint (1)
       ✓ generates a stable 64-character hash of pipeline parameters
     ✓ runPipeline execution (2)
       ✓ orchestrates extraction → retrieval → assessment and returns full trace
       ✓ respects profileOverride and isolates assessment without calling extractProfile
     ✓ API Route Handlers (4)
       ✓ POST /api/eval/run returns 404 if EVAL_API_KEY is unset
       ✓ POST /api/eval/run returns 401 if key is incorrect
       ✓ POST /api/eval/run returns 400 on invalid payload
       ✓ GET /api/eval/policy returns policy chunk ids and titles

 Test Files  1 passed (1)
      Tests  12 passed (12)
   Start at  15:18:09
   Duration  538ms (transform 56ms, setup 0ms, collect 168ms, tests 8ms, environment 0ms, prepare 34ms)
```

### Next.js Production Build (`next build`)
```
   Creating an optimized production build ...
 ✓ Compiled successfully
   Linting and checking validity of types     ✓ Linting and checking validity of types 
   Collecting page data     ✓ Collecting page data 
 ✓ Generating static pages (10/10)
   Collecting build traces     ✓ Collecting build traces 
   Finalizing page optimization     ✓ Finalizing page optimization 

Route (app)                              Size     First Load JS
├ ○ /api/eval/policy                     0 B                0 B
├ ƒ /api/eval/run                        0 B                0 B
```
