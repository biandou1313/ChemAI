# Spec Delta

## Purpose

Defines teacher QuestionSet (exam-bank) behavior: create and manage sets, membership of Questions, preset and ownership visibility, and delete rules that keep Question rows.

## ADDED Requirements

### Requirement: Teacher can create and list owned QuestionSets
Authenticated teachers (and admins) MUST be able to create a QuestionSet with a name and optional region/year/description, owned by the creating teacher. List MUST return the caller's non-preset sets plus system presets visible to teachers in the school. Students and parents MUST NOT create or list teacher-owned sets via these APIs.

#### Scenario: Teacher creates a set
- **WHEN** a teacher creates a QuestionSet with a valid name
- **THEN** the set is stored with that teacher as owner and appears in their list

#### Scenario: Student cannot create a set
- **WHEN** a student calls the create QuestionSet endpoint
- **THEN** the system denies the request (401/403)

### Requirement: QuestionSet membership by question id
Teachers MUST be able to add existing Questions to a set they own (and remove membership) by question id without deleting the Question row. Import into a set MUST accept one or more existing question ids. Duplicate membership in the same set MUST be rejected or treated as idempotent without creating a second item.

#### Scenario: Import questions into a set
- **WHEN** the owning teacher imports valid question ids into their set
- **THEN** QuestionSetItems link those questions and the Questions remain queryable independently

#### Scenario: Unlink question from set
- **WHEN** the owning teacher removes a question from the set
- **THEN** the QuestionSetItem is deleted and the Question row remains

### Requirement: Preset sets are read-only and non-deletable
System preset QuestionSets MUST be readable by teachers but MUST NOT be deleted or have membership mutated by non-admin teacher flows in this capability. Delete of a non-preset set MUST remove the set and its items only and MUST NOT delete Question rows.

#### Scenario: Delete non-preset set keeps questions
- **WHEN** the owning teacher deletes a non-preset QuestionSet that contains items
- **THEN** the set and items are removed and the referenced Questions still exist

#### Scenario: Delete preset rejected
- **WHEN** a teacher attempts to delete a system preset QuestionSet
- **THEN** the system rejects the delete

### Requirement: Exam-bank APIs require authentication and exam_bank permission
Exam-bank routes under `/api/exam-bank` MUST NOT be on the public auth whitelist. Mutating operations MUST require `exam_bank` create/update/delete permission as applicable; reads MUST require `exam_bank` read.

#### Scenario: Unauthenticated exam-bank call
- **WHEN** a client calls `/api/exam-bank/exam-sets` without a Bearer token
- **THEN** the system responds 401
