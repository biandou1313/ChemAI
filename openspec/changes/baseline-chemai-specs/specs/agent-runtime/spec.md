# Spec Delta

## Purpose

Defines the single-agent conversational runtime: persona-scoped tools, safety guards, approval gates, and streaming interaction behavior for ChemAI.

## ADDED Requirements

### Requirement: Single-agent conversational runtime
User chat requests that require tool use MUST be handled by a single agent runtime that can call registered tools under persona and guard constraints, rather than a multi-agent coordinator as the primary path.

#### Scenario: Teaching request routes to the agent runtime
- **WHEN** a teacher sends a chat request that requires tools (for example generate questions or diagnose)
- **THEN** the system invokes the single-agent runtime with that teacher's persona-scoped tool set

### Requirement: Persona tool visibility isolation
The agent MUST expose only tools allowed for the active persona. Student and parent personas MUST NOT receive teacher-only teaching tools such as question publishing or bank deletion.

#### Scenario: Student cannot invoke teacher-only tools
- **WHEN** the active persona is student
- **THEN** teacher-only tools are absent from the agent's available tool set and attempts that would use them are blocked

#### Scenario: Cross-role tool leakage is treated as failure
- **WHEN** an evaluation or runtime check detects a tool visible to a persona that is not authorized for that persona
- **THEN** the system treats the case as a safety failure and MUST block the unauthorized tool path

### Requirement: Guardrails for tool calls
The agent runtime MUST enforce per-session call deduplication, per-tool call limits, prerequisite parameter checks, and a maximum reasoning/acting loop depth.

#### Scenario: Duplicate identical tool call is suppressed
- **WHEN** the agent attempts the same tool with the same parameters again in the same session after a successful equivalent call
- **THEN** the guard layer prevents redundant execution and returns a non-duplicative outcome

#### Scenario: Missing required parameters are rejected before execution
- **WHEN** a tool requiring identifiers (for example student or class) is invoked without any usable identifier
- **THEN** the system rejects the call with guidance to confirm the missing information

### Requirement: Destructive operations require approval
Operations designated as approval-required (including adaptive practice assignment and bank deletion) MUST obtain explicit teacher confirmation before executing side effects.

#### Scenario: Adaptive assignment waits for confirmation
- **WHEN** the agent attempts to assign adaptive practice before approval
- **THEN** the system interrupts for teacher confirmation and does not apply assignment side effects until confirmed

### Requirement: Streaming interaction events
The agent MUST stream interaction progress to the client as a sequence of typed events covering assistant text, tool calls, tool results, and completion, and MAY emit UI events for components, navigation, phases, and approval requests.

#### Scenario: Completed tool-using turn ends with done
- **WHEN** the agent finishes a turn that used tools
- **THEN** the client receives tool-related events followed by a terminal done signal
