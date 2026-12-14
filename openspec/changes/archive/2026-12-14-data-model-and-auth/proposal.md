# Proposal

## Why

ChemAI 已有数据模型（33）、权限认证（22）与 API（34）设计，但 `app/models`、`app/core/security`、Alembic 与鉴权中间件仍是空骨架。在 `phase-2/data-model` 一次落地**身份 + 组织 + 教学核 + OCR/家校表 + JWT/RBAC**，避免后续业务表在无租户边界/无鉴权下扩散。

## What Changes

- 按域实现 SQLAlchemy 模型（覆盖 33 核心链，约 24 实体 / 26 表口径；实现以 ER 为准）：组织、身份、教学（考试/题目/作答/知识点/复习/预警/题库关联）、OCR（上传会话/提交/批改任务）、家校（绑定/通知）。
- **代码布局（Eng Review 锁定 Smaller arrangement）**：`app/domain/{identity,org,teaching,ocr}/` + `app/auth/` + thin `app/api/`；废弃「仅平铺 stub 文件名」作为最终结构。
- 统一账户：`Account` 持有唯一凭据；家长 `POST /api/parent/login` 独立入口，验密走 Account。
- 顶层四角色 + Teacher 子角色：JWT/`Account.role` ∈ {`admin`,`teacher`,`student`,`parent`}；`Teacher.role` ∈ {`admin`,`教务管理员`,`学科组长`,`teacher`}。
- JWT（python-jose HS256；**access 15m / refresh 7d**）、三层鉴权、ROLE_PERMISSIONS（顶层 + 子角色 overlay）。
- Alembic：**同一 PR 内两段 revision**——① identity/org ② teaching/ocr；禁止 `create_all` 作为正式路径。
- **仍不在本 change**：Agent checkpoint/长期记忆表实现、完整业务 API 行为（可先有模型 + 鉴权壳）、frontend。

## Capabilities

### New Capabilities

- `account-identity`: 统一账户、三角色实体、Teacher 子角色、入驻审批、亲子绑定、家长凭据归属。
- `school-organization`: School→Grade→Class、任课关系、校级隔离。
- `auth-rbac`: JWT、白名单、ROLE_PERMISSIONS、端点权限、家长绑定前置校验。
- `teaching-data-model`: ExamRecord/Question/StudentAnswer/KnowledgePoint/ReviewTask/WarningLog/QuestionSet 等教学持久化契约与班级归属。
- `ocr-data-model`: UploadSession/StudentSubmission/GradingTask 状态与考试/班级关联。

### Modified Capabilities

- （无）主库 `openspec/specs/` 仍为空。baseline `roles-and-boundaries`「exactly four roles」按**会话顶层四角色**解释。

## Impact

- 代码：域包模型、`app/auth/*`、`app/api/*`、`app/core/{config,db}.py`、`alembic/`、测试。
- 依赖：sqlalchemy、alembic、python-jose、passlib、fastapi。
- 分支：`phase-2/data-model`。
- **Scope record (plan-eng-review):** feature answers: expand-to-teaching-core (D1=B); structure: domain packages (D2=B); accepted scope: 33 ER teaching+OCR+identity+org + auth stack under Smaller arrangement; pending remedies: JWT TTL/claims, role freshness, Depends vs middleware-only, alembic revision split, matrix column vocabulary.
