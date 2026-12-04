---
title: "Capture and find study notes"
type: feature
ticket: 1
created: "2026-12-04"
status: built
baseline_revision: "25433dcf23b90bcd0258c60194bf9265d16d5f2b"
route: full
route_source: pinned
risk: low
review: quick
review_source: pinned
lenses_ran: [quick]
review_loop_iteration: 0
context:
  - AGENTS.md
  - _bmad-output/initiative-smart-student-planner/tickets/epic-notes-todos/epic-notes-todos.md
  - _bmad-output/initiative-smart-student-planner/ux-handoff-smart-student-planner/ux-handoff-smart-student-planner.md
  - _bmad-output/initiative-smart-student-planner/arch-spine-smart-student-planner/arch-spine-smart-student-planner.md
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Students need a simple local place to capture and retrieve plain-text study notes. The approved Story 1 also requires a dashboard greeting and theme that follow local time.

**Approach:** In the isolated `story/1-capture-study-notes` worktree, create the approved Django/SQLite foundation and one notes experience: validated note entry, course-label filtering, persistent list, and an accessible responsive dashboard with live local-time theming.

## Boundaries & Constraints

**Always:** Use Python 3.15.0, Django 6.1.4, and SQLite. Required note title/body reject blank and whitespace-only input; optional manually entered course name may be blank. Invalid forms do not save, preserve other values, show accessible inline errors, and focus the first invalid field. Use the browser's local time: 05:00–11:59 “Good morning!” with warm peach/gold/orange; 12:00–16:59 “Good afternoon!” with sky blue/turquoise; 17:00–04:59 “Good evening!” with deep purple/indigo. Update within 60 seconds without reload. Meet the complete UX contract: 4.5:1 normal-text and 3:1 large-text/meaningful-control contrast, including lowest-contrast gradient areas; system font; body/form text ≥16px and paragraph line-height ≥1.5; greeting/section/card titles 32/24/20px; one column below 768px and two at/above; no overflow at 320, 375, 767, 768, 1024, 1440px or 200% zoom; keyboard access, accessible names, 2px focus outline at ≥3:1, non-colour-only status cues, 44×44px touch targets; solid text cards, gradients only in background/header, 12px card and 8px control radii, shared `0 2px 8px rgba(0, 0, 0, 0.08)` shadow, 150–250ms transitions, and reduced-motion support.

**Never:** Implement todo management, priority, deadlines, separate Course records, accounts, external integrations, reminders, AI features, note editing, or deletion. Do not modify the original dirty worktree or expand approved requirements.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Valid note | Nonblank title/body; optional course name | Saves to SQLite and appears in the notes list | No error |
| Required values missing | Blank or whitespace-only title/body | No save; inline errors; other values retained; focus first invalid field | Correcting fields permits save |
| Filter notes | Manually entered course name | Matching saved notes are shown | Blank optional label remains valid |
| Restart | Previously saved notes | Notes are shown automatically on app start | Existing data is not reset |
| Theme boundary | Browser local time crosses 05:00, 12:00, or 17:00 | Greeting and palette update within 60 seconds without reload | No user action required |

</frozen-after-approval>

## Code Map

- `../smart-student-planner-story-1/README.md` -- tracked baseline describes AI task creation as a project goal and lacks setup/test instructions; align it to approved MVP and local run commands.
- `../smart-student-planner-story-1/.gitignore` -- already excludes `.venv/` and `db.sqlite3`; add the architecture's stable `data/db.sqlite3` path.
- `../smart-student-planner-story-1/` -- branch `story/1-capture-study-notes` is based on `25433dcf23b90bcd0258c60194bf9265d16d5f2b`; baseline contains only README and `.gitignore`, with no Django project, app, models, manifests, or tests. Scaffold one project and one `planner` app; create only the `Note` model and its initial migration.
- `../smart-student-planner/_bmad-output/initiative-smart-student-planner/` -- original workspace holds the approved story, architecture, and UX references; read them for exact contracts, but leave that worktree unchanged.

## Tasks & Acceptance

