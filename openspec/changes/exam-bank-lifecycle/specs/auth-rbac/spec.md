# Spec Delta

## ADDED Requirements

### Requirement: exam_bank and exam publish actions in ROLE_PERMISSIONS
The ROLE_PERMISSIONS matrix MUST include an `exam_bank` resource with at least create, read, update, and delete actions for `admin` and `teacher`. The `exam` resource MUST include update, delete, and publish actions for `admin` and `teacher` (in addition to existing create/read). The `question` resource MUST allow create and read for `admin` and `teacher` as needed for minimal question create. Students and parents MUST NOT receive exam_bank mutate or exam publish permissions.

#### Scenario: Teacher allowed exam publish permission check
- **WHEN** permission is evaluated for a teacher on resource exam action publish
- **THEN** the matrix allows the action

#### Scenario: Student denied exam_bank create
- **WHEN** permission is evaluated for a student on resource exam_bank action create
- **THEN** the matrix denies the action

### Requirement: Exam-bank and exam mutate paths stay off whitelist
Routes under `/api/exam-bank` and mutating `/api/exam` and `/api/question` create MUST remain outside the unauthenticated whitelist and MUST enforce Bearer auth plus explicit permission checks.

#### Scenario: Exam-bank without token
- **WHEN** a client calls an `/api/exam-bank` path without authentication
- **THEN** the system responds 401
