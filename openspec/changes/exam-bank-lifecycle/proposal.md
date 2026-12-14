# Proposal

## Why

Teacher workbench Tab2/Tab4 and Doc 24 exam-bank/exam APIs have models but no services or routers. Phase-3 on `feat/exam-bank` needs a backend slice so teachers can persist questions, organize QuestionSets, and take an ExamRecord from Draft through Publish Gate—without historical papers, Chroma, finalize, or student practice lists.

## What Changes

- Extend teaching models (Alembic): QuestionSet ownership/preset fields; ExamRecord creator + `published_at` / `question_count`; keep single `Question.exam_id` (ADR-0015).
- Thin create Question API plus exam-bank and exam lifecycle HTTP APIs under JWT/RBAC (`exam_bank` resource; `exam` publish/update/delete).
- Services own create/set/exam/publish/delete rules (Publish Gate + Draft-only delete + freeze after Published per ADR-0016).
- Attach questions by id; optional exam attach from QuestionSet (`set_id` → items).
- Explicitly out of scope: historical/papers JSON, Chroma sync, format-questions, finalize/results, Word/PDF export, Agent `save_to_bank`/`delete_bank`, student practice-list consumption, multi-exam join/copy, unpublish.

## Capabilities

### New Capabilities

- `exam-bank`: Teacher-owned QuestionSet CRUD, items membership, preset/non-deletable rules, import-by-question-id, school-safe visibility.
- `exam-lifecycle`: Create/list ExamRecord, add/remove questions (Draft), Publish Gate, frozen Published list, Draft delete (detach only), minimal Question create for the write path.

### Modified Capabilities

- `teaching-data-model`: Persist creator/ownership and publish metadata columns required by bank/lifecycle (without changing school-isolation intent).
- `auth-rbac`: Add `exam_bank` resource actions and `exam` update/delete/publish (and question create as needed); keep `/api/exam-bank` and exam mutate routes off the public whitelist.

## Impact

- Code: `app/domain/teaching/models.py`, Alembic revision, `app/services/` (question/exam/exam_bank), `app/api/` routers + `main.py` mount, `app/auth/permissions.py`, tests under `tests/`.
- Docs: `CONTEXT.md` (already updated); ADR-0015 / ADR-0016.
- Frontend: workbench can wire later; this change is backend-first.
- Depends on existing JWT/RBAC and equation audit for releasable audit disposition on Question.
