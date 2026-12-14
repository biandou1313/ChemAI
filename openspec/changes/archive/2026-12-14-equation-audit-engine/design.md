# Design

## Context

See proposal.md — Why. Observed stubs: `chem_audit/equation_audit.py`, `app/services/question_service.py`, `app/api/question.py` (comment-only). Auth/RBAC and `Question.audit_*` columns already exist from data-model-and-auth. Grill + ADR-0014 lock package split, overall status, API path, 86-case location, and v1 exclusions. Doc 25 defines AuditReport JSON and the four algorithms.

## Goals / Non-Goals

**Goals:**

- Deterministic four-dimension engine with in-request workflow: `received → normalizing → evaluating → disposed`.
- Composite HTTP audit API for teachers/admins.
- 86/86 balance red-line tests as the gate for this change.

**Non-Goals:**

- Persisting Question/Exam, AI generate, OCR import, Agent tools.
- Per-dimension HTTP routes, student audit access, charge conservation, full organic balancing, bare-formula whitelist auto-wrap.

## Decisions

1. **Package split** — Pure algorithms in `chem_audit/` (normalize, parse, four checkers, compose report). Orchestration + FastAPI wiring in `app/services/equation_audit_service.py` (or extend `question_service` thinly) and `app/api/question.py`.  
   _Alt:_ All logic in `app/services/` — rejected; repo already reserved `chem_audit/` and unit tests should not need FastAPI.

2. **Workflow state machine (in-request only)** — Explicit states for observability/tests: `NORMALIZING` → `EVALUATING_DIMENSIONS` → `COMPOSING` → `PASSED` | `BLOCKED` (terminal). No DB row for workflow; optional `workflow_state` field omitted from public AuditReport unless useful for debug (default: keep public schema = doc 25 only).  
   _Alt:_ Persist audit jobs — rejected for this slice.

3. **Overall disposition** — Any balance `blocked` (or structure hard fail / hazard rule hit) → overall `blocked`. Dimension `warning` alone → overall `passed`. Aligns CONTEXT Audit Overall + ADR-0014.  
   _Alt:_ Question-level `warning` status — deferred to write-path change (doc 34 generate response).

4. **HTTP** — `POST /api/question/audit` body `{ "equation": "..." }`, response AuditReport. Auth: `get_current_user` + `require_permission("question", "create")`. Mount router in `app/main.py`. Not whitelisted.  
   _Alt:_ `/api/chem/audit` — rejected; keep under question domain for workbench affinity.

5. **Normalization** — Minimal: separators `→`/`=`/`->`, strip `$`/`\ce{...}`, Unicode/LaTeX subscripts → ASCII digits.  
   _Alt:_ Full bare-formula whitelist now — deferred.

6. **86-case suite** — Author cases under `tests/chem_audit/` covering doc 25 §9.3 reaction-type buckets; each asserts balance dimension + overall for unbalanced fixtures. CI/pytest must be 86/86 for balance accuracy on that set.

7. **Hazard rules** — Small deterministic keyword/pattern table in `chem_audit` (config dict); no LLM call in the audit path.

## Risks / Trade-offs

- **[Risk] Incomplete 86-case authoring quality** → Mitigation: map cases to doc 25 reaction-type counts; include known-good and known-unbalanced pairs.
- **[Risk] Organic/ionic false blocks** → Mitigation: document as known limitation; mark edge cases `xfail` only if outside the 86 red-line set, never skip unbalanced inorganic fails.
- **[Risk] Doc 34 question-level `warning` vs Audit Overall** → Mitigation: API returns equation-level report only; no Question write in this change.
- **[Trade-off] No single-dimension routes** → Faster ship; callers use composite only until Agent phase needs thin wrappers.

## Migration Plan

- Deploy with existing DB (no migration required for audit-only API).
- Rollback: unmount router / revert service; no data migration.
- Later write-path change maps Audit Overall → `Question.audit_status` / `audit_report_json`.

## Open Questions

- Exact hazardous-substance seed list size for v1 (start from doc 25 / product banned list; expandable without API break).
