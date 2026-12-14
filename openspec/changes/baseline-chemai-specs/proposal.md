# Proposal

## Why

ChemAI 仓库已有完整设计文档（PRD、业务闭环实施方案、架构图），但 `openspec/specs/` 为空、应用代码尚未落仓。需要先把产品基线行为写入 OpenSpec，作为后续脚手架与功能变更的共同契约，避免「文档有、规格无、实现自由发挥」。

## What Changes

- 将 PRD / 业务闭环中已定案的核心行为沉淀为 OpenSpec 主规格（首次基线，非增量补丁）。
- 明确本仓库当前阶段范围：规格 + 最小可跑脚手架；不在本 change 复刻 PRD 中全部 26 个模块的实现。
- 记录架构硬约束：业务逻辑住在 service module；agent 工具与 chem_skills 一律为 adapter（ADR-0012）。
- 为下一步「最小骨架」列出可执行任务（目录、Agent 运行时、service 边界、四维审核占位）。

## Capabilities

### New Capabilities

- `roles-and-boundaries`: 四角色体系、硬性产品边界、隐私与安全红线、北极星指标约束。
- `equation-safety`: 化学方程式四维安全审核（配平/条件/产物/结构）与零错误放行规则。
- `agent-runtime`: 单 Agent ReAct（LangGraph）、Persona 工具过滤、GuardState、SSE 事件流。
- `teaching-loop`: 教学主闭环——练习分发、判卷中心、作答回流、诊断与触达的行为边界。

### Modified Capabilities

- （无）当前 `openspec/specs/` 为空，本 change 全部为新建能力。

## Impact

- 影响面：仅 OpenSpec 产物与后续脚手架任务；不修改业务运行时（仓库尚无 `app/` / `frontend/`）。
- 依赖来源：`docs/设计文件/PRD-智辅化学-Agent产品需求文档.md`、`docs/设计文件/业务闭环实施方案_20260912.md`。
- 后续 apply：按 tasks 创建最小项目骨架；完整模块实现拆到后续独立 change。
