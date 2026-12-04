# Stories

This project was planned and implemented independently by one student.
The individual developer was responsible for planning, implementation,
testing, documentation and integration.

## Story 1 — Capture and find study notes

**Status:** Implemented
**Owner:** Individual developer

**Acceptance criteria:**
- A student can create and save a note with a title and body.
- Blank or whitespace-only titles and bodies are rejected.
- Invalid submissions preserve entered values and show accessible errors.
- Saved notes can be found using the available course filter.
- Notes remain available after the application is restarted.
- The interface supports keyboard access and responsive layouts.

Plan: `_bmad-output/initiative-smart-student-planner/tickets/epic-notes-todos/tickets/story-capture-and-find-study-notes-plan.md`.

## Story 2 — Manage todos and completion

**Status:** Implemented
**Owner:** Individual developer

**Acceptance criteria:**
- A student can create a todo with a required title and optional course and due date.
- Blank or whitespace-only titles are rejected.
- A saved todo can be edited without unintentionally changing its completion state.
- A todo can be marked complete and reopened.
- Todos persist after application restart.
- Completion status is understandable without relying only on colour.

Plan: `_bmad-output/initiative-smart-student-planner/tickets/epic-notes-todos/tickets/story-manage-todos-and-completion-plan.md`.

## Story 5 — AI-powered task creation

**Status:** Implemented
**Owner:** Individual developer

**Acceptance criteria:**
- A student can describe a task in natural language.
- A validated, editable preview is displayed without saving a todo.
- The student must explicitly confirm before a todo is saved.
- Expired, invalid or replayed previews cannot create additional todos.
- Missing credentials and provider errors produce a friendly error.
- Manual task creation continues to work without AI configuration.

Plan: `_bmad-output/initiative-smart-student-planner/tickets/epic-notes-todos/tickets/story-ai-task-creation-plan.md`.

## Story 6 — AI-powered note summarisation

**Status:** Implemented
**Owner:** Individual developer

**Acceptance criteria:**
- A student can request a summary of a saved note.
- The result includes a summary, key concepts and revision points.
- The original note title, body and course remain unchanged.
- Empty notes and provider errors produce explanatory messages.
- Existing note creation, editing, searching and filtering continue to work.

Plan: `_bmad-output/initiative-smart-student-planner/tickets/epic-notes-todos/tickets/story-ai-note-summarisation-plan.md`.

## Stories 3 and 4

No corresponding story plans were found in the inspected repository.
Their requirements and implementation status are not inferred here.

## Ownership

All implementation, testing, documentation and integration work was
performed by the individual developer.
