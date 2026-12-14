# account-identity Specification

## Purpose

Defines ChemAI unified login identity: Account credentials, one-to-one role entity links, Teacher sub-roles, teacher onboarding approval, and parent–student binding without dual password stores.

## Requirements

### Requirement: Unified Account holds credentials
The system MUST store username and password hash only on Account. Each Account MUST link to exactly one of Teacher, Student, or Parent via role and role entity id. Parent profile records MUST NOT store a separately authoritative login password.

#### Scenario: Parent login uses Account password
- **WHEN** a parent authenticates via the parent login endpoint with valid Account credentials
- **THEN** the system issues a session for role parent bound to that Parent entity and does not consult a Parent-table password field as source of truth

#### Scenario: Account links one role entity
- **WHEN** an Account is created for a teacher
- **THEN** Account.role is teacher or admin as applicable and role_id references exactly one Teacher record

### Requirement: Top-level session roles are four values
Authenticated sessions MUST use exactly one top-level role: `admin`, `teacher`, `student`, or `parent`. Teacher staff distinctions MUST NOT invent additional top-level session role values.

#### Scenario: Ordinary teacher session role
- **WHEN** a staff member with Teacher.role teacher logs in
- **THEN** the issued access token carries top-level role teacher

#### Scenario: System admin session role
- **WHEN** a staff member with Teacher.role admin logs in
- **THEN** the issued access token carries top-level role admin

### Requirement: Teacher sub-roles refine staff authority
Teacher records MUST carry a sub-role among `admin`, `教务管理员`, `学科组长`, and `teacher`. Fine-grained staff permissions beyond the top-level role MUST be derived from this sub-role together with school and class scope.

#### Scenario: Subject lead remains top-level teacher
- **WHEN** a user with Teacher.role 学科组长 authenticates
- **THEN** the access token top-level role is teacher and authorization checks that need subject-lead read scope consult Teacher.role

### Requirement: Teacher onboarding approval creates identity
Teacher applications MUST move through pending → approved or rejected. On approval the system MUST create Teacher (default sub-role teacher, approved status) and linked Account. Non-admin actors MUST NOT approve applications.

#### Scenario: Admin approves pending application
- **WHEN** an admin approves a pending teacher application
- **THEN** the system creates Teacher and Account and the application status becomes approved

#### Scenario: Non-admin cannot approve
- **WHEN** a non-admin user attempts to approve a teacher application
- **THEN** the system denies the operation

### Requirement: Parent-student binding via code
Students MUST be able to present a six-digit binding code. Parents MUST bind only after code validation. Parent child-data APIs MUST require an active StudentParentBinding or deny with forbidden.

#### Scenario: Successful bind
- **WHEN** a parent submits a matching student id and bind code
- **THEN** the system creates an active StudentParentBinding

#### Scenario: Unbound child data denied
- **WHEN** a parent requests child-scoped data without an active binding
- **THEN** the system responds forbidden
