# Design

## Context

See proposal.md — Why. Grill-with-docs aligned Doc 26 to: Rule Preclassify → LLM → Confidence Fusion (ADR-0017) → persist type → aggregate profile. Codebase still has empty `diagnosis_service.py`; models already have `StudentAnswer.barrier_type` and `Student.barrier_profile_json`. Upstream OCR does not write answers; fixtures seed wrongs.

## Goals / Non-Goals

**Goals:**

- Service-owned pipeline (ADR-0012): preclassify → LLM → fusion → persist → aggregate.
- Thin FastAPI router under JWT + `require_permission("diagnosis", ...)`.
- Offline stub LLM; unit tests for keyword rules and fusion conflict cases.
- Alembic: `barrier_last_updated` + `diagnosis_override_logs`.

**Non-Goals:**

- BarrierConfig thresholds gating diagnosis; confidence/rule-hint columns; frontend; learning plans; Agent tool; OCR ingest; Doc 27; pure-rule production degrade as a full substitute for LLM when the batch requires LLM.

## Decisions

1. **Field naming** — Keep `Student.barrier_profile_json`; add `barrier_last_updated`. Do not rename Student profile to Doc’s `barrier_type` (collides with answer enum).  
   _Alt:_ Rename to Doc — rejected.

2. **Module layout** — `app/services/diagnosis_service.py` owns rules, LLM adapter, fusion, aggregate, override; `app/api/diagnosis.py` is thin. Keyword lists as data/constants beside the service.  
   _Alt:_ Logic in router — rejected.

3. **Rule Preclassify** — Doc §4.2 keyword lists; output hint or uncertain; **in-memory only** (no `rule_hint` column). Does not read `BarrierConfig`.  
   _Alt:_ Persist rule hint — deferred.

4. **LLM adapter** — Sync HTTP + ThreadPoolExecutor (max_workers 5); batch cap 10; stub in tests. Temperature 0.3 / max_tokens 2000 when live.  
   _Alt:_ asyncio-only — deferred.

5. **Confidence Fusion (ADR-0017)** — Final type = LLM; same type may raise confidence; different types → lower confidence + `needs_review`. Bands: ≥0.8 adopt; 0.7–0.8 adopt with attention; below 0.7 needs_review. **Do not** persist Confidence.  
   _Alt:_ Persist confidence now — rejected for this slice (Doc §6.2 + grill).

6. **Override** — Rewrite profile to 1.0 on chosen type; log reason in `diagnosis_override_logs`; override is authoritative (no stale needs_review emphasis on overridden profile).  
   _Alt:_ No reason log — rejected.

7. **Fixtures** — Tests create `is_correct=False`, `barrier_type=NULL` answers; no OCR.

8. **GET aggregation** — Exam-scoped diagnosed wrongs first; else fall back to `barrier_profile_json` (Doc §10.1).

## Risks / Trade-offs

- **[Risk] No OCR answers** → Fixtures/seed helper.
- **[Risk] LLM unavailable in CI** → Stub provider; failed_count without crashing batch.
- **[Risk] needs_review not durable across restarts** → Accept until confidence column; document in API.
- **[Trade-off] No BarrierConfig in diagnosis** → Clearer domain boundary; practice alerts stay separate.

## Migration Plan

- Alembic: `students.barrier_last_updated`; `diagnosis_override_logs`.
- Rollback: drop column/table; remove router/service.

## Open Questions

- None blocking; keyword list may be copied from Doc §4.2 during apply.
