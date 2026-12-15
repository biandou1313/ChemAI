# Tasks

## 1. Dependency + export core

- [x] 1.1 Add `python-docx` to requirements and verify import in the project venv
- [x] 1.2 Implement `export_exam_to_docx` (A4, margins, title, seal line, type sections, with_answers modes) and verify unit tests for student vs teacher content markers

## 2. HTTP API + auth

- [x] 2.1 Implement `GET /api/question/export/{record_id}` streaming docx with `format`/`with_answers` query params and verify content-type / 400 on bad format
- [x] 2.2 Enforce JWT + owner/admin + non-empty exam and verify 401 / 403 / empty-exam rejection tests

## 3. Integration smoke

- [x] 3.1 Fixture exam with mixed question types → export both modes → verify section headings present and answers only in teacher mode
- [x] 3.2 Run focused export tests and verify all pass

## Workflow follow-up

- Archive `exam-paper-export` after apply + review; sync into `openspec/specs/`.
- Optional: PDF/`format=pdf`, HTML report §10.2, workbench download button.
- Align owner check with `ExamRecord.teacher_id` once `exam-bank-lifecycle` is applied.
