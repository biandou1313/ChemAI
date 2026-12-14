# Tasks

## 1. API clients + auth helper

- [x] 1.1 Extract or share Bearer token helper used by auditApi and add `examBankApi` / `examApi` modules covering list/create/delete set, import/unlink, list/create exam, attach/publish/delete; verify TypeScript builds and 401 handling returns thrown errors (not empty arrays)
- [x] 1.2 Map known API error codes (`PUBLISH_GATE_FAILED`, `PRESET_NOT_DELETABLE`, `QUESTION_ALREADY_ON_EXAM`, …) to user-facing Chinese messages and verify unit or story-level mapping coverage

## 2. Tab2 题库管理 UI

- [x] 2.1 Replace Tab2 EmptyState with folder list + create/delete (confirm) wired to APIs; verify create appears and preset cannot be deleted in UI
- [x] 2.2 Implement set membership panel (load/unlink) with Academic Catalyst empty/loading/error; verify unlink updates list
- [x] 2.3 Wire import-questions affordance (by question id list or from known Tab1 ids if available) and verify success Toast / error Toast

## 3. Tab4 考试列表 UI

- [x] 3.1 Replace Tab4 EmptyState with exam list + create Draft (class_id + title) and soft status chips; verify create shows Draft
- [x] 3.2 Implement publish confirm + Gate error display and Draft delete confirm; verify Published cannot delete/add in UI
- [x] 3.3 Implement Draft attach-from-set (or question ids) manage surface and verify conflict errors are shown

## 4. Visual + smoke

- [x] 4.1 Align Tab2/Tab4 with DESIGN.md (Oxford actions, soft chips, canvas); verify no Congo-red brand theme on these tabs
- [x] 4.2 Manual or browser smoke: login → Tab2 create set → Tab4 create exam → attach → publish (or Gate fail) and verify UI states; run `frontend/teacher` build/lint if configured

## Workflow follow-up

- Archive `exam-bank-exam-ui` and sync `exam-workbench-ui` delta after apply + review.
- Harden backend apply-audit against client-forged `overall_status` (code-review finding).
- Later: Tab3 historical, export button, class directory picker, Tab1 save-into-set.
