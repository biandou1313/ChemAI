# barrier-diagnosis Specification

## Purpose

Defines ChemAI batch barrier diagnosis: keyword Rule Preclassify, LLM analysis, Confidence Fusion into a final BarrierType, student profile aggregation, class distribution reads, and teacher overrides under authentication.

## Requirements

### Requirement: Rule Preclassify before LLM
For each undiagnosed wrong StudentAnswer in a batch, the system MUST run keyword Rule Preclassify in memory and produce either a suggested BarrierType with mid-range confidence or an uncertain marker. Rule hints MUST NOT be required to persist on the answer row. BarrierConfig consecutive-error thresholds MUST NOT gate this preclassify step in this capability.

#### Scenario: Keyword hit yields mid-range hint
- **WHEN** a wrong answer's text matches a reading-barrier keyword pattern
- **THEN** Rule Preclassify yields a reading hint with confidence in the mid-range band used for rules (about 0.5–0.7) without writing a separate rule column

#### Scenario: No keyword hit is uncertain
- **WHEN** a wrong answer matches no rule patterns
- **THEN** Rule Preclassify marks the item uncertain and still allows LLM analysis

### Requirement: Batch diagnosis with Confidence Fusion
The system MUST provide an authenticated batch diagnosis operation for an ExamRecord that selects wrong StudentAnswer rows lacking a barrier label (up to a documented per-batch cap), runs Rule Preclassify, invokes the LLM classifier, applies Confidence Fusion per ADR-0017, and persists only the final barrier type of `concept`, `reading`, or `expression` on each successfully analyzed answer. The operation MUST return analyzed and failed counts and MUST surface `needs_review` when fused confidence is below 0.7 or when rule and LLM types disagree. Students MUST NOT invoke this operation. Fused Confidence MUST NOT be required to persist on StudentAnswer in this slice.

#### Scenario: Teacher runs fused diagnosis on undiagnosed wrongs
- **WHEN** a teacher with diagnosis update permission runs batch diagnosis for an exam that has undiagnosed wrong answers
- **THEN** successful analyses write final barrier_type on those answers and the response reports analyzed_count, failed_count, and per-item needs_review where applicable

#### Scenario: Rule and LLM type conflict flags review
- **WHEN** Rule Preclassify suggests one BarrierType and the LLM returns a different BarrierType
- **THEN** the persisted type is the LLM type and the item is marked needs_review

#### Scenario: Student denied run-llm
- **WHEN** a student calls the batch diagnosis endpoint
- **THEN** the system denies the request

### Requirement: Aggregate student barrier profile after diagnosis
After diagnosis updates answers for a student, the system MUST recompute that student's barrier profile as shares of concept/reading/expression over diagnosed wrong answers, ensure all three keys are present (missing types as 0.0), and persist the profile on the student record. Shares MUST be normalized so they sum to 1.0 when at least one diagnosed wrong exists.

#### Scenario: Profile rebuilt from diagnosed wrongs
- **WHEN** diagnosis completes for a student who has diagnosed wrong answers of mixed barrier types
- **THEN** the student's barrier profile JSON contains concept, reading, and expression keys whose values sum to 1.0 within rounding tolerance

### Requirement: Class barrier distribution read API
The system MUST provide an authenticated read of barrier distribution for a class and exam that returns per-student profile (or exam-scoped aggregation), dominant barrier, and class_barrier_distribution counts for the three types. Unauthenticated callers MUST receive 401. When the latest batch response included needs_review for answers, the read path MAY echo review cues for that request cycle without requiring a persisted confidence column.

#### Scenario: Unauthenticated barrier GET rejected
- **WHEN** a client calls the class/exam barrier distribution endpoint without a Bearer token
- **THEN** the system responds 401

#### Scenario: Low fused confidence flagged for review
- **WHEN** an answer's fused confidence is below 0.7
- **THEN** the run-llm (and related) payload marks that conclusion as needing human review

### Requirement: Teacher can override student barrier profile
Authenticated teachers and admins MUST be able to override a student's barrier profile with an explicit barrier type and a non-empty reason. The system MUST persist the override effect on the student profile and retain the reason for audit. After a successful override, the overridden profile is the authoritative final state for that student (subsequent reads MUST NOT keep emphasizing stale fusion needs_review for the overridden profile). Students and parents MUST NOT be allowed to override.

#### Scenario: Teacher override updates profile
- **WHEN** a teacher submits an override with a valid barrier type and reason for a student in scope
- **THEN** the student's barrier profile reflects the override and the reason is stored

#### Scenario: Parent denied override
- **WHEN** a parent calls the override endpoint
- **THEN** the system denies the request
