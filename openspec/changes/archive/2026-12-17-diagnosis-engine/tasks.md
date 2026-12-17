# Tasks

## 1. Model + migration

- [x] 1.1 Add `Student.barrier_last_updated` (nullable timestamptz) and `diagnosis_override_logs` (student_id, teacher_id, barrier_type, reason, created_at); Alembic revision; verify upgrade/downgrade on empty SQLite
- [x] 1.2 Confirm `ROLE_PERMISSIONS["diagnosis"]` teacher/admin update and student/parent deny; add/adjust unit tests if gaps

## 2. Rule Preclassify + Confidence Fusion + LLM

- [x] 2.1 Implement Doc §4.2 keyword Rule Preclassify (hint or uncertain, in-memory only); verify unit tests for concept/reading/expression hits and no-hit uncertain
- [x] 2.2 Implement LLM classifier adapter + offline stub; verify parse of barrier_type/confidence and reject illegal types
- [x] 2.3 Implement Confidence Fusion per ADR-0017 (same-type raise; conflict → LLM type + lowered confidence + needs_review); verify unit tests for agree/conflict cases
- [x] 2.4 Implement batch select (wrong + null barrier, cap 10) + concurrent pipeline + persist final barrier_type only; verify analyzed/failed counts and needs_review flags with stub LLM

## 3. Profile, override, HTTP

- [x] 3.1 Implement profile aggregation into `barrier_profile_json` (three keys, sum≈1) + `barrier_last_updated`; verify unit tests
- [x] 3.2 Implement teacher override (profile rewrite + reason log; authoritative final state); verify unit tests
- [x] 3.3 Mount `/api/diagnosis` (`POST /run-llm/{exam_id}`, `GET /barrier/{class_id}/{exam_id}`, `PUT /override/{student_id}`); verify 401 without token
- [x] 3.4 Wire permissions + school/class scope; verify teacher success paths and student 403 on mutate

## 4. Integration smoke

- [x] 4.1 Fixture exam with undiagnosed wrongs → run-llm (rules+LLM+fusion) → GET barrier → override; verify types, needs_review on conflict stub, and profile JSON
- [x] 4.2 Run focused diagnosis pytest + auth smoke offline (stub LLM); verify all pass

## Workflow follow-up

- Archive `diagnosis-engine` after apply + review; sync `barrier-diagnosis` (plus teaching-data-model / auth-rbac deltas) into `openspec/specs/`.
- Follow-up: confidence/rule-hint persistence, BarrierConfig triggers, pure-rule degrade, diagnosis UI, learning-plan APIs, OCR ingest, Agent tool, Doc 27 wiring.
