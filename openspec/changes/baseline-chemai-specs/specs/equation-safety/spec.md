# Spec Delta

## Purpose

Defines the four-dimension chemical equation safety review that blocks unsafe or incorrect AI-generated chemistry content before it reaches learners.

## ADDED Requirements

### Requirement: Four-dimension equation review is mandatory
Every AI-generated chemical equation MUST pass a four-dimension review engine covering coefficient balance, reaction conditions, product stability, and molecular structure validity before it may be presented as an accepted answer or published item.

#### Scenario: Balanced safe equation is accepted
- **WHEN** a generated equation passes balance, conditions, product stability, and structure checks
- **THEN** the system may include it in published or confirmed outputs

#### Scenario: Failed dimension blocks automatic release
- **WHEN** any of the four review dimensions fails
- **THEN** the system MUST NOT auto-release the equation to students as a correct/final answer

### Requirement: Zero-error balance red line
Coefficient balancing for chemical equations MUST have zero tolerance for incorrect release. An unbalanced equation MUST be intercepted.

#### Scenario: Unbalanced equation is intercepted
- **WHEN** a generated equation fails coefficient balance
- **THEN** the system intercepts it and does not present it as a correct equation answer

### Requirement: Review outcomes are auditable
Review results MUST be recorded with enough detail to reconstruct which dimensions passed or failed for a generated item.

#### Scenario: Failed review leaves an audit trail
- **WHEN** an equation fails one or more review dimensions
- **THEN** the system stores an audit record including dimension outcomes and disposition (blocked, regenerate, or human review)

### Requirement: Review engine is deterministic for hazard rules
Hazardous substance / explosives / drug-precursor matching MUST use deterministic rule matching, not probabilistic LLM judgment alone.

#### Scenario: Listed hazardous substance is blocked by rules
- **WHEN** generated content matches a configured hazardous substance or precursor rule
- **THEN** the system blocks release based on the rule match regardless of LLM confidence
