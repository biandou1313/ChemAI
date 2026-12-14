# Tasks

## 1. Teacher SPA scaffold

- [x] 1.1 Initialize `frontend/teacher` Vite + React 19 + TypeScript app (replace empty gitkeeps) and verify `npm install` + `npm run build` succeed
- [x] 1.2 Add Tailwind 4, antd 6, KaTeX + mhchem, React Router; configure Vite `/api` proxy to `localhost:8000`; verify app boots with `npm run dev`
- [x] 1.3 Add DESIGN.md CSS variables / theme mapping (Oxford, Teal, canvas, soft chips, radii) via Tailwind/antd ConfigProvider and verify primary/AI button colors match tokens in the running UI

## 2. Shell and workbench IA

- [x] 2.1 Implement teacher `Layout` (sidebar + main) and route for exam workbench; verify navigating to the workbench route renders shell + page title
- [x] 2.2 Implement four tabs (出题工作台 / 题库管理 / 历史真题库 / 考试列表) with active underline indicator; verify default tab is 出题工作台 and switching updates the content pane without reload
- [x] 2.3 Add Tabs 2–4 empty states with next-action copy; verify each empty state is more specific than “暂无数据”

## 3. Tab 1 modes and question canvas

- [x] 3.1 Build Tab 1 mode switcher (AI 生成 default / 手动录入 / OCR 导入) and verify mode panels swap without leaving the tab
- [x] 3.2 Implement AI mode controls (type chips + counts, difficulty, KP multi-select UI, variant toggle, folder affordance, Teal AI generate button) and verify controls are visible in AI mode
- [x] 3.3 Wire generate to fixture/mock append **or** disabled + explanatory toast/banner when API absent; verify UI never silently claims a real generate API success
- [x] 3.4 Implement manual entry form that appends a local question card and OCR dropzone UI (upload may stay stubbed with clear message); verify manual submit adds a card and OCR stub does not fake OCR success
- [x] 3.5 Implement `QuestionCard` + `AuditBadges` (四维 soft chips + Overall `passed|blocked`) and KaTeX/mhchem rendering; verify fixture cards show DESIGN chip colors and equations render
- [x] 3.6 Add empty / loading / error presentations for Tab 1 canvas; verify empty AI canvas copy matches the next-action guidance in the spec

## 4. Optional audit demo helper

- [x] 4.1 Add optional client helper that calls `POST /api/question/audit` only when a demo token env/local setting is present; otherwise keep fixture badges; verify no login page is required for this slice and missing token leaves fixtures intact

## 5. Integration check

- [x] 5.1 Walk DESIGN checklist (Oxford/Teal/canvas, soft chips, radii 8/12/16/9999, KaTeX) on the workbench page and verify no warm-cream / Congo-red brand theme remains
- [x] 5.2 Smoke: four tabs + three modes + at least one fixture card with badges; verify `npm run build` still passes

## Workflow follow-up

- Archive the change after review / apply completion when ready.
- Later changes: wire generate/import/exam-bank APIs; Agent embed `exam-workbench`.
