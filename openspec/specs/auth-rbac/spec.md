# auth-rbac Specification

## Purpose

Defines ChemAI authentication and authorization: JWT access/refresh lifecycle, middleware whitelist rules, ROLE_PERMISSIONS checks, endpoint permission gates, and parent binding enforcement on child APIs.

## Requirements

### Requirement: JWT access and refresh tokens
The system MUST authenticate API callers with Bearer JWT access tokens signed with HS256. Login MUST issue an access token (15 minutes) and a refresh token (7d). Refresh MUST issue a new access token when the refresh token is valid. Access token payload MUST include user_id, type access, iat, exp, iss, and aud. Decode MUST verify signature, algorithm allowlist HS256, exp, iss, and aud. Authorization MUST reload Account (and Teacher.role for staff) from the database on each authenticated request; role/school_id claims MAY be present for clients but MUST NOT be the sole authority. school_id on parent sessions MUST be omitted. Disabled or non-approved accounts MUST be rejected even if the JWT signature is valid.

#### Scenario: Successful staff login
- **WHEN** a teacher or admin presents valid Account credentials to the staff login endpoint
- **THEN** the system returns access_token and refresh_token with role and school_id set accordingly

#### Scenario: Access token refresh
- **WHEN** a client presents a valid refresh token to the refresh endpoint
- **THEN** the system returns a new access_token

#### Scenario: Parent token omits school_id
- **WHEN** a parent successfully logs in via the parent login endpoint
- **THEN** the access token role is parent and school_id is absent

### Requirement: Auth middleware whitelist is infrastructure-only
Requests under `/api/*` MUST require a valid Bearer access token except for an explicit whitelist of unauthenticated infrastructure paths (login/register/refresh under auth, parent login, health, and API docs). Teaching and business paths including agent, ocr, classes, question, exam-bank, and knowledge MUST NOT be whitelisted. Protected API routers MUST also declare a router-level current-user dependency so new routes inherit authentication by default; resource-action checks MUST still be declared explicitly on sensitive operations.

#### Scenario: Protected path without token
- **WHEN** a client calls a non-whitelist `/api/*` path without a Bearer token
- **THEN** the system responds 401

#### Scenario: Teaching path not whitelisted
- **WHEN** configuration is inspected or a request hits `/api/ocr` or `/api/agent` without auth
- **THEN** the request is not treated as whitelist-bypass and fails authentication if no valid token is present

### Requirement: Resource-action permission matrix
The system MUST authorize mutating and sensitive reads using a ROLE_PERMISSIONS matrix keyed by the four top-level roles `admin`, `teacher`, `student`, and `parent`, plus resource and action. System administrators use top-level `admin`. When the top-level role is `teacher`, Teacher.role overlays (`教务管理员`, `学科组长`, `teacher`) MUST further refine allowances per the product matrix. Endpoints that perform teaching or organization operations MUST declare an explicit permission check; JWT presence alone MUST NOT grant access.

#### Scenario: Teacher denied school create
- **WHEN** a teacher session attempts to create a School
- **THEN** the system responds 403

#### Scenario: Endpoint requires permission decorator semantics
- **WHEN** an authenticated user calls an endpoint that requires student read without that permission
- **THEN** the system responds 403 even though the JWT is valid

### Requirement: Stateless session logout
Logout MUST clear client-stored tokens and cached user info without requiring a server-side token blacklist. Emergency revocation MUST be achievable by rotating the JWT signing key and restarting services.

#### Scenario: Client logout
- **WHEN** a user logs out
- **THEN** the client discards stored tokens and the server does not require a revoke API for normal logout

### Requirement: Diagnosis paths stay authenticated and permission-gated
Routes under `/api/diagnosis` MUST remain outside the unauthenticated whitelist and MUST enforce Bearer authentication plus explicit `diagnosis` resource permission checks. Batch diagnosis and override operations MUST require update permission for teachers or admins. Students and parents MUST NOT receive diagnosis update permission for those mutating endpoints.

#### Scenario: Diagnosis without token
- **WHEN** a client calls a `/api/diagnosis` path without authentication
- **THEN** the system responds 401

#### Scenario: Student denied diagnosis update
- **WHEN** permission is evaluated for a student on resource diagnosis action update
- **THEN** the matrix denies the action for mutating diagnosis operations
