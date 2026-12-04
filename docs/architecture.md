# Architecture

## Runtime and dependencies

- Python 3.15.0 and Django 6.1.4.
- One Django application: `planner`.
- SQLite database at `data/db.sqlite3`.
- Official Groq Python SDK 1.7.0 for optional AI features.
- Browser code is native JavaScript modules; there is no JavaScript package manifest or build step.

## Application structure

- `smart_student_planner/settings.py` configures Django and SQLite. It loads simple `.env` entries with `setdefault`, so already-exported process variables take precedence. `GROQ_API_KEY` is optional; `GROQ_MODEL` defaults to `openai/gpt-oss-120b`.
- `planner/models.py` defines `Note` and `Todo`; schema changes are represented by Django migrations.
- `planner/forms.py` holds validated note and todo forms.
- `planner/views.py` handles page rendering, note/task mutations, AI task preview and confirmation, and note summarisation.
- `planner/ai_tasks.py` shares one Groq SDK request helper for JSON chat completions. Task and note outputs have separate domain validation. Note summaries are response-only and do not persist.
- `planner/templates/planner/` contains the server-rendered pages. `planner/static/planner/` contains shared CSS and native JavaScript modules for page interactions and themes.

## Request and persistence flows

- Note and todo create/edit requests use Django forms and the ORM. Successful normal form submissions redirect; invalid submissions render validation errors.
- AI task creation returns a validated editable preview without writing a Todo. A session-bound confirmation POST saves the student's confirmed form values. The preview expires after 30 minutes and is single-use.
- AI note summarisation sends the selected note's title and body to Groq and renders the validated result beside that note. It does not update the Note row.
- Groq calls use the configured key and model. The API key and secret headers are not logged.

## Deployment and account boundaries

This repository is configured as a local development application (`DEBUG = True`, `ALLOWED_HOSTS = []`) and uses a local SQLite database. It does not implement user accounts or multi-user data isolation. Production deployment requires environment-specific Django hardening and a production database decision.

## Component diagram

```mermaid
flowchart TD
    U[Student / Browser]
    T[Django URL Router]
    V[Planner Views]
    F[Forms and Validation]
    M[Note and Todo Models]
    DB[(SQLite Database)]
    AI[AI Integration Helper]
    G[Groq API]
    S[Templates and JavaScript]

    U --> T
    T --> V
    V --> F
    F --> M
    M --> DB
    V --> S
    V --> AI
    AI --> G
