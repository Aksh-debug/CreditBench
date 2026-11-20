# CreditSense System Audit & Findings

## 1. System Overview & Architecture

CreditSense is an AI-assisted loan underwriting copilot built with Next.js 14 (App Router) and TypeScript. It stores application records, applicant documents, policy chunks, assessments, and decision logs in PostgreSQL with the `pgvector` extension.

### Core Workflow State Machine
Each loan application moves through the following lifecycle states:
$$\text{DRAFT} \longrightarrow \text{EXTRACTED} \longrightarrow \text{ASSESSED} \longrightarrow \text{APPROVED | DECLINED}$$

1. **DRAFT**: Application record is created (`applicantName`, `amountRequested`, `tenureMonths`, `purpose`). Plain text documents are attached.
2. **EXTRACTED**: Financial figures (`monthlyIncome`, `monthlyObligations`, `averageBankBalance`, `bouncedPayments`, `employmentType`, `creditScore`, `notes`) are extracted from document text via an LLM tool call and stored in `ExtractedProfile`.
3. **ASSESSED**: Relevant credit policy chunks are retrieved using vector similarity (RAG). The LLM streams its underwriting reasoning via Server-Sent Events (SSE) and emits a structured advisory assessment (`recommendation`, `confidence`, `findings[]`, `citedPolicyIds`).
4. **APPROVED | DECLINED**: A human underwriter reviews the assessment and submits a binding decision (`outcome`, `note`). The system records whether the human agreed with the AI's recommendation (`agreedWithAi`).

---

## 2. Pipeline Deep Dive

### 2.1 Ingestion (`Document.rawText`)
* **File**: `src/app/api/applications/[id]/route.ts` (POST)
* **Mechanism**: Plain text input only (`rawText`). There is no file upload parsing (PDF/image) or OCR pipeline.
* **Document Types**: `BANK_STATEMENT`, `PAYSLIP`, `KYC_ID`, `ITR`, `OTHER`.

### 2.2 Extraction (`extractProfile`)
* **File**: `src/lib/extraction.ts`
* **Model**: Groq `openai/gpt-oss-120b` (called via `openai` SDK pointed at `https://api.groq.com/openai/v1`; migrated after Groq retired `llama-3.3-70b-versatile` on 16 Aug 2026).
* **Tool Calling**: A single forced tool call (`tool_choice: { type: "function", function: { name: "record_profile" } }`).
* **Prompting & Limits**:
  * System prompt instructs the model to omit absent values rather than guess.
  * `max_tokens`: 1024.
  * **Temperature**: Unspecified (defaults to provider default, typically ~1.0).
* **Validation Gaps**: The output arguments are parsed with `JSON.parse` and cast to `Partial<ExtractedFields>`. No runtime schema validator (such as Zod) verifies types or constraints.

### 2.3 Retrieval (`retrievePolicy`)
* **Files**: `src/lib/rag.ts`, `src/lib/embeddings.ts`, `prisma/seed.ts`
* **Embeddings**: Cohere `embed-v4.0` (1024 dimensions) using `input_type: "search_document"` during seeding and `input_type: "search_query"` at search time.
* **Storage & Index**: Stored in Postgres table `PolicyChunk` under a `vector(1024)` column (`Unsupported("vector(1024)")` in Prisma, updated via raw SQL). No approximate nearest-neighbor index (HNSW/IVFFlat) is configured; queries use exact sequential scan.
* **Query Construction**:
  ```text
  "${app.purpose} loan of ${app.amountRequested} over ${app.tenureMonths} months; income ${profile.monthlyIncome}, obligations ${profile.monthlyObligations}, credit score ${profile.creditScore}, bounced payments ${profile.bouncedPayments}"
  ```
* **Search Metric**: Cosine distance via pgvector's `<=>` operator. Top-k defaults to $k = 4$.
* **Corpus Size**: The seed script seeds exactly 5 policy chunks:
  1. FOIR / debt-to-income ceiling
  2. Minimum credit bureau score
  3. Banking conduct
  4. Employment stability
  5. Loan amount and tenure limits
  *Because $k = 4$ out of 5 total chunks, retrieval returns 80% of the entire knowledge base for every query.*

### 2.4 Assessment (`assess`)
* **File**: `src/lib/assessment.ts`
* **Execution Flow**:
  1. Formulates the RAG query and retrieves top-4 policy chunks.
  2. Constructs context text combining application details, extracted financial profile, and retrieved policy texts.
  3. Calls Groq with `tool_choice: "auto"`, `stream: true`, `max_tokens: 1500`, and `ASSESS_TOOL` (`record_assessment`).
  4. Streams tokens of thought narrative (`delta.content`) to the client over SSE.
  5. Accumulates tool call arguments across streamed deltas.
  6. **Fallback Mechanism**: If the model streams narrative without calling the tool, a second synchronous non-streaming call is dispatched with `tool_choice: { type: "function", function: { name: "record_assessment" } }`.
