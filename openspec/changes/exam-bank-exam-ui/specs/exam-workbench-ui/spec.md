# Spec Delta

## ADDED Requirements

### Requirement: Tab 题库管理 lists and mutates QuestionSets
When 题库管理 is active, the workbench MUST show the teacher's QuestionSets (and readable system presets) using Academic Catalyst layout (Oxford primary actions, standard cards, soft chips—not Congo-red legacy theme). Teachers MUST be able to create a named set and delete a non-preset set they own after an explicit confirm. Deleting a set MUST be presented as removing the folder/membership only (questions remain). Empty, loading, and error states MUST explain the next action or offer retry.

#### Scenario: Create set from Tab2
- **WHEN** the teacher creates a QuestionSet with a valid name on 题库管理
- **THEN** the new set appears in the folder list after a successful API response

#### Scenario: Delete non-preset set confirms
- **WHEN** the teacher deletes an owned non-preset set and confirms
- **THEN** the set disappears from the list and the UI does not claim that Question rows were destroyed

#### Scenario: Preset delete blocked in UI
- **WHEN** a system preset set is selected
- **THEN** the UI does not offer a successful delete path for that preset (control hidden or confirm fails with clear message)

### Requirement: Tab 题库管理 shows set membership
Selecting a QuestionSet MUST show its member questions in a grid or list. Teachers MUST be able to unlink a question from the set. The empty membership state MUST tell the teacher how to add questions (e.g. from 出题工作台 / import) rather than only “暂无数据”.

#### Scenario: Unlink question from set
- **WHEN** the teacher removes a question from the selected set
- **THEN** the membership UI updates and the question is no longer listed in that set

### Requirement: Tab 考试列表 creates and lists ExamRecords
When 考试列表 is active, the workbench MUST list the teacher's exams with lifecycle status shown as DESIGN soft status chips (at least Draft and Published distinguishable). Teachers MUST be able to create a Draft exam with class and title (name). Empty/loading/error states MUST follow Academic Catalyst guidance patterns.

#### Scenario: Create draft exam
- **WHEN** the teacher submits create-exam with class and title
- **THEN** a Draft exam appears in the list after success

#### Scenario: Status chips for exams
- **WHEN** the exam list includes Draft and Published items
- **THEN** each row/card shows a soft status chip reflecting that lifecycle state

### Requirement: Publish and Draft delete from 考试列表
Teachers MUST be able to publish a Draft exam after an explicit confirm. Publish Gate failures (empty exam, unaudited/blocked items) MUST surface a readable error (Toast or inline) and leave the exam Draft. Teachers MUST be able to delete a Draft exam after confirm; the UI MUST NOT offer delete as success for Published exams in this slice. After Published, the UI MUST NOT offer add/remove questions on that exam.

#### Scenario: Publish confirm then success
- **WHEN** the teacher confirms publish on a Draft exam that passes the server Publish Gate
- **THEN** the list shows the exam as Published

#### Scenario: Publish Gate failure is honest
- **WHEN** publish fails because items are unaudited or blocked
- **THEN** the UI shows an explanatory error and the exam remains Draft

#### Scenario: Draft delete confirm
- **WHEN** the teacher confirms delete on a Draft exam
- **THEN** the exam is removed from the list after success

### Requirement: Optional attach questions from QuestionSet
The 考试列表 (or an exam manage surface) MUST allow attaching questions to a Draft exam by question ids and/or by selecting a QuestionSet the teacher can use. Conflicts (question already on another exam) MUST show an explanatory error without silently stealing membership.

#### Scenario: Attach set to draft exam
- **WHEN** the teacher attaches an owned QuestionSet to a Draft exam and the server accepts
- **THEN** the exam’s question list reflects the attached items (or count) after refresh

### Requirement: Authenticated API clients for bank and exam
Tab2 and Tab4 data MUST load and mutate via authenticated calls to the exam-bank and exam HTTP APIs (Bearer token). Unauthenticated or 403 responses MUST not be presented as empty success; they MUST show auth/permission errors. These tabs MUST NOT silently invent bank/exam rows when the API fails.

#### Scenario: 401 on bank list
- **WHEN** the bank list request returns 401
- **THEN** the UI shows an authentication/permission error rather than an empty “暂无题库” success state
