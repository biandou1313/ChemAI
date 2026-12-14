# ocr-data-model Specification

## Purpose

Defines ChemAI OCR grading persistence: upload sessions, per-student submissions, and grading tasks tied to exams and classes without bypassing authentication.

## Requirements

### Requirement: Upload session tracks sheet batches
UploadSession MUST track teacher-uploaded answer-sheet batches through defined lifecycle states including uploaded, processing, completed or failed, and degradation-in-progress when applicable.

#### Scenario: Session moves to processing
- **WHEN** a teacher starts grading on an uploaded batch
- **THEN** the UploadSession status becomes processing (or equivalent documented state)

### Requirement: Submission and grading task link exam context
StudentSubmission and GradingTask MUST reference the owning ExamRecord and Class (and Student where applicable) so school and class isolation remain enforceable.

#### Scenario: Submission cannot cross schools
- **WHEN** a teacher from school A requests a StudentSubmission belonging to school B
- **THEN** the system denies access

### Requirement: OCR API paths are authenticated
OCR HTTP routes MUST NOT be on the auth middleware whitelist; callers MUST present a valid access token and required permissions.

#### Scenario: OCR without token
- **WHEN** a client calls an OCR API path without a Bearer token
- **THEN** the system responds 401