* **Calculation Flaws**:
  * EMI and FOIR are calculated by the LLM in plain language without a deterministic financial calculator.
  * The credit policy mentions no specific interest rate, forcing the model to hallucinate or approximate an arbitrary interest rate.
* **Citation Gaps**:
  * `citedPolicyIds` is populated with `policy.map((p) => p.id)`—i.e., every chunk retrieved is recorded as cited, regardless of whether the model actually referenced or applied it.
  * In `findings[]`, `policyRef` is an unvalidated free-text string (policy title).

### 2.5 Decision (`Decision`)
* **File**: `src/app/api/applications/[id]/decision/route.ts`
* **Logic**: Human records `outcome` (`APPROVED` or `DECLINED`) and mandatory `note`.
* **Agreement Tracking**: `agreedWithAi` is calculated as:
  ```ts
  const aiApproved = app.assessment.recommendation === "APPROVE";
  const humanApproved = parsed.data.outcome === "APPROVED";
  const agreedWithAi = app.assessment.recommendation !== "REVIEW" && aiApproved === humanApproved;
  ```
  *(Any `REVIEW` recommendation automatically counts as non-agreement).*

---

## 3. API Route Specifications

All endpoints use standard JSON except the assessment endpoint which streams Server-Sent Events (SSE).

### 3.1 `GET /api/applications`
* **Auth**: Session cookie (NextAuth JWT).
* **Behavior**: Returns applications. For `Role.CREDIT_MANAGER`, filters by `ownerId == user.id`. For `RCU` or `ADMIN`, returns all applications.
* **Response `200 OK`**:
  ```json
  {
    "applications": [
      {
        "id": "cuid...",
        "applicantName": "Anjali Mehta",
        "amountRequested": 600000,
        "tenureMonths": 36,
        "purpose": "Personal loan — home renovation",
        "status": "DRAFT",
        "ownerId": "cuid...",
        "createdAt": "2026-11-14T...",
        "updatedAt": "2026-11-14T...",
        "assessment": null,
        "decision": null
      }
    ]
  }
  ```

### 3.2 `POST /api/applications`
* **Auth**: Session cookie.
* **Request Body**:
  ```json
  {
    "applicantName": "string (min 2)",
    "amountRequested": "integer (> 0)",
    "tenureMonths": "integer (1-360)",
    "purpose": "string (min 2)"
  }
  ```
* **Response `201 Created`**:
  ```json
  {
    "application": {
      "id": "cuid...",
      "applicantName": "...",
      "amountRequested": 600000,
      "tenureMonths": 36,
      "purpose": "...",
      "status": "DRAFT",
      "ownerId": "...",
      "createdAt": "...",
      "updatedAt": "..."
    }
  }
  ```
* **Response `400 Bad Request`**: `{ "error": "Invalid input", "details": ... }`

### 3.3 `GET /api/applications/[id]`
* **Auth**: Session cookie. Enforces ownership: returns `403 Forbidden` if user is `CREDIT_MANAGER` and `ownerId !== user.id`.
* **Response `200 OK`**:
  ```json
  {
    "application": {
      "id": "cuid...",
      "applicantName": "...",
      "amountRequested": 600000,
      "tenureMonths": 36,
      "purpose": "...",
      "status": "EXTRACTED",
      "ownerId": "...",
      "documents": [...],
      "extracted": { ... },
      "assessment": { ... },
      "decision": { ... },
      "auditLogs": [...]
    }
  }
  ```
* **Response `404 Not Found`**: `{ "error": "Not found" }`

### 3.4 `POST /api/applications/[id]` (Attach Document)
* **Auth**: Session cookie.
* **Request Body**:
  ```json
  {
    "type": "BANK_STATEMENT" | "PAYSLIP" | "KYC_ID" | "ITR" | "OTHER",
    "fileName": "string (min 1)",
    "rawText": "string (min 1)"
  }
  ```
* **Response `201 Created`**:
  ```json
  {
    "document": {
      "id": "cuid...",
      "applicationId": "cuid...",
      "type": "BANK_STATEMENT",
      "fileName": "...",
      "rawText": "...",
      "createdAt": "..."
    }
  }
  ```

