# Design

## Context

Docs 24 / 35 / 38 and root `DESIGN.md` define the exam workbench as a four-tab teacher page with Tab 1 three modes and audit badges. Legacy `exam-v2.html` (Vue CDN) is a complete interaction reference but uses a forbidden warm-cream / Congo-red theme. Repo `frontend/teacher/` is empty (gitkeeps only); backend today exposes `POST /api/question/audit` only—generate, import, exam-bank, and exam CRUD are stubs. Prior explore locked slice A: scaffold + IA + Tab 1 UI + badges, Academic Catalyst visuals, mock/disabled for missing APIs.

## Goals / Non-Goals

**Goals:**

- Boot teacher Vite/React SPA with DESIGN tokens and antd baseline.
- Shared teacher Layout + exam workbench route with four tabs.
- Tab 1 three modes UI, question cards, KaTeX/mhchem, DESIGN audit chips.
- Optional demo wiring to `POST /api/question/audit` for badge realism.
- Honest empty/loading/error for Tabs 2–4 placeholders.

**Non-Goals:**

- Implementing `POST /api/question/generate`, OCR import pipeline, exam-bank, or exam publish APIs.
- Agent `_component: "exam-workbench"` embed.
- Porting legacy Vue/HTML or Google Fonts dependency for core UI.
- Student/parent surfaces.

## Decisions

1. **Stack** — `frontend/teacher` as Vite + React 19 + Tailwind 4 + antd 6 + KaTeX/mhchem (+ Marked if cards need markdown). Proxy `/api` → `localhost:8000` per doc 37.  
   _Alt:_ Keep Vue from prototype — rejected; doc 37 and CLAUDE.md mandate React teacher SPA.

2. **Visual source of truth** — Root `DESIGN.md` tokens as CSS variables / Tailwind theme. Oxford for system primary, Teal for AI generate, soft chips for audit.  
   _Alt:_ Restyle legacy cream theme — rejected; DESIGN forbids warm cream newspaper look.

3. **IA fidelity** — Four tabs and Tab 1 modes match doc 38 §1.2. Tabs 2–4 ship as structured empty states (CTA copy) rather than fake dense grids.  
   _Alt:_ Full mock data for all tabs — deferred; keeps this change reviewable and honest.

4. **Data strategy** — Local React state for canvas questions. Generate button uses fixture/mock append OR disabled + toast until generate API exists. Manual form can push a local card. Optional “审核演示” calls real `/api/question/audit` with a sample equation to populate badges.  
   _Alt:_ Block UI until all APIs land — rejected; UI design would stall.

5. **Component boundaries** — `ExamWorkbenchPage` owns tabs; `WorkbenchTab` owns modes; `QuestionCard` + `AuditBadges` shared; Layout/sidebar separate for reuse by Agent page later. Prefer antd Tabs/Form/Select/Button; custom only for chemistry chips/badges where DESIGN differs from antd defaults.

6. **Auth for demo audit** — If wiring audit, store/use teacher JWT the same way future SPA auth will (env or simple login stub). If auth UX is out of scope, document mock-only badges and a feature flag. Prefer a minimal token input or reuse existing login page if present; do not weaken backend RBAC.

7. **Prototype use** — Copy interaction sequences (mode switch, type chips with counts, variant toggle, modal types list) as behavior checklist; do not copy CSS hex or serif marketing titles as brand.

## Risks / Trade-offs

- **[Risk] Scaffold churn** — Empty folder means first Vite init may conflict with existing `.gitkeep` layout → Mitigation: replace gitkeeps with real tree; keep `frontend/teacher` as package root.
- **[Risk] Teachers confuse mock generate with production** — Mitigation: visible “演示数据 / API 未接通” banner when using fixtures.
- **[Risk] antd defaults clash with Oxford/Teal** — Mitigation: ConfigProvider theme tokens mapped to DESIGN; checklist before ship.
- **[Trade-off] Tabs 2–4 thin** — Faster ship; later changes fill with real APIs without redoing shell.
- **[Trade-off] Optional live audit** — Adds auth complexity; keep behind thin client helper and skip in CI if no server.

## Migration Plan

- Add `frontend/teacher` package; document `npm install && npm run dev` in change notes (not a new root README unless asked).
- No DB migration. Rollback = remove/disable teacher package entry; backend unchanged.
- Later changes: wire generate/import; promote Tabs 2–4; embed in Agent chat.

## Open Questions

- Whether this slice includes a minimal teacher login page for JWT, or badges stay fixture-only until auth UI lands (default: fixture badges + optional audit helper if token available).
