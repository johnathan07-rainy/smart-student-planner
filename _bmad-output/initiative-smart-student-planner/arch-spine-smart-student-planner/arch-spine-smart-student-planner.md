---
title: "Smart Student Planner — Architecture Spine"
template: arch-spine
agents: [bmad-agent-architect]
status: done
provenance: reconstructed
reconstructed_on: "2026-12-13"
sources:
  - _bmad-output/initiative-smart-student-planner/tickets/epic-notes-todos/tickets/
  - docs/architecture.md
  - docs/decisions.md
  - smart_student_planner/settings.py
  - planner/
---

> **Provenance: reconstructed record.** The original Architecture Spine, written by the BMAD Architect agent, was not kept in this repository. This file was **rebuilt on 2026-12-13** from the story plans (which quote its constraints), `docs/architecture.md`, `docs/decisions.md` and the code as built. Every decision is marked with where it comes from. It is a retrospective record, **not** the original planning document.

# Smart Student Planner — Architecture Spine

## Table of Contents

- [Context and inherited invariants](#context-and-inherited-invariants)
- [Design paradigm and boundaries](#design-paradigm-and-boundaries)
- [AI and probabilistic boundaries](#ai-and-probabilistic-boundaries)
- [Invariants and decisions](#invariants-and-decisions)
- [Consistency conventions](#consistency-conventions)
- [Stack](#stack)
- [Structural seed and operations](#structural-seed-and-operations)
- [Explicitly deferred decisions](#explicitly-deferred-decisions)

## Context and inherited invariants

- Epic: [epic-notes-todos](../tickets/epic-notes-todos/epic-notes-todos.md), invariants INV-1 to INV-5.
- There is no parent enterprise architecture. This is a standalone, single-user local application.

## Design paradigm and boundaries

A server-rendered **Django monolith** with one app, `planner`. The browser receives HTML. JavaScript handles presentation only (theme, greeting, local date, counter animation) and never holds data.

```mermaid
flowchart LR
    Browser --> URLs[planner.urls]
    URLs --> Views[planner.views]
    Views --> Forms[planner.forms]
    Forms --> Models[planner.models]
    Models --> SQLite[(data/db.sqlite3)]
    Views --> Session[(Django session)]
    Views --> AI[planner.ai_tasks]
    AI --> Groq[Groq API]
```

Dependencies point one way. Views use forms, models and `ai_tasks`. `ai_tasks` imports models only to read the allowed priority choices, and never writes to the database.

## AI and probabilistic boundaries

- **Deterministic code controls every save.** The model only *suggests* values. Django forms validate them, and only an explicit student confirmation saves a row (AD-5).
- **Strict output format.** Groq is called with `response_format=json_object` and `temperature=0.1`. The response must have exactly the expected keys, valid enum values and real calendar dates. Anything else is rejected, never repaired.
- **Prompt-injection stance.** Student text is labelled as untrusted data in both the system and user prompts. The model has no tools and no side effects.
- **Fallback.** Manual creation is always available. A missing key fails before any network call.
- **Model in config.** `GROQ_MODEL` comes from the environment, with `openai/gpt-oss-120b` as the default. It is never hardcoded at the call site.
- **Limits.** A 20-second client timeout and one request per student action. There are no retries or loops.

## Invariants and decisions

### AD-1 — Django and SQLite monolith with one app [ADOPTED]
- **Binds:** all
- **Prevents:** extra services, build steps and a database server for a single-user local tool
- **Rule:** one Django project, one `planner` app, and SQLite at `data/db.sqlite3`. Schema changes go through Django migrations only.
- **Source:** Story 1 plan, "Always" rules. `docs/decisions.md`.

### AD-2 — Secrets come from the environment [ADOPTED]
- **Binds:** all
- **Prevents:** committed credentials
- **Rule:** `DJANGO_SECRET_KEY` and `GROQ_API_KEY` are read from the environment or a git-ignored `.env`. Committed files hold no real secret values.
- **Why:** Story 1's review found a fixed `SECRET_KEY` that broke the root `AGENTS.md` rule, and fixed it.

### AD-3 — Forms validate and Post/Redirect/Get [ADOPTED]
- **Binds:** S1, S2, S5
- **Prevents:** duplicate submissions and invalid rows
- **Rule:** every create and edit goes through a `ModelForm` that trims text and rejects blank required values. A valid POST redirects. An invalid POST re-renders with errors and the values entered.
- **Source:** Story 1 Design Notes.

### AD-4 — Completion changes only through its own action [ADOPTED]
- **Binds:** S2
- **Prevents:** an edit accidentally reopening or completing a todo
- **Rule:** `TodoForm` leaves out `completed`. Only `POST /todos/<id>/toggle/` changes it.
- **Source:** Story 2 Design Notes.

### AD-5 — AI tasks save only on confirmation, with a single-use session draft [ADOPTED]
- **Binds:** S5
- **Prevents:** AI writing data without the student, and replayed or duplicate saves
- **Rule:** a preview stores only `{id, created_at}` in the session. Confirmation compares the id in constant time, checks the preview is no more than 30 minutes old, validates the form, saves once, and deletes the draft.
- **Source:** Story 5 plan. `planner/views.py`.

### AD-6 — AI summaries are response-only [ADOPTED]
- **Binds:** S6
- **Prevents:** changes to students' original notes
- **Rule:** a summary is rendered in the response and never saved. `Note` has no summary field.
- **Source:** Story 6 plan.

### AD-7 — One shared Groq helper [ADOPTED]
- **Binds:** S5, S6
- **Prevents:** different error handling and key leaks in different places
- **Rule:** all Groq calls go through `_request_groq_json`, which redacts the key in logs. Each feature validates its own output.
- **Source:** `docs/decisions.md`.

### AD-8 — Themes are client-side and use local time [ADOPTED]
- **Binds:** S1
- **Prevents:** wrong themes caused by the server's UTC clock
- **Rule:** theme and greeting are computed in the browser from the device's local time. A fixed theme preference is kept in `localStorage`.
- **Source:** Story 1 Design Notes.

## Consistency conventions

| Concern | Convention |
|---|---|
| URL names | `planner:<kebab-name>` (for example `todo-toggle`, `note-summarise`) |
| Methods that change data | POST only (`@require_POST`) and CSRF-protected |
| Text input | Trimmed, and a whitespace-only required value is rejected |
| Dates | ISO `YYYY-MM-DD`. "Today" on the server is `timezone.localdate()` (UTC). |
| Errors | Inline, linked with `aria-describedby`, and invalid fields marked `aria-invalid` |
| JavaScript | Native ES modules in `planner/static/planner/`, no bundler. Tests in `tests/*.test.mjs` |
| Tests | Django `TestCase` in `planner/`. Groq is always mocked. |

## Stack

| Name | Version |
|---|---|
| Python | 3.15.0 (verified on 3.15.2) |
| Django | 6.1.4 |
| groq (Python SDK) | 1.7.0 |
| SQLite | bundled with Python |
| Node.js | 18+ (tests only) |

## Structural seed and operations

- **Environment:** local development only (`DEBUG=True`, `ALLOWED_HOSTS=[]`). There is no deployment target.
- **Data:** `data/db.sqlite3`. The `data/` folder is kept in git with `.gitkeep`, and the database file is ignored.
- **Cost:** Groq is called only when a student triggers an AI action, one request at a time.

```mermaid
erDiagram
    NOTE {
        int id
        string title
        text body
        string course_name
        datetime created_at
    }
    TODO {
        int id
        string title
        string course_name
        date due_date
        string priority
        bool completed
        datetime created_at
    }
```

The two entities are separate. Course labels are free text, not a related table.

## Explicitly deferred decisions

- User accounts and data separation: deferred to a future version. Trigger: the app ever runs for more than one user.
- Production hardening (settings, HTTPS, database choice): deferred. Trigger: any deployment beyond localhost.
- Time zone: the server uses UTC for "today". Trigger: student feedback about overdue labels near midnight.
