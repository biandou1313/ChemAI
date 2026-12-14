# Proposal

## Why

教师端考试工作台 Tab2「题库管理」与 Tab4「考试列表」仍是 EmptyState，无法验收 Doc 24/38 的文件夹与考试生命周期交互。后端 `exam-bank-lifecycle` 已提供 `/api/exam-bank` 与 `/api/exam`（含 Publish Gate）；需要把前端接到真实 API，并用 Academic Catalyst（`DESIGN.md`）重绘，而不是搬迁 legacy `exam-v2.html` 的刚果红视觉。

## What Changes

- Implement Tab2 题库管理 UI：文件夹（QuestionSet）列表/新建/删除、集内题目网格、卸题、空/载/错态；对接 exam-bank APIs。
- Implement Tab4 考试列表 UI：创建 Draft 考试、列表 + 状态 soft chip、发布确认、Draft 删除、可选「从题库集挂题」；对接 exam APIs；Publish Gate 失败须可读展示。
- Add thin teacher FE clients (`examBankApi` / `examApi`，复用既有鉴权/token 模式)。
- Extend OpenSpec `exam-workbench-ui` with Tab2/Tab4 product requirements (beyond empty guidance).
- Visuals follow root `DESIGN.md` / Academic Catalyst; interaction skeleton may reference legacy exam-v2, not its theme.
- Explicitly out of scope: Tab3 历年真题、AI generate/OCR 接通、Word 导出、finalize/results、Agent 进工作台、整页重做 Tab1、修复后端可伪造 audit（可在 UI 诚实提示，服务端硬化另开任务）。

## Capabilities

### New Capabilities

- (none)

### Modified Capabilities

- `exam-workbench-ui`: Add Tab2 QuestionSet management and Tab4 ExamRecord list/create/publish/delete behaviors, authenticated API wiring, and Academic Catalyst empty/loading/error for those tabs.

## Impact

- Code: `frontend/teacher/src/` (pages/components/services); no FastAPI route changes required if backend already applied.
- Depends on: running backend with exam-bank + exam + question create/audit endpoints; teacher JWT.
- Docs: Doc 24/35/38, `DESIGN.md`; ADRs 0015/0016 for freeze/delete/publish semantics reflected in UI copy.
