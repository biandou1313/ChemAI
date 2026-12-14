# ADR-0013: Auth stack, four-role RBAC, and domain package layout

## Status

Accepted

## Context

Phase 2 needs persistent identity/org/teaching/OCR models plus JWT auth. Design docs (33/34) and eng-review locked: top-level four roles with Teacher sub-role overlays; parent credentials only on Account; jose HS256 with short-lived access tokens; domain packages instead of a flat `app/models` dump.

## Decision

1. **JWT**: `python-jose` HS256; access TTL 15 minutes; refresh TTL 7 days; required `iss` / `aud` claims validated on decode. Passwords hashed with the `bcrypt` library directly (passlib is incompatible with bcrypt≥4.1 pulled in by chromadb).
2. **RBAC**: `ROLE_PERMISSIONS` keyed by four top-level roles (`admin` | `teacher` | `student` | `parent`). Teacher.role overlays further restrict or broaden permissions (e.g. 学科组长 read-leaning; 教务管理员 org CRUD).
3. **Auth layers**: middleware whitelist for public auth/health/docs → router `Depends(get_current_user)` with DB reload → `require_permission(resource, action)`.
4. **Credentials**: only `Account.password_hash`; Parent/Teacher/Student never store passwords.
5. **Packages**: models under `app/domain/{identity,org,teaching,ocr}/`; auth helpers under `app/auth/`; business flows in `app/services/`. Two Alembic revisions: identity+org, then teaching+ocr.

## Consequences

- Agent Persona remains separate from Account.role (tool YAML ∩ TOOL_META).
- `/api/ocr` stays off the auth whitelist; unauthenticated calls get 401.
- Admins who act as school staff still attach a Teacher profile for `school_id` resolution.
