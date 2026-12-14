# Spec Delta

## Purpose

Defines authenticated Word export of an ExamRecord paper in student or teacher (with answers) mode according to Doc 24 layout rules.

## ADDED Requirements

### Requirement: Word export download API
The system MUST provide `GET /api/question/export/{record_id}` that returns a Word document for the given ExamRecord. Query parameter `format=docx` MUST be supported. Query parameter `with_answers` MUST select student mode (`false`: no answers) vs teacher mode (`true`: answers and analysis included with a teacher-version marker).

#### Scenario: Student version omits answers
- **WHEN** an authorized teacher exports an exam with `with_answers=false`
- **THEN** the document download succeeds and answer/analysis content is not included as teacher annotations

#### Scenario: Teacher version includes answers
- **WHEN** an authorized teacher exports an exam with `with_answers=true`
- **THEN** the document includes answers and analysis and is marked as the answer-key version

### Requirement: Document structure follows exam layout rules
Exported documents MUST use A4 page size with Doc24 margins, a centered title using the exam name, a seal/info line (name/class/score), and questions grouped by type into the five labeled sections (choice, fill, calc, experiment, inference) when those types are present.

#### Scenario: Mixed types produce section headings
- **WHEN** an exam contains both choice and fill questions
- **THEN** the document contains the corresponding section headings and ordered items under each

### Requirement: Export authorization and preconditions
Export MUST require Bearer authentication and MUST NOT be on the public whitelist. Only the owning teacher or admin MUST be allowed to export. Export MUST reject missing exams and exams with zero questions.

#### Scenario: Unauthenticated export rejected
- **WHEN** a client calls the export endpoint without a Bearer token
- **THEN** the system responds 401

#### Scenario: Empty exam rejected
- **WHEN** an authorized teacher exports an ExamRecord that has no associated Questions
- **THEN** the system rejects the export

#### Scenario: Non-owner rejected
- **WHEN** a different teacher attempts to export an exam they do not own
- **THEN** the system denies the request
