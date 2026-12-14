# exam-workbench-ui Specification

## Purpose

Defines teacher-facing exam workbench UI behavior: Academic Catalyst layout, four-tab navigation, Tab 1 three sourcing modes, question cards with four-dimension audit badges, and empty/loading/error states before full generate/bank APIs exist.

## Requirements

### Requirement: Teacher SPA hosts the exam workbench
The teacher frontend MUST provide a routable exam workbench page inside a shared teacher shell (sidebar + main content) using the Academic Catalyst tokens from project `DESIGN.md` (Oxford primary, Teal for AI actions, page canvas `#f7f9fc`).

#### Scenario: Workbench route renders under shell
- **WHEN** an authenticated teacher opens the exam workbench route
- **THEN** the page shows the teacher shell and the workbench title area inside the main content pane

#### Scenario: Brand colors are Academic Catalyst
- **WHEN** the workbench primary and AI actions are inspected
- **THEN** system primary actions use Oxford Blue and AI-primary actions use Teal, not warm-cream or Congo-red as the brand theme

### Requirement: Four-tab workbench navigation
The exam workbench MUST expose exactly four tabs: 出题工作台, 题库管理, 历史真题库, and 考试列表. The active tab MUST be visually indicated. Switching tabs MUST change the content pane without a full page reload.

#### Scenario: Default tab is workbench
- **WHEN** the exam workbench page loads
- **THEN** Tab 出题工作台 is active

#### Scenario: Tab switch updates content
- **WHEN** the teacher selects 题库管理
- **THEN** the content pane shows the bank tab body (implemented UI or an empty state that explains the next action)

### Requirement: Tab 1 offers three sourcing modes
Tab 出题工作台 MUST offer three client-side modes: AI 生成 (default), 手动录入, and OCR 导入. Mode switch MUST update the controls panel without leaving Tab 1.

#### Scenario: AI mode is default
- **WHEN** Tab 出题工作台 is active and no mode override is set
- **THEN** AI 生成 mode controls are visible

#### Scenario: Manual and OCR modes reachable
- **WHEN** the teacher selects 手动录入 or OCR 导入
- **THEN** the corresponding mode panel replaces the AI controls

### Requirement: AI mode exposes generation controls
In AI 生成 mode the UI MUST provide: multi-select question-type chips with optional counts, difficulty select (`easy` / `medium` / `hard` / `competition`), knowledge-point multi-select control, optional variant toggle, target folder select or create affordance, and an AI generate action styled as a Teal AI button.

#### Scenario: Generate control present
- **WHEN** AI 生成 mode is active
- **THEN** the teacher can see type chips, difficulty, knowledge-point control, and the AI generate button

#### Scenario: Unavailable backend is honest
- **WHEN** generate backend is not available in this slice
- **THEN** the generate action either uses documented mock results or shows a clear disabled/unavailable state with an explanatory message (MUST NOT silently pretend success against a real API)

### Requirement: Question cards show four-dimension audit badges
Each question card in the workbench canvas MUST show four dimension badges (配平 / 条件 / 产物 / 结构) using DESIGN soft-chip colors for pass / warn / block, and MUST surface Audit Overall as only `passed` or `blocked` when overall status is shown.

#### Scenario: Soft chips for dimension status
- **WHEN** a card displays dimension statuses
- **THEN** pass uses soft green chip, warn soft amber chip, and block soft red chip per `DESIGN.md` (not solid filled status buttons)

#### Scenario: Blocked overall is not emphasized as correct
- **WHEN** a card’s Audit Overall is `blocked`
- **THEN** the UI MUST NOT present the item as a verified correct answer ready for learner release

### Requirement: Equations render via KaTeX
Visible chemical equations and math in question cards and preview surfaces MUST render with KaTeX and mhchem when content uses `$...$` / `\ce{...}` forms. Raw ASCII formulas MUST NOT be the preferred display when the KaTeX path is available.

#### Scenario: Ce equation renders
- **WHEN** a card content includes a KaTeX/mhchem equation
- **THEN** the rendered output is textbook-style markup, not only plain text glyphs

### Requirement: Empty loading and error states
The workbench MUST provide empty, loading, and error presentations for Tab 1 canvas and for Tabs 2–4 when data is absent or a demo action fails. Empty copy MUST suggest the next action. Recoverable errors MUST offer retry or restore controls where applicable.

#### Scenario: Empty AI canvas
- **WHEN** Tab 1 AI mode has no questions and is not generating
- **THEN** an empty state explains configuring types/knowledge points and starting generation (or the mock equivalent)

#### Scenario: Bank tab empty guidance
- **WHEN** 题库管理 has no selected folder or no items
- **THEN** the empty state tells the teacher what to do next rather than only “暂无数据”
