# Proposal

## Why

ChemAI’s hard red line is zero-error chemical equation release, but `chem_audit/` and question APIs are still stubs. Phase-3 needs a deterministic four-dimension audit backend and authenticated audit API before the workbench write path can safely publish AI or imported equations.

## What Changes

- Implement the four-dimension equation audit engine in `chem_audit/` (normalize → parse → balance / conditions / products / structure → composite disposition).
- Expose authenticated `POST /api/question/audit` returning a doc-25-shaped AuditReport; not on the auth whitelist.
- Define an in-request **audit workflow state machine** (normalize → dimension checks → overall `passed|blocked`); this change does **not** persist `Question` rows or AI generate/import.
- Add the 86-case coefficient-balance deterministic pytest suite under `tests/chem_audit/` (100% pass required).
- Introduce OpenSpec capability `equation-safety` as a main-spec-bound delta (absorbing baseline intent plus API/workflow behavior).
- Explicitly out of scope: charge conservation, full organic balancing, LLM-only hazard judgment, bare-formula whitelist auto-wrap, student-facing balance tool HTTP, per-dimension HTTP routes, exam-workbench generate/import persistence.

## Capabilities

### New Capabilities

- `equation-safety`: Deterministic four-dimension equation review, Audit Overall disposition, auditable reports, authenticated audit API, and the in-request audit workflow states.

### Modified Capabilities

- (none) — `auth-rbac` already forbids whitelisting `/api/question/*`; this change consumes that rule without changing its requirements. `teaching-data-model` already has `audit_*` columns; mapping overall → persisted Question status is deferred to a write-path change.

## Impact

- Code: `chem_audit/*`, `app/services/` audit orchestration, `app/api/question.py` (mount in `app/main.py`), permissions for `question` create, tests under `tests/chem_audit/`.
- Docs already aligned: `CONTEXT.md` (Audit Overall), `docs/adr/0014-equation-audit-engine.md`.
- Depends on existing JWT/RBAC from data-model-and-auth; no new third-party deps expected beyond current stack.
- Callers later: AI generate, Agent `balance_equation`, OCR import — must reuse the same engine; not implemented here.
