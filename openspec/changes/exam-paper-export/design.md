# Design

## Context

See proposal.md — Why. Doc 24 §10.1 specifies `export_exam_to_docx` → `BytesIO` and `GET /api/question/export/{record_id}?format=docx&with_answers=...`. No python-docx usage in repo yet. Ownership aligns with exam-lifecycle (creator teacher); if `teacher_id` column not yet migrated, fall back to class/school staff checks documented in tasks and tighten once lifecycle ships.

## Goals / Non-Goals

**Goals:**

- Service that builds docx from exam questions list.
- Authenticated download route returning `application/vnd.openxmlformats-officedocument.wordprocessingml.document`.
- Pytest verifying student vs teacher content and auth gates.

**Non-Goals:**

- HTML report §10.2, full PDF pipeline, KaTeX-perfect chem rendering in Word, frontend button, vector search.

## Decisions

1. **Library** — `python-docx` for generation; add to `requirements.txt`.  
   _Alt:_ HTML→WeasyPrint PDF only — rejected; Doc primary is docx.

2. **Service** — `export_exam_to_docx(questions, exam_name, school_name="", with_answers=False) -> BytesIO` in `app/services/exam_export_service.py` (or under `exam_service`). Router loads ExamRecord + Questions by `exam_id`, maps fields, streams response.  
   _Alt:_ Generate in router — rejected; keep thin adapters.

3. **Fonts** — Prefer SimSun when available; CI/Linux fallback to a bundled or generic serif without failing export. Document limitation in tests (structural asserts, not pixel fonts).

4. **format query** — Support `docx` now; unknown format → 400. PDF returns 501 or deferred unless trivial.

5. **Permission** — `require_permission("exam", "read")` plus owner/admin check (stricter than bare read).  
   _Alt:_ New `exam` export action — optional; owner check is the real gate.

6. **Chem/KaTeX** — Export stem/answer as plain/markdown text; no guarantee of perfect equation layout in Word for v1.

## Risks / Trade-offs

- **[Risk] Lifecycle not applied** → Mitigation: tests create ExamRecord + Questions directly; production export works once rows exist.
- **[Risk] Missing SimSun on servers** → Mitigation: font fallback; layout still valid.
- **[Trade-off] No PDF in v1** → Teachers use Word or browser print later via HTML report change.

## Migration Plan

- Add dependency; no DB migration.
- Rollback: remove route/service/dep.

## Open Questions

- None blocking; PDF follow-up tracked in tasks workflow section.