**Execution:**
- [x] `../smart-student-planner-story-1/requirements.txt`, `manage.py`, `smart_student_planner/`, `planner/`, `data/.gitkeep` -- scaffold the single Django app with SQLite at `data/db.sqlite3`; create the initial Note migration and omit todo/account features.
- [x] `../smart-student-planner-story-1/planner/models.py`, `forms.py`, `views.py`, `urls.py`, `templates/planner/dashboard.html` -- implement persistent notes, required-field validation, inline accessible errors, course filtering, startup listing, and first-error focus.
- [x] `../smart-student-planner-story-1/planner/static/planner/theme.mjs`, `site.css`, and `templates/planner/dashboard.html` -- implement the three local-time themes and responsive, keyboard-accessible visual system from the UX Handoff.
- [x] `../smart-student-planner-story-1/planner/tests.py`, `tests/theme.test.mjs`, `README.md`, `.gitignore` -- test note behavior and theme boundaries; document local setup and test commands; ignore the local database.

**Acceptance Criteria:**
- Given a valid note with an optional course label, when saved and filtered by that label, then it appears in the list and matching filter.
- Given a blank or whitespace-only title/body, when submitted, then no note is saved, inline accessible errors show beside invalid fields, other values remain, and focus moves to the first invalid field; correcting values saves successfully.
- Given saved notes, when the app starts again, then notes appear automatically.
- Given local time is at or crosses 04:59/05:00, 11:59/12:00, or 16:59/17:00, when the dashboard remains open, then the approved evening/morning/afternoon/evening greeting and palette display and update within 60 seconds without reloading.
- Given the dashboard and note UI are viewed in each theme, when checked at 320, 375, 767, 768, 1024, and 1440 CSS px and 200% zoom, then there is no clipping, overlap, or horizontal scroll; normal text contrast is ≥4.5:1, large text and meaningful controls/graphics are ≥3:1 including gradient lows; system type uses body/form text ≥16px, paragraph line-height ≥1.5, and 32/24/20px greeting/section/card titles; layout is one column below 768px and two at/above; Tab/Shift+Tab follows logical order, Enter/Space activates controls, and keyboard use has no traps; fields/buttons have accessible names and headings follow page structure; focus is a solid 2px outline with ≥3:1 contrast; touch targets are ≥44×44px; any status cue is not colour-only (no status feature is added); text cards are solid and gradients only in background/header; card/control radii are 12/8px; the shared shadow, 150–250ms transitions, and reduced-motion behavior match the UX Handoff.

## Design Notes

Use Django's standard model/form/view patterns and POST-redirect-GET after successful submissions. Keep notes on one dashboard page with a manually typed course filter. Use browser-side JavaScript for local-time changes so the page updates without reload. Keep the data model limited to notes; do not scaffold future todo or priority behavior. Keep the Node theme test outside the Django app package.

## Implementation Notes

- Implemented the Note-only Django application, initial migration, validation/filter flow, dashboard, live themes, focused tests, and setup documentation. No Todo or priority behavior was added.
- Review fixes use an environment-provided key with a random local fallback and allow the layout to reflow below 320 CSS px; final command and browser checks passed.

## Plan Change Log


## Review Triage Log

| Verdict | Route | Evidence |
|---|---|---|
| low | patch | `settings.py` initially committed a fixed Django `SECRET_KEY`, contrary to root `AGENTS.md`; replaced it with a `DJANGO_SECRET_KEY` override and random local fallback, then reran Django checks and tests. |
| medium | patch | At 160 CSS px, browser inspection initially measured page `scrollWidth` 320px and filter width 248px due to the body minimum width; removed the width floor and added reflow safeguards, then verified no horizontal overflow at 160–1440 CSS px. |


## Verification

**Commands:**
- `python manage.py check` -- expected: no Django configuration errors.
- `python manage.py makemigrations --check --dry-run` -- expected: no uncommitted model migrations.
- `python manage.py test` -- expected: note create/filter/persistence/validation tests pass.
- `node --test tests/theme.test.mjs` -- expected: approved time-boundary theme tests pass.

**Manual checks:**
- Browser-verified note creation/filtering and persistence after stopping and restarting the server; validation preserved entered values and focused the first invalid field.
- Checked all three themes at 320, 375, 767, 768, 1024, and 1440 CSS px, plus 160/640px narrow viewports simulating 200% zoom on 320/1280px displays; no horizontal overflow. Keyboard order/activation and reduced-motion behavior passed.
- Measured minimum header text contrast of 8.66:1 morning, 6.69:1 afternoon, and 13.30:1 evening; note surfaces, inputs, controls, errors, and focus also exceed their applicable thresholds.