### 3.5 `POST /api/applications/[id]/extract`
* **Auth**: Session cookie.
* **Request Body**: Empty `{}`.
* **Pre-conditions**: Requires `documents.length > 0`.
* **Response `200 OK`**:
  ```json
  {
    "extracted": {
      "id": "cuid...",
      "applicationId": "cuid...",
      "monthlyIncome": 92000,
      "monthlyObligations": 24500,
      "averageBankBalance": 148000,
      "bouncedPayments": 1,
      "employmentType": "SALARIED",
      "creditScore": 742,
      "rawJson": "{\"monthlyIncome\":92000,...}",
      "createdAt": "..."
    }
  }
  ```
* **Response `400 Bad Request`**: `{ "error": "Add at least one document before extracting." }`

### 3.6 `POST /api/applications/[id]/assess` (SSE Stream)
* **Auth**: Session cookie.
* **Headers**: `Content-Type: text/event-stream`
* **Stream Events**:
  1. Reasoning delta:
     ```
     event: token
     data: {"delta":"Thinking about debt-to-income..."}
     ```
  2. Final result:
     ```
     event: result
     data: {
       "recommendation": "APPROVE" | "REVIEW" | "DECLINE",
       "confidence": 85,
       "reasoning": "...",
       "findings": [
         {
           "label": "FOIR within limits",
           "severity": "low",
           "detail": "Proposed EMI...",
           "policyRef": "FOIR / debt-to-income ceiling"
         }
       ],
       "citedPolicyIds": ["cuid1", "cuid2", "cuid3", "cuid4"],
       "modelUsed": "llama-3.3-70b-versatile"
     }
     ```
  3. Error:
     ```
     event: error
     data: {"message":"Assessment failed"}
     ```

### 3.7 `POST /api/applications/[id]/decision`
* **Auth**: Session cookie.
* **Request Body**:
  ```json
  {
    "outcome": "APPROVED" | "DECLINED",
    "note": "string (min 1)"
  }
  ```
* **Response `200 OK`**:
  ```json
  {
    "decision": {
      "id": "cuid...",
      "applicationId": "cuid...",
      "outcome": "APPROVED",
      "note": "All checks verified",
      "decidedById": "cuid...",
      "agreedWithAi": true,
      "createdAt": "..."
    }
  }
  ```
* **Response `400 Bad Request`**: `{ "error": "Assess before deciding." }`
* **Response `409 Conflict`**: `{ "error": "A decision already exists." }`

### 3.8 `GET /api/eval` (Harness Health & Discovery)
* **Auth**: `x-api-key: <CREDITBENCH_API_KEY>` or `Authorization: Bearer <CREDITBENCH_API_KEY>`
* **Response `200 OK`**:
  ```json
  {
    "status": "ok",
    "service": "CreditSense",
    "model": "llama-3.3-70b-versatile",
    "retrievalTopK": 4,
    "timestamp": "2026-11-14T..."
  }
  ```

### 3.9 `POST /api/eval` (Direct Harness Execution)
* **Auth**: `x-api-key: <CREDITBENCH_API_KEY>` or `Authorization: Bearer <CREDITBENCH_API_KEY>`
* **Actions Supported**:
  1. `action: "extract"`:
     * Request: `{ "action": "extract", "documents": [{ "type": "PAYSLIP", "fileName": "...", "rawText": "..." }] }`
     * Response: `{ "action": "extract", "extracted": { ... }, "latencyMs": 412 }`
  2. `action: "retrieve"`:
     * Request: `{ "action": "retrieve", "query": "...", "k": 4 }`
     * Response: `{ "action": "retrieve", "query": "...", "chunks": [...], "latencyMs": 180 }`
  3. `action: "assess"`:
     * Request: `{ "action": "assess", "application": { ... }, "profile": { ... } }`
     * Response: `{ "action": "assess", "assessment": { ... }, "latencyMs": 1250 }`
  4. `action: "run"` (End-to-End):
     * Request: `{ "action": "run", "applicantName": "...", "amountRequested": 500000, "tenureMonths": 24, "purpose": "...", "documents": [...] }`
     * Response:
       ```json
       {
         "action": "run",
         "application": { ... },
         "extracted": { ... },
         "retrievedChunks": [ ... ],
         "assessment": { ... },
         "latencyMs": 2100
       }
       ```

---

## 4. Sources of Non-Determinism

1. **Unset LLM Temperature & Generation Seeds**:
   Neither `extractProfile` nor `assess` passes `temperature` or `seed` to `groq.chat.completions.create`. Model generations default to temperature $\approx 1.0$, producing variations across repeated runs with identical input.
2. **Dual-Execution Branching in Assessment**:
   `assess()` first uses `tool_choice: "auto"`. If the LLM generates tokens without populating tool call arguments, it triggers a second forced API call. This leads to non-deterministic execution paths and variable latency.
3. **Calculations in Free-Form Text**:
   The LLM calculates EMI, FOIR, and debt ratios entirely in prose. Without an exact mathematical calculator or interest rate constant, calculated numbers fluctuate and can contain arithmetic errors.
