# CLAUDE.md

Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.

## Project: ChemAI（智辅化学）

ChemAI is a three-client AI Agent teaching platform for Chinese high-school chemistry (teacher / student / parent). Product design lives under `docs/设计文件/`; the meta process lives in `00-总体开发方案.md`. Domain vocabulary: `CONTEXT.md`. Frontend visual rules: `DESIGN.md`.

### Tech stack (authoritative: doc 37)

| Layer | Choice |
|-------|--------|
| Backend | FastAPI + Uvicorn, SQLAlchemy 2 + Alembic |
| DB | SQLite + WAL (dev); MySQL optional (prod); ChromaDB for vectors |
| Agent | LangGraph `create_react_agent` (v2 single-agent); AsyncSqliteSaver + AsyncSqliteStore |
| LLM | Qwen-turbo primary → DeepSeek fallback → MiMo-V2.5 (vision/search) |
| Equation safety | Deterministic four-dimension audit + RDKit (not LLM alone) |
| Teacher UI | React 19 + Vite + Tailwind + antd + ECharts + KaTeX/mhchem |
| Student/Parent UI | Mobile-first lightweight pages under `frontend/m/` |
| OCR | PP-OCRv6 default → Baidu edu OCR → VLM; PDF via MinerU |
| Desktop | pywebview + PyInstaller |
| Tests / evals | Pytest; `scripts/run_evals.py` (doc 31 / phase 52) |

### Architecture rules

- **Business logic lives in `app/services/`**. Agent tools and chem skills are thin adapters (ADR-0012).
- **Equation red line:** never release AI equations that fail four-dimension audit (balance / conditions / products / structure).
- **Persona isolation:** tool visibility = YAML whitelist ∩ TOOL_META; no cross-role leakage.
- **Destructive ops** (e.g. assign adaptive practice, delete bank) require approval gate.
- Prefer design docs (19–41) over inventing APIs, enums, or page layouts.

### Toolchain (from `00-总体开发方案.md`)

```
Think:    /office-hours  /plan-ceo-review  /plan-eng-review     ← Gstack
Align:    /grill-with-docs → CONTEXT.md + ADR                  ← Matt Skills
Spec:     /opsx:propose → /opsx:apply → /opsx:archive          ← OpenSpec
Implement: RED tests → GREEN code → refactor                   ← TDD
Quality:  L1 unit → L2 integration → L3 Golden                 ← Evals
Flow:     /review /code-review /cso /qa /ship /retro           ← Gstack + Matt
Gate:     git push no-mistakes + hooks + CI                    ← no-mistakes
```

- Design already decided in docs → go OpenSpec propose/apply; do not re-litigate with office-hours.
- Fuzzy boundary → `/grill-with-docs` first.
- Commits: Conventional Commits `{type}({scope}): {description}` (scopes: model / auth / exam / diagnosis / ocr / agent / ui / …).
- Prefer `git push no-mistakes` over raw `git push origin` when the gate is initialized.

### Frontend

Obey `DESIGN.md` (Academic Catalyst). Teacher SPA in `frontend/teacher/`; student/parent in `frontend/m/`. Page specs: doc 38.

### Directory map

| Path | Owns |
|------|------|
| `app/` | FastAPI, models, API routers, services, scheduler |
| `agent/` | ReAct agent, tools, personas, guard, gateway, MCP |
| `frontend/teacher/` | Teacher React SPA |
| `frontend/m/` | Student / parent mobile-first pages |
| `tests/` | Unit + integration |
| `evals/` | Golden datasets + feature evals |
| `docs/设计文件/` | Product design specs (19–41) |
| `docs/adr/` | Architecture Decision Records |
| `openspec/` | Spec-driven changes |
| `data/` | Local DB / ChromaDB runtime data |

## Agent skills

### Issue tracker

Issues live as local markdown under `.scratch/<feature>/`. See `docs/agents/issue-tracker.md`.

### Triage labels

Default triage vocabulary: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`. See `docs/agents/triage-labels.md`.

### Domain docs

Single-context layout: root `CONTEXT.md` + `docs/adr/`. See `docs/agents/domain.md`.

## gstack (recommended)

This project uses [gstack](https://github.com/garrytan/gstack) for AI-assisted workflows.
Install it for the best experience:

```bash
git clone --depth 1 https://github.com/garrytan/gstack.git ~/.claude/skills/gstack
cd ~/.claude/skills/gstack && ./setup --team
```

Skills like /qa, /ship, /review, /investigate, and /browse become available after install.
Use /browse for all web browsing (Aside first, the bundled gstack browser as fallback). Use ~/.claude/skills/gstack/... for gstack file paths.

## graphify

This project has a knowledge graph at `graphify-out/`.

- For codebase questions, run `graphify query "<question>"` when `graphify-out/graph.json` exists.
- After modifying code, run `graphify update .` (AST-only, no API cost).
