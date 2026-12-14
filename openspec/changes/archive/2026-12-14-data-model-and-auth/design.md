# Design

## Context

See `proposal.md`. Skeleton FastAPI repo; docs 33/22/34 authoritative. Grill 1A/3A kept; **2A superseded** by plan-eng-review D1=B (expand teaching/OCR models). Structure **D2=B**: domain packages.

## Scope record

- feature answers: D1=B expand to 33 teaching+OCR+identity+org
- structure: D2=B Smaller arrangement (`app/domain/*` + `app/auth/`)
- accepted scope: models + Alembic baseline + JWT/RBAC/middleware + auth/parent login APIs; full teaching *API product behavior* can stay thin
- decided remedies (user: apply optimal defaults for remainder): D3 JWT TTL 15m/7d; D4 DB identity reload; D5 router Depends; D6 two Alembic revisions; D7 four top-level keys + Teacher.role overlays; D8 require iss=chemai aud=chemai-api (env-overridable)
- pending remedies: none

## Goals / Non-Goals

**Goals:**

- Domain-oriented ORM covering 33 ER core entities; FKs follow School→Grade→Class→Student/Exam and Account↔role entity.
- Auth stack: jose HS256, middleware whitelist, PermissionChecker, require_permission; Teacher.role overlays.
- Alembic baseline for all in-scope tables; reviewed autogenerate.

**Non-Goals:**

- Agent memory/checkpoint persistence (defer).
- Full grading/OCR pipeline runtime (models + status enums only if needed).
- Redis token blacklist.
- Hand-rolled JWT without jose.

## Decisions

### D1 — Role modeling: top-level four + Teacher sub-role

Unchanged from grill 1A.

### D2 — Parent credentials on Account only

Unchanged from grill 3A.

### D3 — JWT via python-jose HS256

Keep jose; **access 15m / refresh 7d**. Pin `algorithms=["HS256"]`; secret from env only. **Require** `iss` (default `chemai`) and `aud` (default `chemai-api`), env-overridable.

### D4 — Three-layer auth + identity reload

1. Middleware: JWT signature/exp (and whitelist).  
2. Protected `APIRouter(dependencies=[Depends(get_current_user)])`: reload Account (+ Teacher.role); deny-by-default.  
3. `require_permission(resource, action)` on mutating/sensitive routes.  
Handlers stay free of ad-hoc auth ifs.

### D4b — Per-request role reload (NEW)

JWT carries `user_id` (and may echo role for clients); **authorization uses DB state**, not stale role claims.

### D5 — Permission matrix encoding

**Four top-level keys** `admin|teacher|student|parent` + **Teacher.role overlays** for 教务管理员/学科组长/teacher (plan-eng-review). Reject “5-column” and “six JWT role values” encodings. Doc 22’s six columns are an *evaluation view*, not Account.role cardinality.

### D6 — Persistence and migrations

SQLAlchemy 2; SQLite WAL. **Two Alembic revisions in the same PR** (plan-eng-review):  
1) identity + org (+ Account/Teacher/Student/Parent/Binding/Application)  
2) teaching + ocr (+ exam/question/answer/review/warning/questionset/upload/submission/grading)  
Both reviewed autogenerate; never `create_all` as the formal path.

### D7 — Service boundary

Business logic in domain/services; thin API; ADR-0012.

### D8 — Package layout (NEW)

```
app/
  domain/identity/   # Account, Teacher, Student, Parent, Binding, Application
  domain/org/        # School, Grade, Class, TeacherClassSubject
  domain/teaching/   # Exam, Question, Answer, KP, Review, Warning, QuestionSet...
  domain/ocr/        # UploadSession, StudentSubmission, GradingTask
  auth/              # JWT, middleware, ROLE_PERMISSIONS, deps
  api/               # thin routers
  core/              # config, db Base
```

Existing flat `app/models/*.py` stubs migrate into domain packages (delete or re-export temporarily).

## Dependency chain (corrected)

```
School -> Grade -> Class -> Student
                 \-> ExamRecord -> Question -> StudentAnswer
Teacher -> School; Teacher <-> Class via TeacherClassSubject
Account 1:1 -> Teacher | Student | Parent   (NOT Teacher->Account as owning side)
Parent <-> Student via StudentParentBinding
OCR: UploadSession / StudentSubmission / GradingTask -> ExamRecord, Class, Student
ReviewTask / WarningLog -> Student (+ Question where applicable)
```

## Risks / Trade-offs

- [Access TTL] → **Accepted 15m access / 7d refresh**; clients must refresh; doc 22/34 24h superseded for implementation.
- [Role freshness] → **Accepted DB reload every request**; JWT role claim is non-authoritative for RBAC.
- [Large baseline migration] → Harder review; mitigate with domain modules + mandatory human read of autogenerate.
- [Expanded scope schedule] → Prefer models+auth green before deep OCR services.

## Migration Plan

1. Domain models + Base metadata import in Alembic env.
2. Autogenerate baseline on empty SQLite; hand-review; `upgrade head`.
3. Downgrade -1 for rollback of empty/dev DBs.

## Open Questions

- None. Remaining eng-review items auto-applied to optimal defaults per user request.

## Eng Review verdict (plan-eng-review)

See chat report for Sections 1–4. Locked stack: domain packages; 33 ER teaching+OCR in-scope; JWT 15m/7d + iss/aud; DB reload; router Depends; 2 Alembic revisions; 4+overlay RBAC.
