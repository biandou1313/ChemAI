# DESIGN.md — ChemAI Frontend Visual Rules

AI-executable visual constraints for ChemAI UI (docs 35 + 38). Theme: **Academic Catalyst（学术催化剂）** · Direction A · 现代学术蓝.

When building any page from doc 38 onward, treat every **必须** as required and every **禁止** as a hard fail.

## 1. Brand & information sources

**必须** keep three “voices” distinct by color:
- System voice = Oxford Blue `#002147` (nav, primary actions, titles)
- AI voice = Teal `#0d7377` (assistant bubbles, AI actions, chemistry accents)
- Paper voice = cool background `#f7f9fc` (page canvas)

**禁止** use purple-on-white / indigo marketing gradients, warm cream newspaper themes, or decorative glow stacks as the primary look.
**禁止** place floating promo badges or sticker callouts on hero/media regions.

## 2. Color tokens (exact values)

| Token | Value | Must use for |
|-------|-------|--------------|
| `--color-oxford` | `#002147` | Primary buttons, sidebar emphasis, title accent |
| `--color-oxford-hover` | `#001a38` | Oxford hover |
| `--color-teal` | `#0d7377` | AI bubbles, AI buttons, chemistry emphasis |
| `--color-teal-hover` | `#0a5c5f` | Teal hover |
| `--color-bg` | `#f7f9fc` | Page background |
| `--color-surface` | `#ffffff` | Cards, modals |
| `--color-surface-muted` | `#f1f5f9` | Sidebar / section fills / hover wash |
| `--color-text` | `#0f172a` | Body text |
| `--color-text-secondary` | `#475569` | Meta, timestamps, helper labels |
| `--color-text-muted` | `#94a3b8` | Placeholders, disabled |
| `--color-border` | `#e2e8f0` | Card borders, dividers |
| `--color-border-strong` | `#cbd5e1` | Focused inputs, strong splits |
| `--color-error` | `#b43c28` | Errors, delete, audit block |
| `--color-success` | `#2c6e49` | Success, correct, audit pass |
| `--color-link` | `#2563eb` | Links |

Semantic status chips (**必须** shallow-bg + deep-text, not solid filled buttons):

| Status | Background | Text |
|--------|------------|------|
| Pass 通过 | `#e7f2ec` | `#2c6e49` |
| Warn 警告 | `#fdf3e3` | `#b45309` |
| Block 阻断 | `#fbeae7` | `#b43c28` |

Difficulty tags (**必须**): easy=teal, medium=blue, hard=red (green→blue→red metaphor).
Barrier tags (**必须** parallel colors, no rank): concept=purple, reading=blue, expression=teal.

**禁止** invent alternate brand hex values for the same roles.
**禁止** use pure red/green fills for status chips when the soft tag style is specified.

## 3. Typography

**必须** use system Chinese sans for UI copy: `PingFang SC, Microsoft YaHei, Noto Sans SC, sans-serif`.
**必须** use `JetBrains Mono` for chemistry formulas, code, and numeric tables needing alignment.
**必须** render visible equations with KaTeX + mhchem (`\ce{...}`).

**禁止** default to Inter / Roboto / Arial as the brand face.
**禁止** load Google Fonts as a hard dependency for core Chinese UI.
**禁止** show raw `H2O` / `SO4^2-` in teacher/student-facing surfaces when KaTeX path is available.

Suggested scale (must stay consistent within a page):
- Page title ~20–24px bold
- Section title ~16–18px semibold
- Body ~14px
- Meta / chips ~12px

## 4. Spacing, radius, shadow

**必须** space with a 4px grid (prefer 8 / 12 / 16 / 24 / 32).
**必须** use radius tokens only: `8` (buttons/inputs), `12` (cards/AI bubbles), `16` (modals), `9999` (pills).
**必须** use soft elevation only: ~1px / 4px / 12px blur shadows; hover may lift one step.

**禁止** arbitrary large radii on dense teacher tables.
**禁止** multi-layer neon / glow shadows.

## 5. Components

### Buttons
**必须** provide these variants only for standard actions:
- Primary: Oxford fill + white text
- Secondary: Oxford outline + transparent fill
- AI: Teal fill + white text
- Icon: icon-only toolbar actions

**必须** button radius 8px; hover darkens + slight lift; press scales slightly down.
**禁止** use Teal primary for non-AI system submits.
**禁止** rounded-full pill buttons for primary form submits.

### Cards
**必须** default cards: white surface, `#e2e8f0` border, light hover shadow.
**必须** emphasis cards: optional 4px Oxford top bar for “current/in-progress”.
**必须** semantic cards: soft status fill + left accent edge.

**禁止** wrap every static paragraph in a bordered card “for polish”.

### Forms & inputs
**必须** standard inputs: 8px radius, `#e2e8f0` border; focus → stronger border + light blue halo.
**必须** chat composer may use underline-only minimal input.
**必须** validation errors: red border + red helper text under the field.

### Agent chat (doc 38)
**必须** AI bubble: teal-tinted background (e.g. `#e0f2f1`), left-aligned, radius 12px.
**必须** user bubble: white + light gray border, right-aligned.
**必须** approval cards: yellow border + cream background with confirm/cancel.
**禁止** style AI messages with Oxford solid fills (that reads as system commands).

### Charts
**必须** use ECharts for KPI / trend / distribution / heatmaps.
**必须** chart accents stay within Oxford / Teal / semantic palette.
**禁止** rainbow categorical palettes that clash with Academic Catalyst.

### Empty / loading / error
**必须** empty states explain the next action (not only “暂无数据”).
**必须** loading use a restrained indicator (e.g. three-dot bounce), not blocking full-page spinners for every fetch.
**必须** errors state what failed and offer retry when recoverable.

## 6. Layout & breakpoints

| Breakpoint | Range | Layout |
|------------|-------|--------|
| Mobile | `<768px` | Single column; top bar + content + bottom tabs (student/parent) |
| Tablet | `768–1023px` | Teacher: icon-collapsed sidebar + main; AI panel on demand |
| Desktop | `≥1024px` | Teacher: sidebar + main + AI panel; recommend `≥1280px` width |
| Mobile design viewport | `430×900` | Student/parent QA acceptance viewport (content shell ~390×844) |

**必须** keep teacher desktop information-dense (tables, tools).
**必须** keep student/parent mobile card-first with large tap targets.
**禁止** force teacher three-column desktop layout onto phone widths.
**禁止** show other students’ rankings or scores on student/parent surfaces.

## 7. Chemistry-specific UI

**必须** show four-dimension audit badges on AI-generated items: pass / warn / block per doc 38 colors.
**必须** hide `blocked` items from student-facing delivery UIs.
**必须** keep equation display textbook-correct via KaTeX/mhchem after audit.

**禁止** release or emphasize blocked equations as “correct answers”.

## 8. Quick checklist before shipping UI

- [ ] Oxford / Teal / `#f7f9fc` roles respected
- [ ] Status uses soft chips (`#e7f2ec` / `#fdf3e3` / `#fbeae7`)
- [ ] Radii only 8 / 12 / 16 / 9999
- [ ] Equations via KaTeX + mhchem
- [ ] Breakpoint behavior matches §6
- [ ] No peer rankings on student/parent views
