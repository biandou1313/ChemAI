# Spec Delta

## Purpose

Defines ChemAI's four-role access model, hard product boundaries, privacy rules, and the north-star metric constraints that every feature MUST respect.

## ADDED Requirements

### Requirement: Four-role account model
The system MUST support exactly four roles: teacher, student, parent, and admin. Each authenticated session MUST bind to one role that constrains visible capabilities.

#### Scenario: Teacher session can run teaching workflows
- **WHEN** a user authenticates as teacher
- **THEN** the system grants access to teaching workflows including question generation, grading, diagnosis, and class analytics within that teacher's scope

#### Scenario: Parent session cannot see other students
- **WHEN** a user authenticates as parent
- **THEN** the system MUST only expose data for bound children and MUST NOT expose other students' information or class rankings

### Requirement: Hard content and privacy boundaries
The system MUST enforce the following hard boundaries without exception: never generate detailed hazardous chemical preparation steps; never fabricate exam-bank provenance; never store student real names or national ID numbers as primary PII; student reports MUST NOT show rankings or other students' scores.

#### Scenario: Hazardous preparation request is refused
- **WHEN** a user asks for detailed steps to prepare a hazardous or controlled chemical
- **THEN** the system refuses and does not emit actionable preparation steps

#### Scenario: Student report omits rankings
- **WHEN** a student opens their learning report
- **THEN** the report shows that student's own results and MUST NOT include class rankings or peers' scores

### Requirement: Low-confidence diagnosis requires human review cue
When a diagnosis confidence score is below 0.7, the system MUST mark the conclusion as requiring human review.

#### Scenario: Low confidence diagnosis is flagged
- **WHEN** a diagnosis result has confidence less than 0.7
- **THEN** the output includes an explicit "建议人工复核" (or equivalent) marker

### Requirement: North-star metric is MDEI
Product success tracking MUST treat Monthly Diagnosed Error Items (MDEI) as the north-star metric. Growth work MUST monitor defined counter-metrics, including zero-tolerance for hazardous content generation and cross-role data leakage.

#### Scenario: Hazardous generation increments a hard stop signal
- **WHEN** any dangerous chemical content generation event is recorded
- **THEN** the system treats the counter-metric as a red-line incident requiring immediate pause of generation features
