---
title: "Manage todos and completion"
type: feature
ticket: 2
created: "2026-12-04"
status: built
baseline_revision: "06405f7b085953eba1da855e24506046f60cc094"
route: full
route_source: auto
risk: high
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - _bmad-output/initiative-smart-student-planner/tickets/epic-notes-todos/epic-notes-todos.md
  - _bmad-output/initiative-smart-student-planner/arch-spine-smart-student-planner/arch-spine-smart-student-planner.md
  - _bmad-output/initiative-smart-student-planner/ux-handoff-smart-student-planner/ux-handoff-smart-student-planner.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Students need to save and revisit todos, edit their details, and track completion independently of those details.

**Approach:** Extend the existing Story 1 dashboard and Django/SQLite application with persistent todos, required-title validation, editing, and a separate completion action.

## Boundaries & Constraints

**Always:** Preserve Story 1 notes and the approved local-time visual design. Use Django ORM and SQLite migrations. Todo titles reject blank and whitespace-only input; course name and due date are optional. Invalid submissions do not save, preserve other entered values, show accessible inline errors, and focus the first invalid field. Keep course names as manual labels, completion independent from editing, and status understandable without colour.

**Never:** Implement priority, an upcoming-deadlines view, separate Course records, accounts, external integrations, AI, or other stories/features. Do not modify the dirty main worktree, merge, or push.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Create todo | Non-whitespace title; optional course and due date | Saved todo appears with entered values and remains after restart | Blank optional fields are accepted |
| Invalid title | Blank or whitespace-only title on create/edit | No save; inline title error; other values retained; focus title | Corrected title can be saved |
| Edit details | Saved todo, including a completed todo | Title, course, and due date update and persist; completion is unchanged | Invalid edit preserves entered values |
| Toggle completion | Open or completed todo | Completion changes separately; details remain unchanged and state persists | No title/course/date mutation |

</frozen-after-approval>

## Code Map

- `planner/models.py` -- Existing `Note` is the persistence pattern; add a separate `Todo` without changing note fields. Keep `created_at` so E02 can later apply its approved same-date ordering.
- `planner/migrations/0001_initial.py` -- Existing Note migration; add a new migration for Todo rather than rewriting the applied initial migration.
- `planner/forms.py` -- `NoteForm` trims required text and marks invalid fields; add a Todo form with title/course/date and accessible errors.
- `planner/views.py`, `planner/urls.py`, `smart_student_planner/urls.py` -- Existing dashboard and root route; keep note behavior while adding POST create/edit/completion actions and dashboard listing.
- `planner/templates/planner/dashboard.html` -- Existing note dashboard, forms, and focus behavior; extend with todo capture/list and per-item edit/completion controls.
- `planner/static/planner/site.css` -- Existing shared surfaces, focus, touch sizing, and 768px grid; extend todo styles without changing theme palettes.
- `planner/tests.py` -- Four existing note tests protect Story 1; add focused Todo persistence, validation, edit, and completion tests here.
- `README.md` -- Setup and test commands are already documented; update the description from notes-only to notes and todos.
- Story 1 continuity: `story-capture-and-find-study-notes-plan.md` records the established UI, validation, and test conventions. Keep its note behavior intact.

## Tasks & Acceptance

**Execution:**
- [x] `planner/models.py`, `planner/migrations/0002_todo.py` -- Add Todo title, optional course label and due date, completion state, and creation timestamp; generate and apply a Django migration.
- [x] `planner/forms.py`, `planner/views.py`, `planner/urls.py` -- Add accessible validated create/edit forms and separate POST actions for create, edit, and completion toggling; retain the existing note flow.
- [x] `planner/templates/planner/dashboard.html`, `planner/static/planner/site.css` -- Add todo capture/list cards, inline detail editing, and a separate completion control that works by keyboard and does not rely on colour alone.
- [x] `planner/tests.py` -- Cover optional values, list/persistence, whitespace-title rejection and preservation, edit without status changes, both completion directions without detail changes, and existing note regressions.
- [x] `README.md` -- Describe the notes-and-todos MVP while preserving setup and test instructions.

