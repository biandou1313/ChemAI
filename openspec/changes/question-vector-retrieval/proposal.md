# Proposal

## Why

Similar-question search and RAG grounding in Doc 24 depend on ChromaDB `exam_questions` with per-knowledge-point chunks. `chromadb` is already in requirements, but no service, config, sync hooks, or retrieval API exist. `exam-bank-lifecycle` deliberately deferred this; Phase-3 needs the vector layer before generate/Agent bank tools can inject true RAG context.

## What Changes

- Add a question vector retrieval service: PersistentClient collection `exam_questions`, DashScope embedding with MD5 pseudo-vector fallback for tests, dimension-guard rebuild.
- Index strategy: one vector per KP (`{question_id}::kp-n`) with Doc24 embed-text shape.
- Two-layer retrieve: keyword/KP overlap Top-20 → Chroma Top-K; degrade to keyword-only if Chroma fails.
- Startup/smart rebuild + incremental upsert API callable after bank import / save_to_bank (hooks ready even if Agent tools land later).
- Authenticated search surface for teachers (service + thin HTTP aligned with historical/similar search intent).
- Explicitly out of scope: Doc 40 full GraphRAG loop, MiMo web supplement polish, AI generate HTTP, Word export, Milvus, historical JSON file loader (may feed index later), workbench UI wiring.

## Capabilities

### New Capabilities

- `question-vector-retrieval`: Chroma indexing, embedding fallback, two-layer similar-question retrieval, sync/rebuild behavior, teacher-authenticated search access.

### Modified Capabilities

- (none) — `exam-bank` import sync is a consumer hook; requirement text for bank CRUD stays in `exam-bank-lifecycle`. This change documents the upsert contract the bank layer will call.

## Impact

- Code: new service module(s) under `app/services/` (and optional `app/core` Chroma settings), thin router if HTTP is exposed, tests with MD5/offline mode.
- Deps: existing `chromadb`; DashScope key optional with fallback.
- Data: on-disk Chroma under configured path (default under `data/`).
- Depends on Questions + knowledge point tags existing; full bank import sync completes when `exam-bank-lifecycle` apply lands.
