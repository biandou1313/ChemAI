# Tasks

## 1. Persistence foundation

- [x] 1.1 Implement `app/core/config.py` (DB URL, JWT secret, access 15m, refresh 7d, iss/aud) and verify settings load
- [x] 1.2 Implement `app/core/db.py` SQLAlchemy 2 Base/engine/session (SQLite WAL) and verify temp DB session opens
- [x] 1.3 Create `app/domain/{identity,org,teaching,ocr}/` + `app/auth/` package layout and verify imports resolve
- [x] 1.4 Wire Alembic `env.py` to import all domain metadata and verify autogenerate sees models

## 2. Identity and organization models

- [x] 2.1 Implement org models (School/Grade/Class/TeacherClassSubject) under `domain/org` and verify hierarchy unit tests
- [x] 2.2 Implement identity models (Account/Teacher/Student/Parent/Binding/Application) under `domain/identity` (credentials only on Account) and verify 1:1 link tests
- [x] 2.3 Generate Alembic revision 1 (identity+org) and verify `alembic upgrade` applies on clean SQLite

## 3. Teaching and OCR models

- [x] 3.1 Implement teaching models (ExamRecord/Question/StudentAnswer/KnowledgePoint/ReviewTask/WarningLog/QuestionSet(+Item)/BarrierConfig as needed) under `domain/teaching` with Class/Student FKs and verify create/FK unit tests
- [x] 3.2 Implement OCR models (UploadSession/StudentSubmission/GradingTask) under `domain/ocr` and verify exam/class links in tests
- [x] 3.3 Generate Alembic revision 2 (teaching+ocr) after revision 1 and verify `upgrade head` / `downgrade` one step works

## 4. Auth and RBAC

- [x] 4.1 Implement JWT helpers (jose HS256, iss/aud, 15m/7d) under `app/auth` and verify unit tests for claims and parent omitting school_id
- [x] 4.2 Implement `get_current_user` DB reload + ROLE_PERMISSIONS (4 top-level keys + Teacher.role overlays) + PermissionChecker and verify matrix unit tests
- [x] 4.3 Implement auth middleware whitelist + protected routers with `Depends(get_current_user)` + `require_permission` and verify 401/403 tests; confirm `/api/ocr` not whitelisted

## 5. Auth API and services

- [x] 5.1 Implement auth service + `POST /api/auth/login|register|refresh` and verify integration token tests
- [x] 5.2 Implement `POST /api/parent/login` against Account and verify parent token + no school_id
- [x] 5.3 Implement teacher application approve (admin) and parent bind + child-scoped 403 when unbound; verify tests

## 6. App wiring and docs

- [x] 6.1 Mount middleware/routers in `app/main.py` and verify uvicorn starts + OpenAPI lists auth routes
- [x] 6.2 Update CONTEXT.md (Account vs Persona; Teacher sub-role; parent credentials on Account) and verify terms match decisions
- [x] 6.3 Add ADR for jose + 15m TTL + four-role/top-level vs Teacher sub-role + domain package layout

## 7. Integration smoke

- [x] 7.1 Run pytest for identity/org/teaching/ocr/auth suites and verify all pass
- [x] 7.2 Smoke: upgrade head → login/refresh/parent login → bind checks → sample teaching row insert; verify 200/401/403

## Workflow follow-up

- Expand delta specs `teaching-data-model` / `ocr-data-model` scenarios if still thin before archive.
- Archive `data-model-and-auth`; sync into `openspec/specs/`.
- Align baseline `roles-and-boundaries` with top-level four roles.
- Prefer `git push no-mistakes` when gate initialized.
