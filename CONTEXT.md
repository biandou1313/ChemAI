# ChemAI（智辅化学）

Glossary for the ChemAI high-school chemistry AI teaching platform. Use these canonical terms in issues, specs, code names, and reviews. Implementation details do not belong here.

## Core entities · 核心实体

**School / 学校**:
Top-level tenant container that owns grades, teachers, and school-scoped data.
_Avoid_: Organization, campus (unless distinguishing physical sites)

**Grade / 年级**:
A school year band under a school (e.g. 高一 / 高二 / 高三).

**Class / 班级**:
A teaching group under a grade that contains students and exam records.

**Teacher / 教师**:
A school staff member with approval status. Top-level Account.role is `teacher` (or `admin`); Teacher.role holds the sub-role overlay (`admin` / `教务管理员` / `学科组长` / `teacher`).
_Avoid_: treating Teacher.role as a fifth top-level login role

**Student / 学生**:
Learner in a class; holds barrier profile, practice tracking, and parent binding code.

**Parent / 家长**:
Guardian bound to one or more students via binding codes; receives reports and alerts only for bound children. Login credentials live on Account only — Parent has no password fields.

**Account / 账户**:
Unified login identity: username/password (credentials only here) linked 1:1 to exactly one of Teacher | Student | Parent. Top-level roles: `admin` | `teacher` | `student` | `parent`. Distinct from Agent **Persona** (prompt/tool visibility).
_Avoid_: storing passwords on Teacher/Student/Parent; conflating Account.role with Persona

**ExamRecord / 考试记录**:
A class-scoped exam, practice, or homework session with lifecycle state and aggregate stats. Owned by the creating Teacher; only that teacher (and admin) may update, publish, or delete it. After `Published`, the question list is frozen for this product slice (no add/remove, no unpublish).

**Question / 题目**:
A chemistry item with stem, options/answer, knowledge tags, difficulty, source, and audit status. At most one ExamRecord owns a Question at a time (single exam association).
_Avoid_: assuming one Question can sit on multiple exams without copy or a future join model

**QuestionSet / 真题集**:
Teacher-owned named collection of historical or custom items with region/year metadata; Doc24「题库文件夹」and `/exam-sets` refer to this same entity. System presets are non-deletable; deleting a set removes membership only, not Question rows.
_Avoid_: treating「题库文件夹」as a separate entity; conflating QuestionSet with HistoricalExam

**HistoricalExam / 历年真题**:
Preloaded gaokao/mock items used as RAG grounding for generation and search.

**StudentAnswer / 学生作答**:
One student's response to a question in an exam/practice, including correctness and barrier label.

## Learning concepts · 学习概念

**KnowledgePoint / 知识点**:
A node in the chemistry knowledge graph (name, category, error rate, related questions).

**ZPD / 最近发展区**:
Adaptive practice targeting zone: items slightly beyond current mastery for a barrier type.

**ReviewTask / 间隔复习任务**:
Ebbinghaus-spaced revisit of a wrong item across mastery levels 0–5.

**WarningLog / 学情预警**:
Automated alert for inactivity, score drop, high error rate, or new barrier appearance.

**StudentParentBinding / 亲子绑定**:
Link between parent and student established by a six-digit binding code.

## Diagnosis concepts · 诊断概念

**BarrierType / 障碍类型**:
Three-way root-cause label for a wrong answer: `concept` (概念理解型), `reading` (审题障碍型), `expression` (表述障碍型).
_Avoid_: error type, mistake category (use BarrierType)

**Barrier Profile / 障碍画像**:
Per-student distribution of the three barrier types summing to 1.0, updated after diagnosis.

**Confidence / 诊断置信度**:
Score on a diagnosis conclusion; values below 0.7 MUST surface “建议人工复核”.

**Confidence Fusion / 置信度融合**:
Combining a keyword Rule Preclassify hint with an LLM diagnosis into one final BarrierType and Confidence, then applying adoption bands (≥0.8 adopt; 0.7–0.8 adopt with attention; below 0.7 needs human review). When rule and LLM disagree on type, the final type follows the LLM and Confidence is lowered so the result is flagged for review. Confidence from fusion is not required to be persisted on StudentAnswer in the current slice.
_Avoid_: treating “fusion” as a separate stored engine product; mixing with BarrierConfig thresholds

