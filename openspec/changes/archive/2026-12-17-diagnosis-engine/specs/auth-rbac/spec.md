# Spec Delta

## ADDED Requirements

### Requirement: Diagnosis paths stay authenticated and permission-gated
Routes under `/api/diagnosis` MUST remain outside the unauthenticated whitelist and MUST enforce Bearer authentication plus explicit `diagnosis` resource permission checks. Batch diagnosis and override operations MUST require update permission for teachers or admins. Students and parents MUST NOT receive diagnosis update permission for those mutating endpoints.

#### Scenario: Diagnosis without token
- **WHEN** a client calls a `/api/diagnosis` path without authentication
- **THEN** the system responds 401

#### Scenario: Student denied diagnosis update
- **WHEN** permission is evaluated for a student on resource diagnosis action update
- **THEN** the matrix denies the action for mutating diagnosis operations
