# Tasks

## 1. chem_audit engine core

- [x] 1.1 Implement normalize + parse (→/= /->, strip `$`/`ce`, ASCII-ize subscripts) and verify unit tests for separator and subscript fixtures
- [x] 1.2 Implement dimension 1 coefficient balance (element atom counts) and verify unbalanced vs balanced unit cases
- [x] 1.3 Implement dimensions 2–4 (conditions, product stability, structure) plus deterministic hazard rule table and verify warning vs hard-fail unit tests
- [x] 1.4 Compose AuditReport + in-request workflow states (normalize → evaluate → overall `passed|blocked`) and verify report shape matches doc 25 fields

## 2. Balance red-line suite (86)

- [x] 2.1 Author 86-case coefficient-balance dataset under `tests/chem_audit/` covering doc 25 §9.3 type buckets and verify count is 86
- [x] 2.2 Wire suite to engine and verify `pytest tests/chem_audit/ -q` reports 86/86 balance accuracy (no skips on red-line cases)

## 3. Service + HTTP API

- [x] 3.1 Add `app/services` orchestration calling `chem_audit` and verify service-level tests for passed/blocked/warning-still-passed
- [x] 3.2 Implement `POST /api/question/audit`, mount in `app/main.py`, require JWT + `question` create (admin/teacher), and verify 401 without token / 403 for student / 200 AuditReport for teacher
- [x] 3.3 Confirm `/api/question/audit` is not on auth whitelist and verify unauthenticated call never bypasses middleware

## 4. Integration smoke

- [x] 4.1 Run focused pytest (`tests/chem_audit/` + API audit tests) and verify all pass
- [x] 4.2 Smoke: teacher login → `POST /api/question/audit` with balanced and unbalanced equations; verify overall `passed` vs `blocked` and report dimensions present

## Workflow follow-up

- Archive `equation-audit-engine` and sync `equation-safety` into `openspec/specs/` after apply + review.
- Follow-up change: map Audit Overall onto persisted `Question.audit_status` / generate-import paths.
- Follow-up: bare-formula whitelist normalize; student/Agent `balance_equation` surface.
