# Tasks

## 1. Model + migration + RBAC

- [x] 1.1 Extend `QuestionSet` / `ExamRecord` / `Question` models (owner, preset, publish metadata, `audit_status` default `pending`) and add Alembic revision; verify upgrade/downgrade against empty SQLite
- [x] 1.2 Extend `ROLE_PERMISSIONS` with `exam_bank` create/read/update/delete and `exam` update/delete/publish; verify unit tests for teacher allow / student deny

## 2. Question create + audit persist

- [x] 2.1 Implement `question_service` create (non-releasable default) and verify unit/API tests for create + student 403
- [x] 2.2 Persist audit disposition onto Question (reuse equation audit / report write-back) and verify pending→passed/blocked tests that Publish Gate can consume

## 3. Exam-bank service + API

- [x] 3.1 Implement QuestionSet CRUD + ownership/preset rules in service and verify tests: create/list, preset non-delete, delete set keeps Questions
- [x] 3.2 Implement import/unlink by question id and verify membership tests + duplicate handling
- [x] 3.3 Mount `/api/exam-bank` router with JWT + `exam_bank` permissions and verify 401 without token

## 4. Exam lifecycle service + API

- [x] 4.1 Implement create/list Draft exam with `teacher_id` and verify owner-scoped tests + school/class isolation smoke
- [x] 4.2 Implement add/remove questions and set_id import (atomic conflict on other-exam association) and verify exclusivity + Published reject tests
- [x] 4.3 Implement Publish Gate (`published_at`, `question_count`, `participant_count`) and verify empty/unaudited/blocked fail and releasable succeed
- [x] 4.4 Implement Draft-only delete (detach `exam_id`) and verify Published delete rejected + Questions retained
- [x] 4.5 Mount/fill `/api/exam` routes with permissions and verify non-owner publish/delete denied

## 5. Integration smoke

- [x] 5.1 End-to-end pytest: create question → audit → set import → create exam → attach → publish → delete draft path; verify statuses and row retention
- [x] 5.2 Run focused pytest for new tests + existing auth/teaching smoke and verify all pass

## Workflow follow-up

- Archive `exam-bank-lifecycle` and sync `exam-bank` / `exam-lifecycle` (plus teaching-data-model / auth-rbac deltas) into `openspec/specs/` after apply + review.
- Follow-up: wire teacher workbench Tab2/Tab4 to these APIs.
- Follow-up: historical papers, Chroma, finalize/results, Agent bank tools, unpublish, M:N or copy-on-assign.
