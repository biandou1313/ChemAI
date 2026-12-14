# Design

## Context

See proposal.md — Why. Observed: `QuestionSet`/`ExamRecord`/`Question` in `app/domain/teaching/models.py` lack owner/publish columns; `app/api/exam.py`, `exam_service.py`, `app/models/bank.py` are stubs; `question.py` has audit only. Grill + ADR-0015/0016 lock 1:1 exam ownership, Publish Gate, delete-detach, freeze after publish. Doc 24 API shapes inform routes; REST naming may normalize verbs (`POST /api/exam` vs `/create`) without changing behavior contracts.

**Constraint:** Current `Question.audit_status` column default is `passed` — incompatible with Publish Gate; this change MUST default new rows to a non-releasable value (e.g. `pending`).

## Goals / Non-Goals

**Goals:**

- Alembic + model fields for set ownership/preset and exam creator/publish metadata.
- Service-layer exam-bank + exam lifecycle + thin question create; thin FastAPI routers.
- RBAC matrix: `exam_bank` + `exam` publish/update/delete.
- Pytest coverage for ownership, attach exclusivity, publish gate, delete detach.

**Non-Goals:**

- Historical papers, Chroma, format-questions, finalize/results, export, Agent tools, student practice list, frontend wiring, unpublish, M:N exam-question.

## Decisions

1. **Service modules** — `exam_bank_service` (sets/items/import/delete), `exam_service` (CRUD/attach/publish/delete), `question_service` (create + persist audit disposition). Routers: `app/api/exam_bank.py`, fill `exam.py` / `question.py`. Logic not in Agent tools.  
   _Alt:_ One mega-service — rejected; bank vs lifecycle permissions differ.

2. **API surface (behavior-first)** —  
   - `POST/GET /api/exam-bank/exam-sets`, `GET/DELETE .../{id}`, membership add/remove, `POST .../import-questions`  
   - `POST/GET /api/exam`, `POST/DELETE /api/exam/{id}/questions`, `POST /api/exam/{id}/publish`, `DELETE /api/exam/{id}`  
   - `POST /api/exam/{id}/questions` body: `{ question_ids: [] }` and/or `{ set_id }`  
   - `POST /api/question` create  
   Prefer plural REST over Doc24 `/create` verb paths; map Doc fields (`name`→`title` on ExamRecord).  
   _Alt:_ Exact Doc24 paths — acceptable if already referenced; pick one style in implementation and document in OpenAPI.

3. **Audit → Question** — Create sets `audit_status=pending`. Persist releasable disposition via `POST /api/question/{id}/audit` that runs existing equation audit on supplied equation(s) **or** accepts a validated overall from the existing audit report shape and writes `audit_status` + `audit_report_json`. Publish Gate treats only explicit releasable values (e.g. `passed`) as OK; `pending`/`blocked`/empty fail.  
   _Alt:_ Trust client-only audit_status on create — weaker; still allow optional write of report after server-side audit when equation provided.

4. **Ownership checks** — Resolve Teacher from Account; compare `QuestionSet.teacher_id` / `ExamRecord.teacher_id`; admin bypass. School isolation: exam's class must belong to teacher's school (reuse existing org patterns from auth tests).

5. **Publish metadata** — Flat columns `published_at`, `question_count`; reuse `participant_count` for roster size at publish. Do not introduce `question_stats` JSON.  
   _Alt:_ Doc24 blob — rejected per grill.

6. **Attach conflicts** — If any question in a set import is already on another exam, fail the request (atomic) with a clear error listing conflicting ids — no partial steal.  
   _Alt:_ Skip conflicts — rejected; silent partial attach is surprising.

7. **Status enum** — Keep string status values aligned with CONTEXT (`Draft`, `Published`, …). Do not auto-transition to `AddingQuestions`.

## Risks / Trade-offs

- **[Risk] Default `passed` on existing DB rows** → Mitigation: migration changes server default for new rows; treat historical `passed` as releasable; document that seed/fixture exams must set pending when testing gate.
- **[Risk] Roster query for participant_count incomplete** → Mitigation: count students in class; if zero, still allow publish with 0 (teacher empty class).
- **[Risk] Frontend still mock** → Mitigation: backend tests are acceptance; UI wire-up is follow-up.
- **[Trade-off] 1:1 exam ownership** → Simpler delete/publish; multi-exam needs later ADR.

## Migration Plan

1. Alembic revision: add QuestionSet columns; ExamRecord `teacher_id`, `published_at`, `question_count`; alter Question `audit_status` default to `pending`.
2. Deploy API + permissions together.
3. Rollback: reverse revision; unmount routers.

## Open Questions

- None material for specs/tasks; exact OpenAPI field names can follow Doc24 aliases in serializers without changing requirements.
