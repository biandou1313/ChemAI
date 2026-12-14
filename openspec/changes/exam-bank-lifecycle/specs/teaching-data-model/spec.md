# Spec Delta

## ADDED Requirements

### Requirement: QuestionSet ownership and preset flags persist
QuestionSet MUST persist owning teacher id, optional description, created_at, and whether the set is a system preset. Preset and ownership fields MUST be available for exam-bank authorization and delete rules.

#### Scenario: Owned set stored with teacher
- **WHEN** a teacher-created QuestionSet is saved
- **THEN** the row records the creating teacher_id and is_system_preset false unless seeded as preset

### Requirement: ExamRecord creator and publish metadata persist
ExamRecord MUST persist creating teacher id, optional published_at, and question_count used at publish time. Status remains the lifecycle discriminator (`Draft`, `Published`, etc.). participant_count MAY be updated at publish from class roster size.

#### Scenario: Published exam stores metadata
- **WHEN** an ExamRecord is published successfully
- **THEN** published_at and question_count are stored on the exam row alongside status Published

### Requirement: Question single-exam association
A Question MUST reference at most one ExamRecord via a nullable exam association. Clearing the association MUST leave the Question row intact for bank reuse.

#### Scenario: Detach leaves question
- **WHEN** a Question's exam association is cleared after draft exam delete or remove-from-exam
- **THEN** the Question row remains and exam association is empty
