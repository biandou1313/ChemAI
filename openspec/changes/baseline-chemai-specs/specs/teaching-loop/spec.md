# Spec Delta

## Purpose

Defines ChemAI's core teaching closed loop: assignment distribution, grading, answer persistence, diagnosis feed-in, and student notification boundaries.

## ADDED Requirements

### Requirement: Business logic lives in service modules
Teaching-loop business logic MUST reside in service modules. Agent tools and external skill adapters MUST call those services and MUST NOT own persistence or policy decisions themselves.

#### Scenario: Adaptive assignment goes through assignment service
- **WHEN** an agent tool assigns adaptive practice
- **THEN** composition, persistence, batching, and notify hooks are performed by the assignment service, and the tool only adapts request/response shapes

### Requirement: Unified assignment interface
The system MUST provide a single assignment entrypoint that accepts targets plus a source of Adaptive, Bank, or Manual, and returns per-student results or a batch identifier for large target sets.

#### Scenario: Small cohort returns full results synchronously
- **WHEN** assignment targets five or fewer students
- **THEN** the system returns the full per-student assignment results in the same response

#### Scenario: Large cohort switches to batch processing
- **WHEN** assignment targets more than five students
- **THEN** the system returns a batch identifier and processes students asynchronously with per-student idempotency

### Requirement: Adaptive quality gate before release
Adaptive-generated items MUST pass the equation safety review path. On failure the system MAY regenerate once; if still failing, it MUST drop or replace the item and record the audit status truthfully.

#### Scenario: Failed adaptive item is not silently released
- **WHEN** an adaptive-generated question fails safety review even after one regeneration
- **THEN** the item is excluded or replaced and audit_status reflects the failure path

### Requirement: Grading center is the single write path for answers
All answer grading outcomes from online practice, OCR, manual entry, or chat capture MUST persist through a shared grading-center save path into student answers, with source tagging.

#### Scenario: Online practice submission persists via grading center
- **WHEN** a student submits an online practice answer
- **THEN** correctness handling and persistence go through grading-center APIs and create or update a student answer with source online

#### Scenario: Teacher override re-triggers diagnosis when required
- **WHEN** a teacher overrides an answer's correctness
- **THEN** the system stores the override reason and re-triggers diagnosis for that student as required by record type policy

### Requirement: Practice vs exam effective policy
Practice AI grades MAY take effect immediately and feed diagnosis, while remaining teacher-overridable. Exam grades MUST remain confirmation-gated before final effect where exam type requires confirmation.

#### Scenario: Practice grade feeds diagnosis without waiting for confirm
- **WHEN** a practice answer is graded by AI
- **THEN** the grade becomes effective for diagnosis without a separate confirmation step

#### Scenario: Exam grade waits for confirmation
- **WHEN** an exam answer is AI-graded under confirmation policy
- **THEN** the grade remains pending until teacher confirmation before finalizing exam effect

### Requirement: Student reachability after assignment
After successful assignment, the system MUST create a student-visible notification (inbox and/or badge signal) so the learner can discover the new work.

#### Scenario: Assigned practice creates student notification
- **WHEN** assignment completes for a student
- **THEN** that student receives an unread notification or badge update referencing the new practice task
