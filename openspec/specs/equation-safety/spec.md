# equation-safety Specification

## Purpose

Defines ChemAI’s deterministic four-dimension chemical equation safety review, Audit Overall disposition, authenticated audit API, and the in-request audit workflow that gates incorrect equations before learner-facing release.

## Requirements

### Requirement: Four-dimension equation review is mandatory
Every chemical equation submitted for audit MUST be evaluated on coefficient balance, reaction conditions, product stability, and molecular structure before the system may treat it as release-safe.

#### Scenario: Balanced safe equation is accepted
- **WHEN** an equation passes balance and has no hard-fail on other dimensions
- **THEN** Audit Overall is `passed` and the report includes all four dimension results

#### Scenario: Hard fail blocks automatic release
- **WHEN** any hard-fail dimension result is `blocked` or equivalent hard fail
- **THEN** Audit Overall is `blocked` and the equation MUST NOT be treated as auto-releasable

### Requirement: Zero-error balance red line
Coefficient balancing MUST intercept unbalanced equations. An unbalanced equation MUST yield Audit Overall `blocked`.

#### Scenario: Unbalanced equation is intercepted
- **WHEN** reactant and product element atom counts differ
- **THEN** the balance dimension is `blocked` and Audit Overall is `blocked`

#### Scenario: Deterministic balance suite
- **WHEN** the 86-case coefficient-balance suite runs
- **THEN** every case MUST pass (86/86)

### Requirement: Dimension warnings do not alone block
Condition or product `warning` outcomes MUST appear in the audit report. Warnings alone MUST NOT set Audit Overall to `blocked`.

#### Scenario: Warning still overall passed
- **WHEN** balance and structure pass and only condition or product is `warning`
- **THEN** Audit Overall is `passed` and the warning details remain in the report

### Requirement: Audit Overall has two values
Audit Overall MUST be exactly `passed` or `blocked`. Dimension-level statuses MAY include `warning` or `failed` as defined for each dimension.

#### Scenario: Overall excludes warning
- **WHEN** a client inspects Audit Overall on any audit response
- **THEN** the value is only `passed` or `blocked`

### Requirement: Review outcomes are auditable
Each audit response MUST include enough detail to reconstruct per-dimension outcomes and the overall disposition for the submitted equation.

#### Scenario: Report reconstructs dimensions
- **WHEN** an equation is audited
- **THEN** the response includes the equation text, four dimension result objects, `overall_status`, and `overall_message`

### Requirement: Hazard and balance rules are deterministic
Hazardous substance / explosives / precursor matching and coefficient balance MUST use deterministic rules, not LLM judgment alone.

#### Scenario: Rule match blocks without LLM
- **WHEN** content matches a configured hazardous substance or precursor rule
- **THEN** the system blocks based on the rule match regardless of any LLM confidence

### Requirement: In-request audit workflow states
An audit request MUST progress through normalize, dimension evaluation, and overall disposition states. Invalid input that cannot be normalized or parsed MUST end in a blocked or failed disposition with an explanatory message, not a silent pass.

#### Scenario: Workflow reaches disposition
- **WHEN** a well-formed equation string is submitted for audit
- **THEN** the system normalizes, evaluates all four dimensions, and returns a final Audit Overall

#### Scenario: Unparseable equation does not pass
- **WHEN** the equation cannot be parsed after normalization
- **THEN** Audit Overall is not `passed`

### Requirement: Authenticated composite audit API
The system MUST expose `POST /api/question/audit` that accepts an equation string and returns an AuditReport. The path MUST NOT be on the auth middleware whitelist. Callers MUST present a valid access token and hold teacher-or-admin permission to create questions.

#### Scenario: Audit without token
- **WHEN** a client calls `/api/question/audit` without a Bearer token
- **THEN** the system responds 401

#### Scenario: Student denied audit API
- **WHEN** a student session calls `/api/question/audit`
- **THEN** the system responds 403

#### Scenario: Teacher audit success
- **WHEN** a teacher with question-create permission posts a valid equation
- **THEN** the system responds 200 with an AuditReport body

### Requirement: Minimal normalization before parse
Before dimension checks, the system MUST accept `→`, `=`, and `->` separators, strip outer `$` / mhchem wrappers when present, and convert Unicode or LaTeX numeric subscripts to ASCII digits for parsing.

#### Scenario: ASCII arrow forms parse
- **WHEN** an equation uses `->` or `=` as the separator
- **THEN** the engine parses reactants and products for balance evaluation
