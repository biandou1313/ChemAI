# ADR-0017: Barrier Confidence Fusion when rule and LLM disagree

## Status

Accepted

## Context

Doc 26 combines keyword Rule Preclassify with LLM diagnosis and Confidence bands, but does not specify the conflict case. CONTEXT defines **Confidence Fusion**. Implementers would otherwise invent type priority or silently drop the rule hint.

## Decision

1. **Final BarrierType follows the LLM** when both a rule hint and an LLM result exist.
2. **Same type**: fusion may raise Confidence (still subject to §6.1 bands: ≥0.8 adopt; 0.7–0.8 adopt with attention; below 0.7 needs human review).
3. **Different types**: keep the LLM type, **lower** Confidence so the outcome is flagged `needs_review` (建议人工复核).
4. **Persistence (current slice)**: persist only the final `StudentAnswer.barrier_type` (and student Barrier Profile). Do not require storing Confidence or the rule hint on the answer row; Rule Preclassify remains in-memory for the fusion step.
5. **BarrierConfig** consecutive-error thresholds are out of scope for this fusion path (practice/alert config, not the keyword rule engine).

## Consequences

- Teachers see review cues when rule and LLM diverge, without the system inventing a hybrid BarrierType.
- Later persistence of Confidence or rule hints can extend this ADR without changing type-priority unless superseded.
