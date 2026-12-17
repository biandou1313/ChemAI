# Proposal

## Why

Doc 26’s differentiation is root-cause barrier diagnosis (`concept` / `reading` / `expression`) via Rule Preclassify → LLM → Confidence Fusion, but `diagnosis_service.py` is empty and no `/api/diagnosis` routes exist. Grill-with-docs aligned the slice to expand this change (not a second change): keyword rules + LLM + fusion per ADR-0017, without waiting for OCR UI or adaptive practice.

## What Changes

- Implement the diagnosis pipeline: keyword Rule Preclassify (in-memory) → LLM analysis → Confidence Fusion → persist final `StudentAnswer.barrier_type` → aggregate `Student.barrier_profile_json`.
- Apply ADR-0017 fusion: final type follows LLM; same-type may raise confidence; type conflict lowers confidence and flags `needs_review`. Confidence and rule hints are **not** persisted in this slice.
- Expose authenticated APIs: `POST /api/diagnosis/run-llm/{exam_id}`, `GET /api/diagnosis/barrier/{class_id}/{exam_id}`, `PUT /api/diagnosis/override/{student_id}` (override is authoritative final state).
- Model/migration: `barrier_last_updated` on Student; `diagnosis_override_logs` for override reasons.
- Fixture/seed undiagnosed wrong answers (OCR ingest out of scope).
- Explicitly out of scope: BarrierConfig-driven diagnosis triggers, confidence/rule-hint DB columns, diagnosis frontend, learning-plan APIs, Agent `diagnose_barrier`, real-time single-answer diagnosis, Doc 27 wiring, pure-rule offline degrade beyond empty/fail when LLM is required.

## Capabilities

### New Capabilities

- `barrier-diagnosis`: Batch barrier diagnosis with Rule Preclassify, LLM, Confidence Fusion, profile aggregation, class distribution read, teacher override, JWT/RBAC-gated HTTP surface.

### Modified Capabilities

- `teaching-data-model`: Persist student barrier profile JSON and last-updated timestamp required by diagnosis aggregation.
- `auth-rbac`: Ensure `/api/diagnosis` stays off the public whitelist; diagnosis mutate/read enforce the matrix.

## Impact

- Code: `app/services/diagnosis_service.py`, new `app/api/diagnosis.py` + `main.py` mount, Alembic for profile timestamp + override logs, tests under `tests/`.
- Docs: CONTEXT Confidence Fusion / Rule Preclassify; ADR-0017.
- Deps: existing LLM/HTTP stack; stub LLM for offline pytest.
- Data: `student_answers`, `students`, override log table; no Chroma.
- Depends on ExamRecord/Question/StudentAnswer/Student and JWT RBAC (`diagnosis` already in ROLE_PERMISSIONS).