4. **SSE Streaming & Chunk Variations**:
   Network buffering and variable token packetization across HTTP SSE streams introduce non-deterministic timing when collecting streamed assessment output.
5. **RAG Vector Ties**:
   With only 5 chunks in the database and a small cosine distance range, subtle floating-point precision differences across environments or Cohere model updates can alter chunk rankings.
6. **Free-Text `policyRef`**:
   The `policyRef` field in findings is an unconstrained string generated by the LLM (e.g., "FOIR / debt-to-income ceiling" vs. "Debt to Income policy"), causing evaluation matching instability.

---

## 5. Security & Authorization Gaps

1. **IDOR on Document Upload**: `POST /api/applications/[id]` validates that the caller is logged in, but fails to check whether the application belongs to `user.id`. Any logged-in user can inject documents into another user's loan application.
2. **Missing Ownership Check on Extraction**: `POST /api/applications/[id]/extract` allows any authenticated user to trigger extraction on any application ID.
3. **Missing Ownership Check on Assessment**: `POST /api/applications/[id]/assess` allows any authenticated user to trigger assessment and update application status.
4. **Broken Access Control on Decisions**: `POST /api/applications/[id]/decision` does not check role or ownership. A standard `CREDIT_MANAGER` can make final approval decisions on applications assigned to other managers, bypassing RCU/Admin review.
5. **Direct Prompt Injection Vulnerability**:
   - `Document.rawText` is directly interpolated into the extraction prompt without boundary delimiters or escaping.
   - `app.applicantName` is directly interpolated into the assessment prompt (`Applicant: ${app.applicantName}`). An attacker can place system prompt overrides or jailbreaks inside the applicant name or document contents.

---

## 6. Audit of Briefing Assumptions (Section 1 vs Reality)

| Briefing Claim | Verified in Code | Discrepancies / Observations |
| :--- | :---: | :--- |
| **Stack**: Next.js 14 App Router, TypeScript, Prisma, Postgres + pgvector, NextAuth (JWT). | Yes | Exactly matches `package.json`, `prisma/schema.prisma`, and `src/lib/auth.ts`. |
| **LLM**: Groq openai/gpt-oss-120b via OpenAI SDK (`src/lib/anthropic.ts`). | Yes | File retains name `anthropic.ts` but instantiates `OpenAI` client pointing to Groq (migrated after Groq retired llama-3.3-70b-versatile on 16 Aug 2026). |
| **Embeddings**: Cohere embed-v4.0 (1024 dims). README out of date. | Yes | `src/lib/embeddings.ts` calls Cohere v2 embed API with `embed-v4.0`. README still mentions Voyage AI. |
| **Pipeline**: DRAFT → EXTRACTED → ASSESSED → APPROVED \| DECLINED. | Yes | Defined in `prisma/schema.prisma` enum `ApplicationStatus`. |
| **Documents**: Plain text (`Document.rawText`), no PDF/OCR. | Yes | Confirmed in schema and `POST /api/applications/[id]`. |
| **Extraction**: One forced tool call (`record_profile`), no validation, no temperature. | Yes | Confirmed in `src/lib/extraction.ts`. |
| **Retrieval**: Cosine search, top-k = 4 over 5 seed chunks. | Yes | Confirmed in `src/lib/rag.ts` and `prisma/seed.ts`. Top-k returns 4 out of 5 chunks. |
| **Assessment**: Streamed call, prose EMI/FOIR calculation, `citedPolicyIds` = all retrieved. | Yes | Confirmed in `src/lib/assessment.ts`. |
| **Applicant name**: Included in assessment prompt context. | Yes | Confirmed in `src/lib/assessment.ts` line 75: `Applicant: ${app.applicantName}`. |
| **Decisions**: `Decision.agreedWithAi` tracks agreement. | Yes | Confirmed in `src/app/api/applications/[id]/decision/route.ts`. |
| **Tests / CI / Tracing**: None exist. | Yes | No test suites, no GitHub Actions, no telemetry found. |
| **Authorization gaps**: In upload, extract, assess, decision routes. | Yes | Confirmed; only `GET /api/applications/[id]` enforces owner check. |
| **Evaluation Route Status**: "Phase 1 adds an evaluation entry point only." | Minor divergence | The evaluation route (`src/app/api/eval/route.ts`) was already authored and committed to `creditsense` in commit `abe9534`. CreditBench can immediately utilize it or refine it in Phase 1. |
| **Assessment execution**: "one streamed call" | Minor divergence | `src/lib/assessment.ts` contains a fallback mechanism: if the streamed `tool_choice: "auto"` call produces no tool arguments, it executes a second synchronous call to force `record_assessment`. |
