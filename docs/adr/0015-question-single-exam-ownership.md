# ADR-0015: One Question, one ExamRecord; deletes keep Question rows

## Status

Accepted

## Context

Doc 24 dual-channel selection mutates a shared `record_id` on Question, which fights bank reuse (one item in a QuestionSet and on multiple exams). The teaching model already has a nullable `Question.exam_id` FK. Grill-with-docs locked the exam-bank slice around that shape.

## Decision

1. **Cardinality**: A Question is owned by at most one ExamRecord at a time via `exam_id`. Attaching a Question that already has another exam fails (or requires detach first). Multi-exam reuse needs a later join table or copy-on-assign change—not this slice.
2. **Delete Draft exam**: Clear `exam_id` only; never cascade-delete Question rows.
3. **Delete QuestionSet**: Remove set + QuestionSetItems only; Question rows remain. System presets are non-deletable.

## Consequences

- Bank items can sit in a set without being exam-owned; hang-on-exam is exclusive.
- Historical/copy dual-channel and true M:N stay out of scope until a follow-up ADR/change.
