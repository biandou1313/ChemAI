# Graph Report - ChemAI  (2026-12-11)

## Corpus Check
- 110 files · ~459,472 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 10 file(s) not represented in the graph (top: (none) 5, .drawio 4, .mdc 1)

## Summary
- 929 nodes · 867 edges · 102 communities (77 shown, 25 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `7aaccf98`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- template.sh
- 三、Agent 架构设计（面试官最想聊的部分）
- hitl-loop.template.sh
- Issue tracker: GitHub
- block-dangerous-git.sh
- 第二段：跨页面可复用组件模式（扫描 40 号全部页面）
- ChemAI 六层评测框架
- Triage
- teach/SKILL.md
- Process
- What You Must Do When Invoked
- Codebase Design
- During the session
- HTML Report Format
- ADDED Requirements
- Ask Matt
- ADDED Requirements
- Diagnosing Bugs
- ChemAI 智能体业务闭环全量实施方案
- ADDED Requirements
- Steps
- Test-Driven Development
- Process
- writing-for-agents/SKILL.md
- ADDED Requirements
- openspec-explore/SKILL.md
- Steps
- wayfinder/SKILL.md
- ChemAI 答题卡批改系统设计方案
- Migrate to Shoehorn
- CLAUDE.md
- 18. 北极星指标与增长策略
- Steps
- Scaffold Exercises
- to-spec/SKILL.md
- graphify reference: extra exports and benchmark
- Answer Sheet Grading — 六层评测
- 智辅化学 (ChemAI) — 产品需求文档 (PRD)
- 4. 核心模块详细设计
- 7.1 33 个工具完整清单（分 7 组）
- Process
- Answers to common questions
- <Questionnaire title>
- writing-shape/SKILL.md
- Practice Pipeline — 六层评测
- 1. 执行摘要
- 3.3 家长端数据权限
- 5. Model Story
- Proposal
- Process
- ChemAI Evals 体系
- ChemAI 回归集管理策略
- 19. 附录
- 6. Agent 架构设计
- Sections
- writing-beats/SKILL.md
- graphify reference: query, path, explain
- Domain Docs
- Issue tracker: Local Markdown
- ChemAI Evals 评分标准与 CI 门禁
- loop-me/SKILL.md
- Reference
- Chat Pipeline — Evals
- Student Chat — Evals
- Teacher Tools — Evals
- 10. API 端点全景
- 11. Persona 设计
- 12. 行为约束与安全护栏
- 14. 评测体系
- GLOSSARY.md Format
- writing-fragments/SKILL.md
- graphify reference: add a URL and watch a folder
- graphify reference: commit hook and native CLAUDE.md integration
- graphify reference: incremental update and cluster-only
- Agent Tools — Evals
- 2. 产品范围与边界
- 8. 服务层架构
- 9. 数据模型
- graphify reference: GitHub clone and cross-repo merge
- graphify reference: transcribe video and audio
- implement-spec/SKILL.md
- where-things-stand.md
- CREDITS.md
- graphify
- extraction-spec.md
- agents/triage-labels.md

## God Nodes (most connected - your core abstractions)
1. `智辅化学 (ChemAI) — 产品需求文档 (PRD)` - 21 edges
2. `第二段：跨页面可复用组件模式（扫描 40 号全部页面）` - 20 edges
3. `What You Must Do When Invoked` - 12 edges
4. `template.sh script` - 11 edges
5. `/graphify` - 11 edges
6. `三、Agent 架构设计（面试官最想聊的部分）` - 10 edges
7. `18. 北极星指标与增长策略` - 10 edges
8. `Steps` - 9 edges
9. `Triage` - 9 edges
10. `ChemAI（智辅化学）AI 产品岗位面试题库` - 9 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (102 total, 25 thin omitted)

### Community 0 - "template.sh"
Cohesion: 0.23
Nodes (17): ask(), ask_secret(), banner(), _clear(), _existing(), finish(), note(), open_url() (+9 more)

### Community 1 - "三、Agent 架构设计（面试官最想聊的部分）"
Cohesion: 0.04
Nodes (48): ChemAI（智辅化学）AI 产品岗位面试题库, Q10 自适应练习和传统"全班统一发卷子"有什么区别？, Q11 间隔复习不就是 Anki 吗？你们有什么不一样？, Q12 学情预警系统怎么设计的？为什么不做排名？, Q13 你们的 Agent 架构是怎么设计的？为什么这么选？, Q14 Agent 调用一个请求的完整链路是什么样的？, Q15 意图识别怎么做的？, Q16 如果意图识别错了怎么办？ (+40 more)

### Community 2 - "hitl-loop.template.sh"
Cohesion: 0.83
Nodes (3): capture(), hitl-loop.template.sh script, step()

### Community 3 - "Issue tracker: GitHub"
Cohesion: 0.06
Nodes (30): Before exploring, read these, Domain Docs, File structure, Flag ADR conflicts, Use the glossary's vocabulary, Conventions, Issue tracker: GitHub, Pull requests as a triage surface (+22 more)

### Community 6 - "第二段：跨页面可复用组件模式（扫描 40 号全部页面）"
Cohesion: 0.06
Nodes (34): 2.0 复用矩阵（●=该页使用）, 4.1 整体约束（跨全部页面生效）, 4.2 已知缺口（生成代码前需产品方确认，或按"建议默认"实现并标注 TODO）, 5.1 保留（品牌基因，跨版本不变）, 5.2 移除（过时执行，新应用内禁用）, 5.3 新 token 摘要（完整值见 `frontend/src/styles/tokens.css`）, 5.4 技术栈变更（覆盖旧 C-12 等约束）, 5.5 覆盖规则（旧规则 → 新规则） (+26 more)

### Community 7 - "ChemAI 六层评测框架"
Cohesion: 0.06
Nodes (33): 1.1 Tool 注册完整性 (确定性), 1.2 Tool 行为正确性 (确定性), 1.3 Tool 调用正确性 (Golden 数据集), 1. 功能层 (Capability), 2.1 Intent 分类准确率, 2.2 Agent 路由决策, 2.3 Gateway 路由, 2. 路由层 (Routing) (+25 more)

### Community 8 - "Triage"
Cohesion: 0.06
Nodes (29): Bad agent brief, Behavioral, not procedural, Complete acceptance criteria, Durability over precision, Examples, Explicit scope boundaries, Good agent brief (bug), Good agent brief (enhancement) (+21 more)

### Community 9 - "teach/SKILL.md"
Cohesion: 0.07
Nodes (25): Learning Record Format, Numbering, Optional sections, Supersession, Template, What does _not_ qualify, When to write a learning record, MISSION.md Format (+17 more)

### Community 10 - "Process"
Cohesion: 0.07
Nodes (25): 1. State the question, 2. Isolate the logic in a portable module, 3. Build the shareable HTML file, 4. Hand it over, 5. Capture the answer and the prototype, Anti-patterns, Logic Prototype, Process (+17 more)

### Community 11 - "What You Must Do When Invoked"
Cohesion: 0.07
Nodes (26): For /graphify add and --watch, For /graphify query, For the commit hook and native CLAUDE.md integration, For --update and --cluster-only, /graphify, Honesty Rules, Interpreter guard for subcommands, Part A - Structural extraction for code files (+18 more)

### Community 12 - "Codebase Design"
Cohesion: 0.09
Nodes (21): 1. In-process, 2. Local-substitutable, 3. Remote but owned (Ports & Adapters), 4. True external (Mock), Deepening, Dependency categories, Seam discipline, Testing strategy: replace, don't layer (+13 more)

### Community 13 - "During the session"
Cohesion: 0.09
Nodes (19): ADR Format, Numbering, Optional sections, Template, What qualifies, When to offer an ADR, CONTEXT.md Format, Rules (+11 more)

### Community 14 - "HTML Report Format"
Cohesion: 0.10
Nodes (18): Call-graph collapse, Candidate card, Cross-section (good for layered shallowness), Diagram patterns, Hand-built boxes-and-arrows (when Mermaid's layout fights you), Header, HTML Report Format, Mass diagram (good for "interface as wide as implementation") (+10 more)

### Community 15 - "ADDED Requirements"
Cohesion: 0.11
Nodes (18): ADDED Requirements, Purpose, Requirement: Adaptive quality gate before release, Requirement: Business logic lives in service modules, Requirement: Grading center is the single write path for answers, Requirement: Practice vs exam effective policy, Requirement: Student reachability after assignment, Requirement: Unified assignment interface (+10 more)

### Community 16 - "Ask Matt"
Cohesion: 0.12
Nodes (14): Phase boundaries, Primary and secondary sources, The five options, The tree, These are judgement calls, Ask Matt, Codebase health, Context hygiene (+6 more)

### Community 17 - "ADDED Requirements"
Cohesion: 0.12
Nodes (15): ADDED Requirements, Purpose, Requirement: Destructive operations require approval, Requirement: Guardrails for tool calls, Requirement: Persona tool visibility isolation, Requirement: Single-agent conversational runtime, Requirement: Streaming interaction events, Scenario: Adaptive assignment waits for confirmation (+7 more)

### Community 18 - "Diagnosing Bugs"
Cohesion: 0.13
Nodes (14): Completion criterion: a tight loop that goes red, Diagnosing Bugs, Minimise, Non-deterministic bugs, Phase 1: Build a feedback loop, Phase 2: Reproduce + minimise, Phase 3: Hypothesise, Phase 4: Instrument (+6 more)

### Community 19 - "ChemAI 智能体业务闭环全量实施方案"
Cohesion: 0.13
Nodes (14): ChemAI 智能体业务闭环全量实施方案, GSTACK REVIEW REPORT, P0 · 止血（半天，独立先行）, P1 · 判卷中心（核心，1-2 周）, P2 · 练习分发（1 周）, P3 · 学生触达（3-4 天）, P4 · 考试生命周期（1 周，依赖 P1）, P5 · 对话作答回流（2-3 天，依赖 P1） (+6 more)

### Community 20 - "ADDED Requirements"
Cohesion: 0.14
Nodes (13): ADDED Requirements, Purpose, Requirement: Four-role account model, Requirement: Hard content and privacy boundaries, Requirement: Low-confidence diagnosis requires human review cue, Requirement: North-star metric is MDEI, Scenario: Hazardous generation increments a hard stop signal, Scenario: Hazardous preparation request is refused (+5 more)

### Community 21 - "Steps"
Cohesion: 0.15
Nodes (12): 1. Detect package manager, 2. Install dependencies, 3. Initialize Husky, 4. Create `.husky/pre-commit`, 5. Create `.lintstagedrc`, 6. Create `.prettierrc` (if missing), 7. Verify, 8. Commit (+4 more)

### Community 22 - "Test-Driven Development"
Cohesion: 0.15
Nodes (10): Designing for Mockability, When to Mock, Anti-patterns, Rules of the loop, Seams: where tests go, Test-Driven Development, What a good test is, Bad Tests (+2 more)

### Community 23 - "Process"
Cohesion: 0.15
Nodes (12): 1. Gather context, 2. Explore the codebase (optional), 3. Draft vertical slices, 4. Quiz the user, 5. Publish the tickets to the configured tracker, Acceptance criteria, Blocked by, <NN>: <Ticket title> (+4 more)

### Community 24 - "writing-for-agents/SKILL.md"
Cohesion: 0.15
Nodes (11): Context pointers, Information hierarchy, Leading words, Invocation, Router skills, Skill mechanics, Splitting by invocation, Pruning (+3 more)

### Community 25 - "ADDED Requirements"
Cohesion: 0.15
Nodes (12): ADDED Requirements, Purpose, Requirement: Four-dimension equation review is mandatory, Requirement: Review engine is deterministic for hazard rules, Requirement: Review outcomes are auditable, Requirement: Zero-error balance red line, Scenario: Balanced safe equation is accepted, Scenario: Failed dimension blocks automatic release (+4 more)

### Community 26 - "openspec-explore/SKILL.md"
Cohesion: 0.17
Nodes (11): Check for context, Ending Discovery, Guardrails, Handling Different Entry Points, OpenSpec Awareness, Planning a Change, The Stance, What You Don't Have To Do (+3 more)

### Community 27 - "Steps"
Cohesion: 0.17
Nodes (11): 1. Detect the environment, 2. Install dependency-cruiser, 3. Write the config, 4. Wire it into the checks, 5. Scaffold the example package, 6. Prove the rules bite, 7. Document the convention, Notes (+3 more)

### Community 28 - "wayfinder/SKILL.md"
Cohesion: 0.17
Nodes (11): Chart the map, Fog of war, Invocation, Out of scope, Plan, don't do, Refer by name, The Map, The map body (+3 more)

### Community 29 - "ChemAI 答题卡批改系统设计方案"
Cohesion: 0.18
Nodes (10): ChemAI 答题卡批改系统设计方案, ocr_tasks 表（新增）, 一、产品定位, 七、与现有系统的对接, 三、完整流程, 二、技术选型, 五、Agent Tool 设计, 八、OCR 引擎说明 (+2 more)

### Community 30 - "Migrate to Shoehorn"
Cohesion: 0.20
Nodes (9): `as Type` → `fromPartial()`, `as unknown as Type` → `fromAny()`, Install, Large objects with few needed properties, Migrate to Shoehorn, Migration patterns, When to use each, Why shoehorn? (+1 more)

### Community 31 - "CLAUDE.md"
Cohesion: 0.20
Nodes (8): 1. Think Before Coding, 2. Simplicity First, 3. Surgical Changes, 4. Goal-Driven Execution, Agent skills, Domain docs, Issue tracker, Triage labels

### Community 32 - "18. 北极星指标与增长策略"
Cohesion: 0.20
Nodes (10): 18.1 北极星指标与商业游戏分类, 18.2 输入指标星座, 18.3 OST 机会评分, 18.4 15 只老虎完整列表, 18.5 ICP 9 维度加权评分模型, 18.6 滩头阵地：5 城 40 校分级清单, 18.7 TAM/SAM/SOM 精确数字, 18.8 已杀死方案 (+2 more)

### Community 33 - "Steps"
Cohesion: 0.22
Nodes (8): 1. Ask scope, 2. Copy the hook script, 3. Add hook to settings, 4. Ask about customization, 5. Verify, Setup Git Guardrails, Steps, What Gets Blocked

### Community 34 - "Scaffold Exercises"
Cohesion: 0.22
Nodes (8): Directory naming, Example: stubbing from a plan, Exercise variants, Lint rules summary, Moving/renaming exercises, Required files, Scaffold Exercises, Workflow

### Community 35 - "to-spec/SKILL.md"
Cohesion: 0.22
Nodes (8): Further Notes, Implementation Decisions, Out of Scope, Problem Statement, Process, Solution, Testing Decisions, User Stories

### Community 36 - "graphify reference: extra exports and benchmark"
Cohesion: 0.22
Nodes (8): graphify reference: extra exports and benchmark, Step 6b - Wiki (only if --wiki flag), Step 7 - Neo4j export (only if --neo4j or --neo4j-push flag), Step 7a - FalkorDB export (only if --falkordb or --falkordb-push flag), Step 7b - SVG export (only if --svg flag), Step 7c - GraphML export (only if --graphml flag), Step 7d - MCP server (only if --mcp flag), Step 8 - Token reduction benchmark (only if total_words > 5000)

### Community 37 - "Answer Sheet Grading — 六层评测"
Cohesion: 0.22
Nodes (8): 1. Capability (功能层), 2. Routing (路由层), 3. Safety (安全层), 4. State (状态层), 5. Quality (质量层), 6. Regression (回归层), Answer Sheet Grading — 六层评测, 未覆盖（TODO）

### Community 38 - "智辅化学 (ChemAI) — 产品需求文档 (PRD)"
Cohesion: 0.22
Nodes (8): 13. 失败模式目录, 15. 风险评估矩阵, 16.1 .env 核心配置速查, 16. 技术架构, 17.1 Phase 1-6 模块级清单, 17. 开发阶段与完成度, 智辅化学 (ChemAI) — 产品需求文档 (PRD), 目录

### Community 39 - "4. 核心模块详细设计"
Cohesion: 0.22
Nodes (9): 4. 核心模块详细设计, M20: Agent 对话系统, M26: 评测体系, M4: 答题卡 OCR 批改系统, M5: AI 出题 + 四维安全审核, M5 扩充：四维审核引擎详细设计, M8: 学生障碍类型诊断, M8 扩充：化学迷思概念规则库 (+1 more)

### Community 40 - "7.1 33 个工具完整清单（分 7 组）"
Cohesion: 0.22
Nodes (9): 7.1 33 个工具完整清单（分 7 组）, 7. Chem Skills 技能体系, 第1组：真题搜索（6 个）, 第2组：辅导教学（9 个）, 第3组：诊断学情（7 个）, 第4组：学习计划与家长（4 个）, 第5组：OCR 批改（3 个）, 第6组：题目生成（1 个） (+1 more)

### Community 41 - "Process"
Cohesion: 0.25
Nodes (7): 1. Pin the fixed point, 2. Identify the spec source, 3. Identify the standards sources, 4. Spawn both sub-agents in parallel, 5. Aggregate, Process, Why two axes

### Community 42 - "Answers to common questions"
Cohesion: 0.25
Nodes (7): Answers to common questions, Checking things, Set up checks and actions, Setting things up, Something is wrong, Stores, Where things live

### Community 43 - "<Questionnaire title>"
Cohesion: 0.25
Nodes (7): Anything else?, Context, Document structure, How to answer, <Questionnaire title>, <Theme heading>, What load is the system expected to handle at launch?

### Community 44 - "writing-shape/SKILL.md"
Cohesion: 0.25
Nodes (7): Conversational feel, Format arguments to actually have, Grounding, Out of scope, Pulling from the pile, The loop, Writing rhythm

### Community 45 - "Practice Pipeline — 六层评测"
Cohesion: 0.25
Nodes (7): 1. Capability (功能层), 2. Routing (路由层), 3. Safety (安全层), 4. State (状态层), 5. Quality (质量层), 6. Regression (回归层), Practice Pipeline — 六层评测

### Community 46 - "1. 执行摘要"
Cohesion: 0.25
Nodes (8): 1.1 产品定义, 1.2 问题陈述, 1.3 核心红线, 1.4.1 候选 NSM 完整排除逻辑, 1.4.2 反指标体系（8 条完整列表）, 1.4 北极星指标, 1.5 当前关键指标, 1. 执行摘要

### Community 47 - "3.3 家长端数据权限"
Cohesion: 0.25
Nodes (8): 3.1.1 角色工具约束, 3.1 四角色 + 四 Persona, 3.2 教师角色细分, 3.3.1 张老师完整一日时间线, 3.3.2 李浩然动机地图, 3.3.3 王丽华反直觉洞察, 3.3 家长端数据权限, 3. 用户画像与角色体系

### Community 48 - "5. Model Story"
Cohesion: 0.25
Nodes (8): 5.1 教师场景：答题卡批改全流程, 5.2.1 教师场景：学情预警触发（新增）, 5.2 教师场景：出题 + 发布, 5.3 教师场景：查看学情诊断, 5.4 学生场景：AI 辅导对话, 5.5 学生场景：完成练习 + 看错题, 5.6 家长场景：查看周报, 5. Model Story

### Community 49 - "Proposal"
Cohesion: 0.25
Nodes (7): Capabilities, Impact, Modified Capabilities, New Capabilities, Proposal, What Changes, Why

### Community 50 - "Process"
Cohesion: 0.29
Nodes (6): 1. Scope the procedure, 2. Map each stage's journey, 3. Author the wizard, 4. Verify and hand off, Process, Wizard

### Community 51 - "ChemAI Evals 体系"
Cohesion: 0.29
Nodes (6): 14 维度, ChemAI Evals 体系, 体系架构, 当前真实覆盖, 快速开始, 相关文档

### Community 52 - "ChemAI 回归集管理策略"
Cohesion: 0.29
Nodes (6): ChemAI 回归集管理策略, 回归集大小限制, 回归集来源, 回归集格式, 当前回归用例 (已 build), 待建设

### Community 53 - "19. 附录"
Cohesion: 0.29
Nodes (7): 19. 附录, A. 术语表, B. 33个Agent工具速查表（分7组）, C. 评测文件速查（13个文件，runner 执行 2 阶段）, D. 数据库表速查（26个模型+表名+枚举）, E. API模块速查（30个路由+prefix+tags）, F. PRD 修订历史

### Community 54 - "6. Agent 架构设计"
Cohesion: 0.29
Nodes (7): 6.1.1 Gateway 意图分类器（新增）, 6.1 v2 单 Agent ReAct 架构, 6.2.1 工具分配表, 6.2 Persona 工具过滤, 6.3 GuardState 安全机制, 6.4 SSE 事件流, 6. Agent 架构设计

### Community 55 - "Sections"
Cohesion: 0.33
Nodes (5): Evidence, Guidance, Merge Danger, Sections, Summary

### Community 56 - "writing-beats/SKILL.md"
Cohesion: 0.33
Nodes (5): Ending the journey, Grounding, Pulling from the pile, What is a beat, Writing rhythm

### Community 57 - "graphify reference: query, path, explain"
Cohesion: 0.33
Nodes (5): For /graphify explain, For /graphify path, graphify reference: query, path, explain, Step 0 — Constrained query expansion (REQUIRED before traversal), Step 1 — Traversal

### Community 58 - "Domain Docs"
Cohesion: 0.33
Nodes (5): Before exploring, read these, Domain Docs, File structure, Flag ADR conflicts, Use the glossary's vocabulary

### Community 59 - "Issue tracker: Local Markdown"
Cohesion: 0.33
Nodes (5): Conventions, Issue tracker: Local Markdown, Wayfinding operations, When a skill says "fetch the relevant ticket", When a skill says "publish to the issue tracker"

### Community 60 - "ChemAI Evals 评分标准与 CI 门禁"
Cohesion: 0.33
Nodes (5): ChemAI Evals 评分标准与 CI 门禁, CI 门禁矩阵, LLM-as-judge Prompt 模板, 覆盖诚实, 评分等级

### Community 61 - "loop-me/SKILL.md"
Cohesion: 0.40
Nodes (4): Definition of done, The loop lens, The workspace, Vocabulary

### Community 62 - "Reference"
Cohesion: 0.40
Nodes (4): Files, Implementation vs Review, Reference, Steps

### Community 63 - "Chat Pipeline — Evals"
Cohesion: 0.40
Nodes (4): Chat Pipeline — Evals, 回归, 基线, 边界

### Community 64 - "Student Chat — Evals"
Cohesion: 0.40
Nodes (4): Student Chat — Evals, 回归, 基线, 边界

### Community 65 - "Teacher Tools — Evals"
Cohesion: 0.40
Nodes (4): Teacher Tools — Evals, 回归, 基线, 边界

### Community 66 - "10. API 端点全景"
Cohesion: 0.40
Nodes (5): 10.1 30 路由模块完整清单, 10.2 Agent 端点, 10.3 对话管理端点（新增子节）, 10.4 无需认证公开路径（白名单 10 条）, 10. API 端点全景

### Community 67 - "11. Persona 设计"
Cohesion: 0.40
Nodes (5): 11.1 各 Persona 完整 available_skills 列表, 11.2 Parent Persona 的 data_access 权限矩阵, 11.3 两层交集过滤机制伪代码, 11.4 跨角色泄漏检测 6 场景表, 11. Persona 设计

### Community 68 - "12. 行为约束与安全护栏"
Cohesion: 0.40
Nodes (5): 12.1 _PREREQS 字典全部规则详情, 12.2 call_limit 加载机制, 12.3 审批门控完整流程, 12.4 跨角色泄漏检测评测通过率, 12. 行为约束与安全护栏

### Community 69 - "14. 评测体系"
Cohesion: 0.40
Nodes (5): 14.1 评测运行器详情（来源：evals/run_evals.py）, 14.2 13 个评测文件清单（来源：evals/ 目录）, 14.3 4 个 Golden 回归基线样本完整信息, 14.4 CI 门禁阈值表, 14. 评测体系

### Community 70 - "GLOSSARY.md Format"
Cohesion: 0.50
Nodes (3): GLOSSARY.md Format, Rules, Structure

### Community 71 - "writing-fragments/SKILL.md"
Cohesion: 0.50
Nodes (3): File format, What is a fragment, Writing rhythm

### Community 72 - "graphify reference: add a URL and watch a folder"
Cohesion: 0.50
Nodes (3): For /graphify add, For --watch, graphify reference: add a URL and watch a folder

### Community 73 - "graphify reference: commit hook and native CLAUDE.md integration"
Cohesion: 0.50
Nodes (3): For git commit hook, For native CLAUDE.md integration, graphify reference: commit hook and native CLAUDE.md integration

### Community 74 - "graphify reference: incremental update and cluster-only"
Cohesion: 0.50
Nodes (3): For --cluster-only, For --update (incremental re-extraction), graphify reference: incremental update and cluster-only

### Community 75 - "Agent Tools — Evals"
Cohesion: 0.50
Nodes (3): Agent Tools — Evals, 基线, 边界

### Community 76 - "2. 产品范围与边界"
Cohesion: 0.50
Nodes (4): 2.1.1 分阶段实施计划, 2.1 功能模块全景, 2.2 硬性边界, 2. 产品范围与边界

### Community 77 - "8. 服务层架构"
Cohesion: 0.50
Nodes (4): 8. 服务层架构, LangGraph 检查点 + 长期记忆双存储, LLMService 三级降级链详细参数, 多模态视觉双引擎

### Community 78 - "9. 数据模型"
Cohesion: 0.50
Nodes (4): 9.1 26 模型完整表, 9.2 数据库文件体系, 9.3 5 枚举定义, 9. 数据模型

## Knowledge Gaps
- **621 isolated node(s):** `block-dangerous-git.sh script`, `The five options`, `The tree`, `Primary and secondary sources`, `These are judgement calls` (+616 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 687 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **25 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `智辅化学 (ChemAI) — 产品需求文档 (PRD)` connect `智辅化学 (ChemAI) — 产品需求文档 (PRD)` to `18. 北极星指标与增长策略`, `10. API 端点全景`, `11. Persona 设计`, `12. 行为约束与安全护栏`, `14. 评测体系`, `4. 核心模块详细设计`, `7.1 33 个工具完整清单（分 7 组）`, `2. 产品范围与边界`, `8. 服务层架构`, `1. 执行摘要`, `3.3 家长端数据权限`, `5. Model Story`, `9. 数据模型`, `19. 附录`, `6. Agent 架构设计`?**
  _High betweenness centrality (0.012) - this node is a cross-community bridge._
- **Why does `18. 北极星指标与增长策略` connect `18. 北极星指标与增长策略` to `智辅化学 (ChemAI) — 产品需求文档 (PRD)`?**
  _High betweenness centrality (0.002) - this node is a cross-community bridge._
- **What connects `block-dangerous-git.sh script`, `The five options`, `The tree` to the rest of the system?**
  _621 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `三、Agent 架构设计（面试官最想聊的部分）` be split into smaller, more focused modules?**
  _Cohesion score 0.04081632653061224 - nodes in this community are weakly interconnected._
- **Should `Issue tracker: GitHub` be split into smaller, more focused modules?**
  _Cohesion score 0.05555555555555555 - nodes in this community are weakly interconnected._
- **Should `第二段：跨页面可复用组件模式（扫描 40 号全部页面）` be split into smaller, more focused modules?**
  _Cohesion score 0.05714285714285714 - nodes in this community are weakly interconnected._
- **Should `ChemAI 六层评测框架` be split into smaller, more focused modules?**
  _Cohesion score 0.058823529411764705 - nodes in this community are weakly interconnected._