**Rule Preclassify / 规则初筛**:
Keyword-pattern first pass that may suggest a BarrierType with mid-range Confidence (about 0.5–0.7) or mark the answer uncertain before LLM analysis. Distinct from BarrierConfig consecutive-error thresholds used for practice/alerts.
_Avoid_: calling BarrierConfig the diagnosis rule engine

**Teacher Override / 教师覆盖**:
Teacher-authored correction of a student's barrier profile or answer judgment that re-triggers downstream diagnosis when required.

## Questions & exams · 题目与考试

**QuestionType / 题型**:
`choice` | `fill` | `calc` | `experiment` | `inference`.

**Difficulty / 难度**:
`easy` | `medium` | `hard` | `competition` (competition is manual-entry only for generation).

**Exam State / 考试状态**:
Lifecycle: `Draft` → `AddingQuestions` → `Published` → `InProgress` → `Completed` (plus delete from Draft). While Draft, teachers may add/remove questions without requiring a transition into `AddingQuestions`.
_Avoid_: treating `AddingQuestions` as mandatory for every exam that has items

**Publish Gate / 发布门槛**:
An ExamRecord may move to `Published` only when it has ≥1 Question and every item has an explicit releasable audit disposition (unaudited or blocked items fail the gate). Dimension-level `warning` alone does not fail the gate.
_Avoid_: publishing with missing audit; treating dimension `warning` as a publish block

**Exam-Bank Visibility / 题库可见性**:
Non-preset QuestionSets are readable/writable only by the owning Teacher (and admin). System presets are readable by teachers in the school and not deletable.

**Exam Workbench / 出题工作台**:
Teacher four-tab surface for AI generation, manual entry, OCR import, and bank operations.

**Question Source / 题目来源**:
Provenance of an item: AI-generated, manual, daily practice, or OCR import — never fabricated.

**Four-Dimension Audit / 四维安全审核**:
Deterministic review of chemical equations across four dimensions: coefficient balance, reaction conditions, product stability, molecular structure. Per-dimension outcomes may include `warning`; the composite **Audit Overall** is only `passed` or `blocked`.
_Avoid_: treating dimension-level `warning` as overall status; using LLM alone for hazard/balance judgment

**Audit Overall / 审核综合结果**:
Equation-level disposition after four-dimension review: `passed` (may surface to users; warnings remain in the report) or `blocked` (must not auto-release as a correct/final equation). Hard block is driven by failed balance (and other configured hard fails); condition/product warnings alone do not block. Persist Overall onto the Question so Publish Gate can read it.
_Avoid_: treating dimension `warning` as overall `blocked`; leaving published exams with unaudited items

## Agent concepts · Agent 概念

**Persona / 角色人格**:
One of `teacher` | `student` | `parent` | `tutor`; controls system prompt and visible tool set.

**Gateway / 意图网关**:
Pre-agent classifier that routes `chat` vs `navigate` and may suggest tools / LLM provider.

**GuardState / 护栏状态**:
Per-request safety layer: prereqs, call limits, dedupe, approval gates, recursion cap.

**TOOL_META / 工具元数据**:
Registry mapping tools to personas and `call_limit`; intersects with Persona YAML whitelist.

**ReAct Agent / 单智能体**:
LangGraph `create_react_agent` v2 path: one agent selects among persona-filtered tools.

**SSE Event / 流式事件**:
Server-sent stream types such as text, tool_call, tool_result, component, navigate, approval, done.

**Approval Gate / 审批门控**:
Interrupt requiring teacher confirmation before destructive tools execute side effects.

## OCR concepts · OCR 概念

**UploadSession / 上传会话**:
Tracks a batch of answer-sheet uploads through preview → ready → grade/import → done/cancel.

**UploadSession State / 上传会话状态**:
Includes uploaded, previewing, ready, processing, completed/failed, and degradation-in-progress variants.

**OCR Engine Chain / OCR 引擎降级链**:
Sheet images: PP-OCRv6 → Baidu OCR → VLM; PDFs: MinerU → Baidu → VLM.

**StudentSubmission / 学生提交**:
Per-student sheet artifact for an exam: raw image, graded image, answers, score.

**Grading Task / 批改任务**:
Teacher-facing unit that holds OCR raw output and per-question grade results for a sheet.

## Safety & product boundaries · 安全与产品边界

**Hazardous Content Ban / 危险内容禁令**:
System never emits detailed preparation steps for hazardous or controlled chemicals.

**MDEI / 月诊断错题数**:
North-star metric: Monthly Diagnosed Error Items.
_Avoid_: weekly active teachers as the primary success metric
