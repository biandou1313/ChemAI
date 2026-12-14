# Spec Delta

## Purpose

Defines ExamRecord lifecycle from Draft through Publish Gate, question attach/detach under single-exam ownership, minimal Question create, and Draft-only delete without destroying Question rows.

## ADDED Requirements

### Requirement: Teacher can create a Draft ExamRecord for a class
Authenticated teachers (and admins) MUST be able to create an ExamRecord for a class in their school with title (or equivalent name) and optional exam_date/exam_type. The creating teacher MUST be stored as owner. New exams MUST start in `Draft`.

#### Scenario: Create draft exam
- **WHEN** a teacher creates an exam for an assigned class with a title
- **THEN** an ExamRecord is stored as Draft owned by that teacher

### Requirement: Minimal Question create for the write path
Teachers MUST be able to create a Question with stem and provenance fields via an authenticated question create API. Newly created Questions MUST start with a non-releasable audit disposition (not treated as publishable) until an explicit releasable audit is recorded. Creating a Question MUST NOT require an exam id.

#### Scenario: Create question starts non-releasable
- **WHEN** a teacher creates a Question with a stem
- **THEN** the Question is persisted and is not considered releasable for Publish Gate until audit disposition is releasable

### Requirement: Draft exam question membership is exclusive
While an ExamRecord is `Draft`, its owner MUST be able to add Questions by id or by importing all items from an owned QuestionSet (`set_id`). Add MUST set the Question's single exam association to this exam. Add MUST fail if the Question is already associated with a different exam. Remove MUST clear the exam association only and MUST NOT delete the Question. After `Published`, add and remove MUST be rejected.

#### Scenario: Attach free question to draft
- **WHEN** the owning teacher adds a Question with no exam association to a Draft exam
- **THEN** the Question becomes associated with that exam

#### Scenario: Attach already-owned question rejected
- **WHEN** the owning teacher adds a Question that is already associated with another exam
- **THEN** the system rejects the attach

#### Scenario: Import set into draft exam
- **WHEN** the owning teacher attaches a QuestionSet they own to a Draft exam
- **THEN** each free item Question is associated with the exam (already-associated items fail or are reported per API error contract without silently stealing)

#### Scenario: Published exam rejects question changes
- **WHEN** a teacher attempts to add or remove a Question on a Published exam
- **THEN** the system rejects the mutation

### Requirement: Publish Gate
The owner MUST be able to publish a Draft exam only when it has at least one Question and every associated Question has an explicit releasable audit disposition. Unaudited, pending, or blocked dispositions MUST fail publish. On success the exam MUST become `Published`, record publish time and question count, and set participant_count from the class roster size. Dimension-level audit warnings alone MUST NOT fail publish. Unpublish is out of scope and MUST NOT be offered in this capability.

#### Scenario: Publish succeeds with releasable items
- **WHEN** the owning teacher publishes a Draft exam with one or more Questions all releasable by audit
- **THEN** the exam status is Published with published_at, question_count, and participant_count set

#### Scenario: Publish blocked by unaudited item
- **WHEN** the owning teacher publishes a Draft exam that includes an unaudited Question
- **THEN** the system rejects publish and the exam remains Draft

#### Scenario: Publish blocked by empty exam
- **WHEN** the owning teacher publishes a Draft exam with zero Questions
- **THEN** the system rejects publish

### Requirement: Draft-only delete detaches questions
Only the owner (or admin) MUST be able to delete an exam, and only while it is `Draft`. Delete MUST remove the ExamRecord and MUST clear exam associations on its Questions without deleting Question rows. Delete of Published (or later) exams MUST be rejected in this capability.

#### Scenario: Delete draft clears associations
- **WHEN** the owning teacher deletes a Draft exam that has associated Questions
- **THEN** the ExamRecord is gone and those Questions exist with no exam association

#### Scenario: Delete published rejected
- **WHEN** a teacher attempts to delete a Published exam
- **THEN** the system rejects the delete

### Requirement: Exam and question mutate APIs require auth and permissions
Exam lifecycle and question create routes MUST NOT be publicly whitelisted. Create/list/update/publish/delete MUST enforce the corresponding `exam` and `question` permission actions (including `publish` where applicable). Non-owners MUST NOT mutate another teacher's exam except admin.

#### Scenario: Non-owner cannot publish
- **WHEN** a different teacher in the same school attempts to publish an exam they did not create
- **THEN** the system denies the request
