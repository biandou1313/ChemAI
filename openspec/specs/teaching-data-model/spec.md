# teaching-data-model Specification

## Purpose

Defines ChemAI teaching persistence: exams, questions, answers, knowledge points, review tasks, warnings, and question sets scoped under the school organization hierarchy.

## Requirements

### Requirement: Exam and question belong to class scope
ExamRecord MUST belong to a Class. Questions associated with an exam MUST remain queryable only within that class's school isolation rules for staff without cross-school admin rights.

#### Scenario: Exam created for a class
- **WHEN** a teacher creates an ExamRecord for an assigned class
- **THEN** the exam is stored with that class_id and participates in school-scoped queries

### Requirement: Student answers link student question and exam
StudentAnswer MUST reference Student, Question, and ExamRecord (or equivalent practice context) and MUST store correctness and barrier label fields required by diagnosis.

#### Scenario: Answer recorded
- **WHEN** a student submits an answer for a question in an exam
- **THEN** a StudentAnswer row links those entities and records correctness

### Requirement: Review and warning attach to student
ReviewTask and WarningLog MUST reference Student and MUST NOT expose other students' rows to parent or peer student sessions.

#### Scenario: Parent cannot read unrelated review tasks
- **WHEN** a parent requests review data for a student they are not bound to
- **THEN** the system denies access

### Requirement: Student barrier profile persistence
Student records MUST persist a three-key barrier profile (concept, reading, expression) as structured JSON suitable for diagnosis aggregation, and MUST record when that profile was last updated by diagnosis or teacher override.

#### Scenario: Profile keys present after diagnosis aggregate
- **WHEN** diagnosis aggregation updates a student who has diagnosed wrong answers
- **THEN** the student row stores a barrier profile containing concept, reading, and expression and a last-updated timestamp
