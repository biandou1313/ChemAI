# ADR-0016: Exam Publish Gate and frozen Published question list

## Status

Accepted

## Context

Equation red line (ADR-0014) and CONTEXT **Publish Gate** require that Published exams never ship unaudited or blocked items. Doc 24 also pushes student practice-list side effects and finalize/export; those are deferred. Teachers need a clear Draft → Published cut without silent audit bypass.

## Decision

1. **Publish Gate**: Transition to `Published` only when the exam has ≥1 Question and every item has an explicit releasable audit disposition. Missing/pending/`blocked` fail the gate. Dimension-level `warning` alone does not fail publish.
2. **Metadata on publish**: Set `status=Published`, `published_at`, `question_count`, and class headcount into `participant_count` (flat columns—not a `question_stats` blob).
3. **Freeze**: After `Published`, this slice forbids add/remove questions and forbids unpublish. Finalize/results/student practice list remain later changes.
4. **Ownership**: ExamRecord stores creating Teacher; only that teacher (and admin) may update, publish, or delete. Draft-only delete.

## Consequences

- Workbench/persist paths must write audit disposition onto Question before publish can succeed.
- `AddingQuestions` remains in the Exam State vocabulary but is not required as a transition while Draft allows ± questions.
