# Spec Delta

## ADDED Requirements

### Requirement: Student barrier profile persistence
Student records MUST persist a three-key barrier profile (concept, reading, expression) as structured JSON suitable for diagnosis aggregation, and MUST record when that profile was last updated by diagnosis or teacher override.

#### Scenario: Profile keys present after diagnosis aggregate
- **WHEN** diagnosis aggregation updates a student who has diagnosed wrong answers
- **THEN** the student row stores a barrier profile containing concept, reading, and expression and a last-updated timestamp
