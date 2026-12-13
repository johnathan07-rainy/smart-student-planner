---
type: epic
title: "Students capture notes and manage todos in one local planner"
parent: "initiative-smart-student-planner"
covers: [S1, S2, S5, S6]
okrs: []
invariants: [INV-1, INV-2, INV-3, INV-4, INV-5]
sources:
  - _bmad-output/initiative-smart-student-planner/tickets/epic-notes-todos/tickets/story-capture-and-find-study-notes-plan.md
  - _bmad-output/initiative-smart-student-planner/tickets/epic-notes-todos/tickets/story-manage-todos-and-completion-plan.md
  - _bmad-output/initiative-smart-student-planner/tickets/epic-notes-todos/tickets/story-ai-task-creation-plan.md
  - _bmad-output/initiative-smart-student-planner/tickets/epic-notes-todos/tickets/story-ai-note-summarisation-plan.md
  - docs/stories.md
  - docs/backlog.md
companions:
  - _bmad-output/initiative-smart-student-planner/ux-handoff-smart-student-planner/ux-handoff-smart-student-planner.md
  - _bmad-output/initiative-smart-student-planner/arch-spine-smart-student-planner/arch-spine-smart-student-planner.md
status: done
refined: true
risk: high
provenance: reconstructed
reconstructed_on: "2026-12-13"
---

> **Provenance: reconstructed record.** The original `epic-notes-todos.md`, written by the BMAD Product Owner agent during planning, was not kept in this repository. This file was **rebuilt on 2026-12-13** from the four story plans in `tickets/`, `docs/stories.md`, `docs/backlog.md` and the code as built. Every requirement below can be traced to one of those sources. Nothing was added that the sources do not support. It is a retrospective record, **not** the original planning document.

# Students capture notes and manage todos in one local planner

## Description

A student can capture plain-text study notes and find them again, keep a list of todos with optional course labels and due dates, and mark todos as done. Two optional AI features help with this: turning a sentence into a task, and summarising a note. All data stays in a local Django/SQLite app. The AI features never save anything without the student's say-so and never change their notes.

## Outcome

Students keep their notes and tasks in one local place that is still there after a restart, and AI help is available without being in control.

## OKRs

The original numeric OKR bands were not recorded in any surviving source, so none are restated here. Value and size estimates made afterwards are in [docs/backlog.md](../../../../docs/backlog.md).

## Invariants

- **INV-1 — Persistence:** The planner shall keep every saved note and todo in SQLite so it is still there after an application restart.
- **INV-2 — No blank required text:** IF a required title or body is blank or only whitespace, THEN the planner shall reject the submission and save nothing.
- **INV-3 — Completion is separate:** The planner shall change a todo's completion state only through the dedicated toggle action, never through editing.
- **INV-4 — Student confirms AI tasks:** The planner shall save an AI-suggested todo only after the student explicitly confirms an unexpired, unused preview.
- **INV-5 — Notes are never overwritten:** The planner shall never write an AI summary into, or change, the stored note.

## Requirements

### S1 — Capture and find study notes

- **E01-REQ-01 — Save note:** WHEN a student submits a non-whitespace title and body with an optional course label, the planner shall save the note.
- **E01-REQ-02 — Reject blank note:** IF the title or body is blank or whitespace, THEN the planner shall show inline accessible errors and keep the other entered values.
- **E01-REQ-03 — Filter by course:** WHEN a student enters a course label filter, the planner shall list only the matching saved notes.
- **E01-REQ-04 — List on startup:** WHEN the application starts, the planner shall list previously saved notes automatically.
- **E01-REQ-05 — Local-time theme:** WHEN browser local time crosses 05:00, 12:00 or 17:00, the dashboard shall update its greeting and palette within 60 seconds.

### S2 — Manage todos and completion

- **E01-REQ-06 — Save todo:** WHEN a student submits a non-whitespace todo title with an optional course and due date, the planner shall save the todo.
- **E01-REQ-07 — Reject blank todo:** IF a todo title is blank or whitespace on create or edit, THEN the planner shall save nothing and show an inline error.
- **E01-REQ-08 — Edit details:** WHEN a student edits a todo's title, course or due date, the planner shall save the changes without changing completion.
- **E01-REQ-09 — Toggle completion:** WHEN a student uses the completion action, the planner shall switch the todo between open and completed.
- **E01-REQ-10 — Status without colour:** The planner shall show completion status as visible text, not by colour alone.

