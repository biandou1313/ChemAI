# Proposal

## Why

教师端「考试工作台 / 出题工作台」是高频核心页（doc 24 / 38），但 `frontend/teacher/` 仍为空脚手架，无法验收 Academic Catalyst 视觉与四 Tab 交互。审核引擎与 `POST /api/question/audit` 已就绪，需要先落地可浏览的前端壳与 Tab1 出题区，把设计规范钉死，再联调 generate / 题库等后端。

## What Changes

- 初始化教师端 Vite + React 19 + Tailwind + antd + KaTeX/mhchem 工程，接入根目录 `DESIGN.md` 色板与组件约定（Oxford / Teal / `#f7f9fc`），**不**沿用 legacy `exam-v2.html` 的暖奶油 + 刚果红主题。
- 提供教师 SPA 基础 Layout（侧栏 + 主内容），挂载「考试工作台」页面。
- 实现四 Tab 信息架构：出题工作台 / 题库管理 / 历史真题库 / 考试列表（后三 Tab 可为占位空态，标明后续 API）。
- Tab1 三种子模式 UI：AI 生成、手动录入、OCR 导入；题目卡片列表含四维审核徽章与 Overall，色值遵循 DESIGN 软 chip。
- 生成/题库/真题/考试写路径在本切片用受控 mock 或禁用态；可选演示调用已有 `POST /api/question/audit` 展示徽章，不实现 generate/import/exam-bank 后端。
- 交互骨架参考 legacy 原型，组件实现为 React/antd，非 Vue CDN 移植。

## Capabilities

### New Capabilities
- `exam-workbench-ui`: 教师端考试工作台页面行为——布局、四 Tab、Tab1 三子模式、题目卡与审核徽章展示、空/载/错态，以及与 DESIGN.md 一致的视觉约束。

### Modified Capabilities
- （无）`equation-safety` 后端契约不变；本 change 只消费其 AuditReport 形状做展示。

## Impact

- 代码：`frontend/teacher/`（新建 Vite 工程、页面、组件、样式 tokens）；可能轻微触及静态托管/proxy 说明，不改 FastAPI 业务路由。
- API：只读可选依赖 `POST /api/question/audit`；不新增/修改后端规格。
- 依赖：React 19、Vite、Tailwind 4、antd 6、KaTeX、mhchem（与 doc 37 对齐）。
- 非目标：Agent 内嵌 `exam-workbench`、完整 generate/OCR/题库/考试 API、学生端页面、legacy HTML 原样搬迁。
