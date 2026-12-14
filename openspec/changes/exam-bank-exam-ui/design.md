# Design

## Context

See proposal.md — Why. Tab1 shell exists under `frontend/teacher` with Academic Catalyst tokens; Tab2/Tab4 are EmptyState. Backend routers `app/api/exam_bank.py` and `app/api/exam.py` are implemented. Legacy `exam-v2.html` informs IA (folder list + exam cards + modals) but not colors. Code-review noted forgeable `overall_status` on apply-audit—UI must show server errors; hardening is out of this FE change.

## Goals / Non-Goals

**Goals:**

- Replace Tab2/Tab4 placeholders with product UI wired to real APIs.
- Reuse existing shell, tokens, antd, soft chips; extend EmptyState toward Doc 35 guidance where cheap.
- Thin API modules mirroring `auditApi.ts` auth pattern.

**Non-Goals:**

- Tab3, generate/OCR backends, export PDF/Word, Agent embed, backend audit forge fix, full Tab1 rewrite.

## Decisions

1. **Capability** — Extend `exam-workbench-ui` rather than a new capability name; bank/exam tabs are the same workbench surface.  
   _Alt:_ New `exam-bank-ui` — rejected; splits one page across specs.

2. **API modules** — `services/examBankApi.ts`, `services/examApi.ts` (+ optional `questionApi` create if Tab1 save-to-set needs it later). Share `getDemoToken` / auth header helper extracted from `auditApi` if needed.  
   _Alt:_ One mega client — OK if smaller; prefer split by resource.

3. **Tab2 layout** — Left folder list / right membership grid (Doc 38). Create/delete via Modal.confirm. Preset: hide delete or disable with tooltip.

4. **Tab4 layout** — Card or table list with soft status chips; create form/modal (class_id + title). Publish/delete confirm. Manage drawer/modal for Draft: attach `set_id` and/or show question ids from GET exam questions.

5. **Class picker** — If no class list API in this slice, accept numeric `class_id` input with helper text, or hardcode demo class from seed docs—prefer minimal class_id field rather than inventing org UI. Record in tasks.  
   _Alt:_ Block Tab4 until classes API — rejected; lifecycle tests already use class_id.

6. **Publish Gate UX** — Map server `detail.code` (`PUBLISH_GATE_FAILED`, `EXAM_EMPTY`, …) to Chinese Toast messages.

7. **Visual** — Oxford primary buttons; Teal reserved for AI (Tab1). Status chips soft green/amber/red/neutral per DESIGN. No Congo-red accent from legacy.

## Risks / Trade-offs

- **[Risk] Backend audit forge** → Mitigation: UI never claims “本地通过即可发布”; always call publish and show server result. Optional follow-up BE fix.
- **[Risk] No class directory API** → Mitigation: class_id number field + copy; later org picker.
- **[Risk] Membership needs question details** → Mitigation: after import, list may only have ids until a list-items endpoint exists; show ids or fetch `GET /api/question/{id}` per item with loading.

## Migration Plan

- FE-only deploy; no DB migration.
- Rollback: revert Tab2/Tab4 components to EmptyState.

## Open Questions

- Exact class picker: numeric field vs future classes API (default numeric for apply).
