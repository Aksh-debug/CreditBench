# Phase 0 Notes: CreditSense Codebase Analysis

## 1. What Was Built (in Beginner-Friendly Language)
In Phase 0, no application code was modified. Instead, we performed a comprehensive technical audit of the target application, **CreditSense**, located at `../creditsense`. We examined its database models, API handlers, LLM extraction routines, vector search implementation, and underwriting prompts. All findings, API schemas, sources of non-determinism, and security vulnerabilities were documented in `docs/creditsense-findings.md`.

---

## 2. How to Inspect or Verify It
1. Inspect the findings report:
   ```bash
   cat docs/creditsense-findings.md
   ```
2. Cross-reference with the CreditSense codebase in `../creditsense`:
   - Data models: `../creditsense/prisma/schema.prisma`
   - Policy seed: `../creditsense/prisma/seed.ts`
   - Extraction logic: `../creditsense/src/lib/extraction.ts`
   - Vector search (RAG): `../creditsense/src/lib/rag.ts`
   - LLM underwriting assessment: `../creditsense/src/lib/assessment.ts`
   - API endpoints: `../creditsense/src/app/api/`

---

## 3. New Concepts Explained

* **pgvector**: An extension for PostgreSQL that allows storing numerical vectors (embeddings) and searching them using vector similarity (such as cosine distance) directly in the database alongside regular tables.
* **Extraction via Forced Tool-Use**: Rather than asking the LLM to output free-form text or JSON and attempting to parse it with regex, the application defines a JSON schema tool (`record_profile`) and forces the LLM to invoke that tool.
* **Retrieval-Augmented Generation (RAG)**: A pattern where user queries are transformed into vector embeddings, matched against stored policy chunk embeddings, and the top matching chunks are inserted into the prompt to provide real context to the LLM.
* **Server-Sent Events (SSE)**: A lightweight HTTP streaming standard that allows a web server to continuously push data chunks (like generated reasoning words) to the browser in real time over a single connection.
* **Non-Determinism in LLMs**: LLMs generate responses by predicting probability distributions over possible next tokens. Without pinning parameters like `temperature` (randomness) or setting a random `seed`, identical inputs can yield different text or recommendations on repeated executions.
* **IDOR (Insecure Direct Object Reference)**: A security flaw where an API endpoint accepts an object ID (e.g. an application ID) from the client and performs an action without verifying that the logged-in user actually owns or has permission to modify that object.

---

## 4. Known Limitations & Next Steps
* Phase 0 was an analysis and reporting phase; no Python runtime or test harness is scaffolded yet.
* CreditBench itself does not yet have dependencies installed or a test suite.
* In Phase 1, we will set up the foundational CreditBench Python project structure, verify the CreditSense evaluation route, and establish the communication bridge.
