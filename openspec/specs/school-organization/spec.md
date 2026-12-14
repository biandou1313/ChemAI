# school-organization Specification

## Purpose

Defines ChemAI school tenancy structure: School → Grade → Class, teacher–class assignment, and isolation rules that constrain which organization-scoped data each actor may see.

## Requirements

### Requirement: Organization hierarchy
The system MUST model School as the top tenant, Grade under School, and Class under Grade. Students MUST belong to a Class. Teachers MUST belong to a School.

#### Scenario: Class belongs to school via grade
- **WHEN** a Class is created under a Grade
- **THEN** that Class is reachable only within that Grade's School for school-scoped queries

### Requirement: Teacher class assignment
Teachers MUST access class-scoped teaching data only for classes linked through an active teacher–class assignment (任课关系), except where a higher staff sub-role grants broader school-scoped read/write per the permission matrix.

#### Scenario: Ordinary teacher limited to assigned classes
- **WHEN** a teacher with sub-role teacher requests students for a class they are not assigned to
- **THEN** the system denies access

#### Scenario: Assigned class readable
- **WHEN** a teacher with an active assignment to a class requests that class's roster within permitted actions
- **THEN** the system allows the read

### Requirement: School-scoped data isolation
School-scoped resources MUST NOT leak across schools. Actors whose context includes a school_id MUST only read or mutate data for that school unless they are system admin with explicit cross-school authority.

#### Scenario: Cross-school read blocked for teacher
- **WHEN** a teacher whose school_id is A requests organization data belonging to school B
- **THEN** the system denies the request

#### Scenario: Admin may manage schools
- **WHEN** an admin creates or updates a School resource
- **THEN** the system allows the operation per the permission matrix