### S5 — AI-powered task creation

- **E01-REQ-11 — Preview only:** WHEN a student describes a task, the planner shall show a validated, editable preview and save no todo.
- **E01-REQ-12 — Confirm once:** WHEN a student confirms a valid preview, the planner shall save exactly one todo with the confirmed values.
- **E01-REQ-13 — Reject stale preview:** IF a preview is expired, invalid or already used, THEN the planner shall save nothing and ask for a new preview.
- **E01-REQ-14 — Friendly AI errors:** IF credentials are missing or the provider fails, THEN the planner shall show a friendly error and save nothing.
- **E01-REQ-15 — No secrets in logs:** IF a provider error is logged, THEN the log shall not contain the API key or secret headers.
- **E01-REQ-16 — Manual path stays:** The planner shall keep manual todo creation working without any AI configuration.

### S6 — AI-powered note summarisation

- **E01-REQ-17 — Summarise note:** WHEN a student requests a summary of a saved note, the planner shall show a summary, key concepts and revision points.
- **E01-REQ-18 — Preserve note:** WHEN a summary is shown, the planner shall leave the note's title, body and course unchanged.
- **E01-REQ-19 — Empty note:** IF the note is empty, THEN the planner shall show an explanation and make no provider request.
- **E01-REQ-20 — Summary errors:** IF credentials are missing, the provider fails or the output is malformed, THEN the planner shall show a friendly error.

## Story Coverage Matrix

| Story | Chunky vertical slice | Requirements covered | Binding invariants | Plan |
| --- | --- | --- | --- | --- |
| **S1** | Django/SQLite foundation, note entry, course filter, persistent list, accessible responsive dashboard, local-time themes | E01-REQ-01 to 05 | INV-1, INV-2 | [plan](tickets/story-capture-and-find-study-notes-plan.md) |
| **S2** | Todo model, validated create and edit, separate completion toggle | E01-REQ-06 to 10 | INV-1, INV-2, INV-3 | [plan](tickets/story-manage-todos-and-completion-plan.md) |
| **S5** | AI description, Groq extraction, editable preview, session-bound single-use confirmation | E01-REQ-11 to 16 | INV-1, INV-4 | [plan](tickets/story-ai-task-creation-plan.md) |
| **S6** | AI summary panel, strict output validation, response only | E01-REQ-17 to 20 | INV-5 | [plan](tickets/story-ai-note-summarisation-plan.md) |

## Done when

- All four stories are implemented and their acceptance criteria pass. Evidence: the story plans' Verification sections and [docs/testing.md](../../../../docs/testing.md).
- `python manage.py test` passes, covering INV-1 to INV-5. It reported 53 passing tests on 2026-12-13.
- The theme boundary tests pass with `node --test`.
- The app runs locally with no Groq key, and the AI features fail gracefully.

## Boundaries

- Non-goal: user accounts, multi-user data separation, reminders, export, note deletion, and separate Course records.
- Non-goal: saving AI summaries.
- Touch point: theme and visual contract. Owner: [UX handoff](../../ux-handoff-smart-student-planner/ux-handoff-smart-student-planner.md).
- Touch point: stack, data and AI boundary decisions. Owner: [architecture spine](../../arch-spine-smart-student-planner/arch-spine-smart-student-planner.md).

## References

- story plan: `tickets/story-*-plan.md`, section Intent and Acceptance Criteria
- stories: `docs/stories.md`
- backlog: `docs/backlog.md`

## Notes

- Unknown: Stories 3 and 4 (course labels and filtering, and calendar and deadline planning, according to `docs/backlog.md`) have no surviving plans. They are implemented in the code but are not specified here.
- Unknown: The Story 2 plan mentions "E02's approved tie-break" for ordering todos. The E02 epic did not survive, so its contents are not reconstructed.
- Parked: Priority (backlog rank 5) was added in migration `0003_todo_priority` outside these four story plans.
