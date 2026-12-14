# Design

## Context

See proposal.md — Why. Doc 24 §8 locks collection name, KP chunk ids, two-layer retrieve, DashScope embed + MD5 fallback, smart rebuild, and incremental sync after bank import. Codebase has `chromadb` in requirements only; no service yet. Sibling change `exam-bank-lifecycle` owns bank HTTP; this change owns the vector module and a callable upsert/retrieve API.

## Goals / Non-Goals

**Goals:**

- Service module for embed, upsert, rebuild, two-layer search.
- Config for `CHROMA_DB_PATH` / embed model; offline test mode.
- Thin authenticated HTTP for similar-question search (teacher/admin).
- Hook function(s) bank/Agent can call for incremental sync.

**Non-Goals:**

- GraphRAG (Doc 40), web search layer, generate RAG injection UI, historical JSON loader, export, frontend.

## Decisions

1. **Module layout** — `app/services/question_vector_service.py` (or `vector_search_service.py`) owns Chroma client lifecycle; optional thin `app/core/chroma.py` for settings. Pure embed helpers may live beside it.  
   _Alt:_ Agent-owned Chroma — rejected; ADR-0012 services own logic.

2. **HTTP** — `GET /api/question/similar` (or `/search`) with KP/keyword query params + limit; permission `question` read. Keep under question router; not whitelisted.  
   _Alt:_ Only library API — rejected; workbench/Agent need a stable surface.

3. **Test mode** — Env flag forces MD5 embedder and ephemeral/temp Chroma path in pytest.  
   _Alt:_ Mock entire service — weaker; prefer real Chroma PersistentClient on temp dir.

4. **Sync contract** — Export `upsert_question_chunks(question, kps)` and `build_index_from_questions(iterable)` for bank import to call. Do not block this change on bank apply order; provide no-op-safe imports.

5. **Id stripping** — Search results MUST collapse `{qid}::kp-n` to unique question ids before returning to callers.

6. **RAG inject helper** — Optional pure function formatting Top hits for LLM prompts (≥3 hits → up to 5); used later by generate. Include if cheap; otherwise defer to generate change.

## Risks / Trade-offs

- **[Risk] No DashScope key in CI** → Mitigation: MD5 fallback mandatory in tests.
- **[Risk] Bank apply not merged yet** → Mitigation: unit-test upsert with in-memory/fixture questions; wire import hook in bank tasks or a tiny follow-up PR.
- **[Risk] Empty KP list** → Mitigation: single chunk `::kp-0` from stem-only embed text so every question remains searchable.
- **[Trade-off] Not implementing web-search layer** → Keyword+vector only until Agent phase.

## Migration Plan

- Create Chroma directory on first use; no SQL migration.
- Rollback: delete service/router; wipe Chroma path if needed.

## Open Questions

- None blocking; exact query param names can match OpenAPI during apply.
