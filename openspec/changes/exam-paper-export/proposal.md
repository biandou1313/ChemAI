# Proposal

## Why

Doc 24 requires teachers to download an ExamRecord as Word (student or teacher answer key). No `export_exam_to_docx`, download route, or docx dependency wiring exists. `exam-bank-lifecycle` deferred export; after exams can be composed/published, teachers still need printable papers.

## What Changes

- Implement `export_exam_to_docx` per Doc 24 §10.1 (A4 margins, SimSun body, typed sections 一–五, seal line, `with_answers` student vs teacher styling).
- Expose `GET /api/question/export/{record_id}?format=docx&with_answers=true|false` returning a downloadable document stream.
- Authorize: authenticated teacher/admin; only exam owner (or admin) may export; exam must exist and have ≥1 question.
- Add `python-docx` (or agreed library) to requirements if missing.
- Explicitly out of scope: HTML analytics report §10.2, PDF engine polish (optional follow-up), Chroma/RAG, finalize/results, student-facing download, frontend button wiring (may land later).

## Capabilities

### New Capabilities

- `exam-paper-export`: Word export of an ExamRecord’s questions with student/teacher modes and authenticated download API.

### Modified Capabilities

- (none required) — consumes ExamRecord/Question from teaching model; ownership rules align with ADR-0016 / exam-lifecycle without changing those requirement texts here. If apply lands before lifecycle, export still reads existing exam_id associations.

## Impact

- Code: export helper under `app/services/`, route on `app/api/question.py` (or exam router), tests with fixture exams.
- Deps: `python-docx`; fonts may fall back on CI without SimSun.
- Depends on ExamRecord + Questions linked via `exam_id` (from lifecycle apply or test fixtures).