**Acceptance Criteria:**
- Given a todo with a non-whitespace title and optional course/date, when saved, then it appears with its values and remains after application restart; blank optional fields are accepted.
- Given a blank or whitespace-only title on create or edit, when submitted, then nothing is saved, an accessible inline error appears beside the title, other values remain, and keyboard focus moves to the first invalid field; correcting it permits saving.
- Given a saved todo, when its title, course label, or due date is edited, then the changes are shown and persist after restart without changing completion state.
- Given an open or completed todo, when its separate completion action is used, then it toggles between open and done, persists after restart, and leaves title, course, and due date unchanged.
- Given the todo UI in all three themes, when checked at 320, 375, 767, 768, 1024, and 1440 CSS px and 200% zoom, then normal text contrast is at least 4.5:1 and large text/meaningful controls and graphics at least 3:1, including gradient lows; text is not clipped, overlapped, or horizontally scrolled. Use system fonts, body/form text at least 16px with paragraph line-height at least 1.5, and 32/24/20px greeting/section/card-title hierarchy. Layout is one column below 768px and two at or above. Keyboard order is logical, Enter/Space activate controls, no traps exist, fields/buttons have accessible names, focus is a solid 2px outline with 3:1 contrast, touch targets are at least 44x44px, and completion is not conveyed by colour alone. Text-bearing cards are solid; gradients remain in the page background/header; use 12px card and 8px control radii, the shared shadow, 150–250ms transitions, and disable nonessential motion when reduced motion is requested.

## Implementation Notes

Added a Todo model with optional course/date fields, a separate completion boolean, and creation time for E02's approved tie-break. Todo edits exclude completion. Create, edit, and toggle are POST-only actions; invalid create/edit forms re-render with entered values and accessible field errors. The dashboard retains the note flow and uses visible Open/Completed text with each completion control. No priority or deadline view was added.

## Plan Change Log

## Review Triage Log

Quick review returned no findings.

## Design Notes

Use the existing dashboard grid and form patterns. Keep note and todo creation/listing as separate panels, with todo edits inside each card and a separate completion form. Exclude completion from the edit form so editing cannot change state. Show visible “Open”/“Completed” text as well as a clearly named toggle button. Todo creation time is metadata for the already-approved E02 tie-break; do not add priority or deadline-list behavior.

## Verification

**Commands:**
- `python3 manage.py check` -- passed with no Django configuration errors.
- `python3 manage.py makemigrations --check --dry-run` -- passed with no model changes left without migrations.
- `python3 manage.py migrate --noinput` -- passed; the Todo migration had already been applied.
- `python3 manage.py test` -- passed: all 9 note and todo tests.
- `node --test tests/theme.test.mjs` -- passed: both local-time theme boundary tests.

**Manual checks:**
- Browser-tested todo creation, edit, completion and reopening, and whitespace-title rejection; invalid values were preserved and focus moved to the title. Automated tests cover blank optional values. Keyboard Space and Enter toggled status in both directions.
- In all three themes, checked 160, 320, 375, 640, 767, 768, 1024, and 1440 CSS px: no horizontal overflow; one column below 768px and two at/above. The 160/640px widths represented narrow effective viewports for 200% zoom; the browser zoom control itself was not toggled.
- Measured new todo text/control contrast above WCAG AA thresholds: card title 14.03:1, course label 7.24:1, status 9.74:1, completion button 9.43:1, and form input 17.74:1. Checked unique IDs, associated labels/descriptions, named buttons, 44px-minimum button heights, visible keyboard focus, and reduced-motion transition behavior.
- Stopped and restarted the local server; the test todo and its saved details reappeared. Removed only the browser-created QA todo afterward.
