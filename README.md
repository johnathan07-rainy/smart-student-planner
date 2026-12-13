# Smart Student Planner

A local, single-user study workspace built with **Django** and **SQLite**. Students can capture and search study notes, manage tasks with priorities and due dates, see deadlines on a monthly calendar, and optionally use **Groq-powered AI** to turn plain-English descriptions into tasks and to summarise notes for revision.

The core note and task features work fully offline. The AI features are optional: they only turn on once a Groq API key is configured.

---

## Table of contents

1. [Feature overview](#feature-overview)
2. [Technology stack](#technology-stack)
3. [Project structure](#project-structure)
4. [Getting started](#getting-started)
5. [Configuration](#configuration)
6. [Using the application](#using-the-application)
7. [AI features in depth](#ai-features-in-depth)
8. [Data model](#data-model)
9. [URL routes](#url-routes)
10. [Architecture and request flows](#architecture-and-request-flows)
11. [Front end: themes, JavaScript and accessibility](#front-end-themes-javascript-and-accessibility)
12. [Testing](#testing)
13. [Troubleshooting](#troubleshooting)
14. [Security and privacy notes](#security-and-privacy-notes)
15. [Known limitations](#known-limitations)
16. [Project documentation](#project-documentation)
17. [Development workflow](#development-workflow)

---

## Feature overview

| Area | What it does |
|---|---|
| **Dashboard** | Quick note capture, recent notes, a quick task form, open and recently completed tasks, today's tasks, upcoming deadlines, a mini month calendar showing task counts, and animated summary counters. |
| **Notes** | Create, edit, search and filter plain-text study notes. Notes can have an optional course label. |
| **Tasks** | Create, edit, complete and reopen tasks with an optional course, a due date and a priority (High, Medium or Low). Search, filter by priority and status, and see due-state labels (overdue, today, upcoming, undated, completed). |
| **Planner** | A Monday-first monthly calendar with month navigation, a selected-day detail panel, and grouped lists of overdue, today, upcoming and undated tasks. |
| **Settings** | Theme preference (Automatic or a fixed Morning, Afternoon or Evening palette) saved in the browser, plus details about the app and runtime. |
| **AI task creation** *(optional)* | Describe a task in natural language and get an editable preview. Nothing is saved until you confirm it. |
| **AI note summarisation** *(optional)* | Generate a summary, key concepts and revision points for a saved note. The original note is never changed. |
| **Time-based themes** | The interface greeting and colour palette follow the device's local time unless a fixed theme is chosen. |

---

## Technology stack

| Layer | Technology |
|---|---|
| Language / runtime | Python **3.15** (developed on 3.15.0, verified on 3.15.2) |
| Web framework | Django **6.1.4**: server-rendered views, templates, forms and ORM |
| Database | SQLite, stored at `data/db.sqlite3` |
| AI provider | Official Groq Python SDK **1.7.0**, using the default model `openai/gpt-oss-120b` |
| Front end | Django templates, one hand-written stylesheet, and native ES modules (`.mjs`) with no bundler, framework or `package.json` |
| Tests | Django's test runner (`unittest`) and Node's built-in `node:test` runner |

Python dependencies are pinned in [requirements.txt](requirements.txt):

```text
Django==6.1.4
groq==1.7.0
```

---

## Project structure

```text
smart-student-planner/
├── manage.py                     # Django management entry point
├── requirements.txt              # Pinned Python dependencies
├── .env.example                  # Template for local environment variables (safe to commit)
├── .gitignore                    # Ignores .env*, venvs, *.sqlite3, caches, build output
├── smart_student_planner/        # Django project package
│   ├── settings.py               # Settings, .env loader, SQLite path, Groq config
│   ├── urls.py                   # Root URLconf → includes planner.urls
│   ├── wsgi.py / asgi.py         # Server entry points
├── planner/                      # The single Django app
│   ├── models.py                 # Note and Todo models
│   ├── forms.py                  # NoteForm, TodoForm, AiTaskDescriptionForm
│   ├── views.py                  # All page and action views
│   ├── urls.py                   # App routes (namespace "planner")
│   ├── ai_tasks.py               # Groq integration, task extraction, note summarisation
│   ├── admin.py                  # Empty (Django admin is not enabled)
│   ├── migrations/               # 0001 Note, 0002 Todo, 0003 Todo.priority
│   ├── templates/planner/        # base, dashboard, notes, tasks, planner, settings, partials
│   ├── static/planner/
│   │   ├── site.css              # All styling, including the three theme palettes
│   │   ├── theme.mjs             # Time-based theme and greeting logic, theme preference storage
│   │   ├── dashboard.mjs         # Count-up animation for dashboard statistics
│   │   └── overview.mjs          # Renders the local date on the dashboard
│   ├── tests.py                  # Notes, todos, pages, planner and migration tests
│   └── test_ai_tasks.py          # Groq extraction, AI task workflow, AI summarisation tests
├── tests/
│   └── theme.test.mjs            # Node tests for theme.mjs
├── docs/                         # Architecture, decisions, stories, backlog, testing, retro, AI reflection
├── data/                         # SQLite database folder (only .gitkeep is committed)
├── AGENTS.md                     # Rules for AI coding agents working in this repo
├── _bmad/                        # BMAD configuration and scripts (installed by the BMAD installer)
├── .claude/skills/               # BMAD agents as skills: Core Tools, Method, Founder (v7.2.1)
├── company/                      # Founder Advisor business record (company.md)
└── _bmad-output/                 # BMAD outputs: epic, UX handoff, architecture spine, story plans, lean canvas
```

`data/` (the SQLite database) and `.env` are created locally. They are git-ignored and never committed.

---

## Getting started

### Prerequisites

- **Python 3.15** or later
- **Node.js 18+**, only needed to run the JavaScript tests (`node --test`)
- *(Optional)* a **Groq API key** for the AI features. You can create one in the Groq console.

### 1. Clone the repository

```bash
git clone https://github.com/johnathan07-rainy/smart-student-planner.git
cd smart-student-planner
```

### 2. Create and activate a virtual environment

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows (PowerShell)**

```powershell
py -3.15 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

> If PowerShell blocks the activation script, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or use `.venv\Scripts\activate.bat` from `cmd.exe`.

**Windows (Git Bash)**

```bash
py -3.15 -m venv .venv
source .venv/Scripts/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

> **Database folder:** the database lives at `data/db.sqlite3`. The `data/` folder is in the repository (kept with `data/.gitkeep`) because SQLite won't create missing folders. If you deleted it, run `mkdir data` before migrating.

### 4. (Optional) Configure AI

```bash
cp .env.example .env          # Windows PowerShell: Copy-Item .env.example .env
```

Then open `.env` and set `GROQ_API_KEY`. See [Configuration](#configuration).

### 5. Apply migrations and run the server

```bash
python manage.py migrate
python manage.py runserver
```

Open **http://127.0.0.1:8000/** in your browser.

Notes and tasks are kept in `data/db.sqlite3` and survive server restarts. To start over with an empty planner, stop the server, delete `data/db.sqlite3`, and run `python manage.py migrate` again.

---

## Configuration

Settings come from environment variables. For local development, [settings.py](smart_student_planner/settings.py) reads a `.env` file in the project root at startup.

| Variable | Required | Default | Purpose |
|---|---|---|---|
| `GROQ_API_KEY` | No | *(empty)* | Turns on AI task creation and note summarisation. If it is empty, the AI features show a friendly "not configured" message and everything else still works. |
| `GROQ_MODEL` | No | `openai/gpt-oss-120b` | The Groq chat model used for both AI features. A blank value falls back to the default. |
| `DJANGO_SECRET_KEY` | No | Random per start | Django's signing key. If it is unset, a new random key is generated on every start, which **ends all existing sessions** (including pending AI task previews) after a restart. Set it if you want sessions to survive restarts. |

### How `.env` is loaded

- Format: one `KEY=VALUE` per line. Blank lines and lines starting with `#` are ignored.
- Values in matching single or double quotes have the quotes removed.
- Values are applied with `os.environ.setdefault`, so **variables already set in your shell take precedence** over `.env`.
- There is no `export` keyword support and no variable interpolation. This is a deliberately simple loader, not `python-dotenv`.

Example `.env`:

```dotenv
GROQ_API_KEY=gsk_your_key_here
GROQ_MODEL=openai/gpt-oss-120b
# DJANGO_SECRET_KEY=some-long-random-string
```

> **Never commit `.env`** and never put a real key in `.env.example`. `.gitignore` excludes `.env*` but keeps `.env.example`.

### Fixed settings

These are set in code for local development:

| Setting | Value | Notes |
|---|---|---|
| `DEBUG` | `True` | Development only |
| `ALLOWED_HOSTS` | `[]` | Only localhost works while `DEBUG` is on |
| `TIME_ZONE` / `USE_TZ` | `UTC` / `True` | "Today", overdue checks and the calendar use the server's local date in UTC |
| `DATABASES` | SQLite at `data/db.sqlite3` | |
| Installed apps | `auth`, `contenttypes`, `sessions`, `messages`, `staticfiles`, `planner` | `django.contrib.admin` is **not** installed |

---

## Using the application

The sidebar links to five pages: **Dashboard**, **Notes**, **Tasks**, **Planner** and **Settings**.

### Dashboard (`/`)

- **Greeting and date:** "Good morning / afternoon / evening!" depends on your local time, with today's date shown in your browser's locale.
- **Statistics:** total notes, total tasks, pending, completed and upcoming deadlines. The counters animate on first view unless you have *reduced motion* turned on.
- **Quick note capture:** saves a note and returns to the dashboard. If you entered a course label, the recent-notes list is filtered to that course.
- **Recent notes:** the five most recent notes, optionally filtered with `?course=<name>` (case-insensitive exact match).
- **Quick task form:** creates a task with title, course, due date and priority.
- **Open tasks:** up to six open tasks sorted by due date, with inline edit and complete buttons. **Recently completed:** up to four completed tasks, which can be reopened.
- **Today and upcoming:** tasks due today, plus the next five upcoming deadlines.
- **Mini calendar:** the current month, showing a count of open tasks on each day.

### Notes (`/notes/`)

- **Create a note:** a title and body are required. The course label is optional. Values made only of spaces are rejected. If a submission is invalid, the form keeps what you typed and shows accessible error messages linked to the fields.
- **Search:** `?q=` searches title, body and course label (case-insensitive substring match).
- **Filter by course:** `?course=` is a case-insensitive exact match. Search and course filter can be combined.
- **Edit a note:** select *Edit* (`?edit=<id>`) to open an inline edit form. Saving keeps the same record and creation date.
- **Summarise with AI:** see [AI note summarisation](#ai-note-summarisation).
- Notes are listed newest first.

### Tasks (`/tasks/`)

- **Summary counts:** total, pending, completed and overdue. A task is overdue when it is still open and its due date is before today.
- **Create a task manually:** a title is required. Course, due date and priority are optional, and priority defaults to **Medium**. Setting a due date never changes the priority automatically.
- **Create a task with AI:** see [AI task creation](#ai-task-creation).
- **Search and filter:**
  - `?q=` matches title or course label.
  - `?priority=all|high|medium|low`
  - `?status=all|open|completed`
  - Filters can be combined. Unknown values fall back to `all`.
- **Due-state labels:** each task is labelled *Overdue*, *Due today*, *Upcoming*, *No due date* or *Completed*. The label is text, so its meaning does not depend on colour alone.
- **Edit:** changes title, course, due date and priority. Editing never changes whether a task is completed.
- **Complete / reopen:** a single toggle button switches a task between open and completed.

### Planner (`/planner/`)

- **Monthly calendar:** weeks start on Monday. Days from the previous and next month fill out the grid, and today is highlighted.
- **Navigation:** use `?month=YYYY-MM` to pick a month and `?selected=YYYY-MM-DD` to pick a day. The *Previous* and *Next* links keep the same day of the month where possible. For example, the 31st becomes the 30th or 28th in shorter months.
- **Day cells:** list the tasks due on each day with their priority.
- **Selected day panel:** every task due on the selected date, open and completed.
- **Grouped lists:**
  - **Overdue:** open tasks with a due date before today
  - **Today:** open tasks due today
  - **Upcoming:** the next 8 open tasks due after today
  - **Undated:** up to 8 tasks without a due date
- Invalid `month` or `selected` values fall back to the current month and today.

### Settings (`/settings/`)

- **Theme preference:** choose *Automatic (follow local time)*, *Morning*, *Afternoon* or *Evening*. The choice is saved in your browser's `localStorage` under the key `smart-student-planner:theme-preference`. If storage is unavailable, the theme still applies for the current visit.
- **Profile, Preferences and About:** information only. They show the Django and Python versions in use and explain that there are no user accounts or saved server-side preferences.

---

## AI features in depth

Both features use one shared helper, `_request_groq_json` in [planner/ai_tasks.py](planner/ai_tasks.py). It:

1. Refuses to run, and makes no network call, if `GROQ_API_KEY` or `GROQ_MODEL` is missing.
2. Creates a `Groq` client with a **20-second timeout**.
3. Sends a system prompt and a user prompt using `response_format={"type": "json_object"}` and `temperature=0.1`.
4. Logs provider HTTP errors with the status code and response body, replacing the API key with `[redacted]`. Network errors are logged by exception type only.
5. Returns the raw message content, which each feature then validates strictly.

### AI task creation

**Where:** the *AI Create Task* panel on the Tasks page (also reachable from the **AI Create Task** button at the top).

**Flow:**

```text
Student description ──POST /tasks/ai/──► Groq extracts JSON ──► strict validation
        │                                                           │
        │                       ┌───────────────────────────────────┘
        ▼                       ▼
  (nothing saved)       Editable preview form + one-time draft id stored in session
                                │
                  Student reviews and edits, then confirms
                                │
                     POST /tasks/ai/confirm/
                                │
     draft id matches, preview ≤ 30 minutes old, form valid?
                 ├── yes ► save exactly one Todo, clear draft, redirect to /tasks/
                 └── no  ► show error, save nothing
```

1. **Describe:** for example, *"I have an Embedded Systems exam on December 10. I need to revise chapter 4. This is high priority."* The description must not be empty and has a 1,200-character limit.
2. **Extract:** the model receives today's date and is told to return **only** a JSON object with exactly these keys:
   - `title`: a short, action-oriented string
   - `course_name`: a string or `null`
   - `due_date`: `YYYY-MM-DD` or `null`. If a month and day have no year, the next upcoming occurrence is used.
   - `priority`: `high`, `medium` or `low`, with `medium` when no priority is stated.
   The prompt treats the student's text as **untrusted data** and tells the model to ignore any instructions inside it.
3. **Validate:** `validate_task_json` rejects the response if:
   - the JSON is invalid, or the keys are not exactly the four above
   - the title is empty or longer than 200 characters, or the course name is longer than 200 characters
   - the priority is not one of `high`, `medium` or `low` (case-insensitive)
   - the due date is not exactly `YYYY-MM-DD` or is not a real date (for example, `2026-02-30`)
4. **Preview:** the validated values fill a normal `TodoForm`, which you can edit freely. **No `Todo` row exists yet.**
5. **Confirm:** the confirmation request must include the draft id stored in your session. Ids are compared in constant time (`secrets.compare_digest`). The preview must be no more than **30 minutes** old. After a successful save the draft is deleted, so **resubmitting the same preview cannot create a duplicate**. An expired, tampered or replayed preview shows *"This task preview expired or is no longer available…"*.

Manual task creation is completely separate and keeps working without AI.

### AI note summarisation

**Where:** the *Summarise with AI* button on each saved note on the Notes page.

1. `POST /notes/<id>/summarise/` sends the note's **title and body** to Groq. The course label is not sent.
2. The model must return only a JSON object with exactly:
   - `summary`: a short paragraph
   - `key_concepts`: a non-empty list of strings
   - `revision_points`: a non-empty list of practical study or recall points
   It is told to treat the note as data and not to add information that is missing from the note.
3. The response is validated: exact keys, a non-empty summary, non-empty lists of non-empty strings, and whitespace trimmed.
4. The result is shown **next to that note only**. It is **not saved**, and the note's title, body and course label are never changed. Reloading the page removes the summary.

### AI error messages

| Situation | What the student sees | Network call made? |
|---|---|---|
| `GROQ_API_KEY` not set | "AI … is not configured. Set GROQ_API_KEY in the environment." | No |
| Empty note (summarisation) | "This note is empty. Add content before summarising it." | No |
| Groq HTTP error or network failure | "Groq could not create a task preview…" / "Groq could not summarise this note…" | Yes |
| Response that is not JSON, is missing fields, or has invalid values | A specific "invalid / incomplete" message | Yes |

In every error case, **nothing is written to the database**.

---

## Data model

Defined in [planner/models.py](planner/models.py).

### `Note`

| Field | Type | Constraints |
|---|---|---|
| `id` | AutoField | Primary key |
| `title` | `CharField(200)` | Required. Trimmed, and cannot be only spaces (enforced by the form) |
| `body` | `TextField` | Required. Trimmed, and cannot be only spaces (enforced by the form) |
| `course_name` | `CharField(200)` | Optional |
| `created_at` | `DateTimeField` | Set automatically when created |

### `Todo`

| Field | Type | Constraints |
|---|---|---|
| `id` | AutoField | Primary key |
| `title` | `CharField(200)` | Required. Trimmed, and cannot be only spaces |
| `course_name` | `CharField(200)` | Optional, trimmed |
| `due_date` | `DateField` | Optional (nullable) |
| `priority` | `CharField(6)` | `high` / `medium` / `low`, default `medium` |
| `completed` | `BooleanField` | Default `False`. Changed only by the toggle action |
| `created_at` | `DateTimeField` | Set automatically when created |

### Migrations

| Migration | Change |
|---|---|
| `0001_initial` | Creates `Note` |
| `0002_todo` | Creates `Todo` |
| `0003_todo_priority` | Adds `Todo.priority` with default `medium`. Existing rows get `medium` and their other fields stay the same (covered by `TodoPriorityMigrationTests`) |

There are no user or ownership fields. All data belongs to the single local user.

---

## URL routes

All routes are in the `planner` namespace ([planner/urls.py](planner/urls.py)). Every action that changes data accepts **POST only** and is CSRF-protected.

| Method | Path | Name | Purpose |
|---|---|---|---|
| GET, POST | `/` | `dashboard` | Dashboard. POST creates a note from the quick-capture form |
| GET, POST | `/notes/` | `notes` | Notes list, search and filter. POST creates a note |
| POST | `/notes/<id>/edit/` | `note-edit` | Update a note |
| POST | `/notes/<id>/summarise/` | `note-summarise` | AI summary of a note (not saved) |
| GET | `/tasks/` | `tasks` | Tasks page with search and filters |
| POST | `/tasks/ai/` | `ai-task-preview` | Generate an AI task preview (saves nothing) |
| POST | `/tasks/ai/confirm/` | `ai-task-confirm` | Confirm and save an AI preview |
| GET | `/planner/` | `planner` | Monthly calendar planner |
| GET | `/settings/` | `settings` | Appearance and app information |
| POST | `/todos/create/` | `todo-create` | Create a task |
| POST | `/todos/<id>/edit/` | `todo-edit` | Update a task's details (not its completion) |
| POST | `/todos/<id>/toggle/` | `todo-toggle` | Mark a task complete or reopen it |

**Query parameters:**

| Page | Parameter | Meaning |
|---|---|---|
| `/`, `/notes/` | `course` | Course filter (case-insensitive exact match) |
| `/notes/` | `q` | Search title, body and course |
| `/notes/` | `edit` | Note id to open in the inline editor |
| `/tasks/` | `q`, `priority`, `status` | Search and filters |
| `/planner/` | `month` (`YYYY-MM`), `selected` (`YYYY-MM-DD`) | Calendar position |

Task forms also send a hidden `return_to=tasks` field so that, after a create, edit or toggle, you return to the Tasks page instead of the Dashboard.

> **Implementation note:** `/tasks/`, `/planner/` and `/settings/` are routed through `views.placeholder_page`, which sends each one to `tasks_page`, `planner_page` or `settings_page`. This is left over from early scaffolding. All three pages are fully implemented.

---

## Architecture and request flows

```mermaid
flowchart TD
    U[Student / Browser]
    R[Django URL router]
    V[planner.views]
    F[Forms and validation]
    M[Note and Todo models]
    DB[(SQLite: data/db.sqlite3)]
    S[Session store]
    AI[planner.ai_tasks]
    G[Groq API]
    T[Templates + CSS + ES modules]

    U --> R --> V
    V --> F --> M --> DB
    V --> S
    V --> AI --> G
    V --> T --> U
```

- **Forms first:** every create and edit goes through a Django `ModelForm`. A valid submission is followed by a **redirect** (Post/Redirect/Get). An invalid submission re-renders the same page with errors and the values you entered.
- **AI previews use the session:** only a random draft id and a timestamp are stored in the session, not the task data. The task values travel in the preview form, and the student can edit them before confirming.
- **Summaries are never saved:** the summary goes straight from the AI response into the page.
- **No client-side state for data:** all notes and tasks live on the server. JavaScript only handles presentation (theme, greeting, date, counter animation).

For a fuller write-up, see [docs/architecture.md](docs/architecture.md).

---

## Front end: themes, JavaScript and accessibility

### Themes ([theme.mjs](planner/static/planner/theme.mjs))

| Theme | Local time (Automatic mode) | Greeting | Palette |
|---|---|---|---|
| Morning | 05:00–11:59 | Good morning! | Peach, gold, orange |
| Afternoon | 12:00–16:59 | Good afternoon! | Sky blue, turquoise |
| Evening | 17:00–04:59 | Good evening! | Deep purple, indigo |

- The active theme is set on `<body data-theme="…">`. The styles for each palette are in [site.css](planner/static/planner/site.css).
- The theme is re-checked every 15 seconds and whenever the tab becomes visible again, so it changes on its own when the time period changes.
- A fixed theme changes only the **colours**. The **greeting always follows local time**.
- Saved preference values are checked, and anything unknown falls back to `auto`.

### Other modules

- [dashboard.mjs](planner/static/planner/dashboard.mjs) animates the `[data-count]` statistics when they scroll into view (`IntersectionObserver`). It does nothing if the user prefers reduced motion.
- [overview.mjs](planner/static/planner/overview.mjs) fills the `#local-date` `<time>` element with the browser's local date.

### Accessibility

- A *Skip to content* link, landmark regions (`aside`, `nav`, `main`), and `aria-current="page"` on the active link.
- Form errors are linked to their fields with `aria-describedby`, and invalid fields get `aria-invalid="true"`.
- Status updates (such as theme saved) use `role="status"` with `aria-live="polite"`.
- Task status and due state are shown as text labels, not colour alone.
- Animations respect `prefers-reduced-motion`.
- The layout adapts to different screen sizes.

---

## Testing

Run these from the project root with the virtual environment active:

```bash
python manage.py check                          # Django system checks
python manage.py makemigrations --check --dry-run   # Models and migrations are in sync
python manage.py test                           # Django test suite
node --test                                     # JavaScript theme tests
```

### Latest verified results (2026-12-13, Python 3.15.2, Windows 11)

| Check | Result |
|---|---|
| `manage.py check` | ✅ No issues (0 silenced) |
| `makemigrations --check --dry-run` | ✅ No changes detected |
| `manage.py test` | ✅ **53 tests passed** |
| `node --test` | ✅ **4 tests passed** |

### What the tests cover

**[planner/tests.py](planner/tests.py)**

| Test class | Covers |
|---|---|
| `NoteTests` | Saving a valid note, rejecting blank or space-only values while keeping input, fixing and resubmitting, notes still listed after a restart |
| `PageTests` | Every page loads with the correct active link, notes are newest first, case-insensitive course filter, search, inline edit keeps the same record, edit errors, redirects, settings content |
| `TodoTests` | Creating tasks with optional fields, persistence, title validation, editing without changing completion, completing and reopening |
| `TaskPageTests` | Priority, status and search filters combined, due-state labels, overdue count, default Medium priority, editing priority |
| `TodoPriorityMigrationTests` | Migration `0003` gives existing rows the default priority without changing other fields |
| `PlannerPageTests` | Month navigation, weekday alignment and number of days, today highlight, several tasks on one day, grouped lists, selected-day details |

**[planner/test_ai_tasks.py](planner/test_ai_tasks.py)**: Groq is replaced with a mock, so these tests make **no network calls** and need **no API key**.

| Test class | Covers |
|---|---|
| `GroqTaskExtractionTests` | Valid extraction, invalid JSON, invalid priority, impossible dates, API failures not exposing provider details, the API key never appearing in logs, network errors, missing key (no request made) |
| `AiTaskWorkflowTests` | A preview saves nothing, confirming saves exactly one task, the same preview cannot be submitted twice, friendly messages for a missing key or provider failure, manual creation unaffected |
| `AiNoteSummarizationTests` | A summary is shown and the note is unchanged, invalid response, API failure, empty note and missing key (no request made) |

**[tests/theme.test.mjs](tests/theme.test.mjs)**: theme time boundaries (for example, 04:59 is Evening and 05:00 is Morning), greetings and palettes, preference checking and resolution, and the Settings selector's save behaviour.

The Django tests use a temporary test database that is deleted afterwards. Your `data/db.sqlite3` is never touched.

See [docs/testing.md](docs/testing.md) for the acceptance checklist.

---

## Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| `OperationalError: unable to open database file` on `migrate` or `runserver` | The `data/` folder is missing (it is in the repo, but may have been deleted) | `mkdir data`, then `python manage.py migrate` |
| `no such table: planner_note` (or `planner_todo`) | Migrations have not been applied | `python manage.py migrate` |
| `ImportError: Couldn't import Django` | The virtual environment is not active, or dependencies are not installed | Activate `.venv` and run `pip install -r requirements.txt` |
| `Python was not found` on Windows | The Microsoft Store `python` alias is getting in the way | Use the `py` launcher (`py -3.15 …`) or turn off the alias in *Settings → Apps → Advanced app settings → App execution aliases* |
| "AI … is not configured" | `GROQ_API_KEY` is empty or missing | Set it in `.env` (or your shell) and **restart** `runserver`, because settings are read at startup |
| Key set in `.env` but not used | The same variable is already set in your shell, and the shell value wins | `unset GROQ_API_KEY` (bash) / `Remove-Item Env:GROQ_API_KEY` (PowerShell), or set the right value in the shell |
| "Groq could not create a task preview / summarise this note" | Network problem, invalid key, rate limit, or a wrong model name | Check the `runserver` console. The HTTP status and provider message are logged there with the key hidden. Check `GROQ_MODEL` |
| "This task preview expired or is no longer available" | Preview older than 30 minutes, already confirmed, or the session was reset (for example, the server restarted without `DJANGO_SECRET_KEY`) | Generate a new preview. Set `DJANGO_SECRET_KEY` to keep sessions across restarts |
| Theme choice not remembered | Browser storage is turned off (for example, some private browsing modes) | The theme still applies for that visit. Allow site storage to keep it |

---

## Security and privacy notes

- **Secrets:** API keys live only in `.env` or environment variables. `.env*` is git-ignored except `.env.example`, which has an empty key.
- **Logging:** Groq errors are logged with the API key hidden. Connection errors log only the exception type.
- **Prompt injection:** both AI prompts tell the model to treat student content as untrusted data. Model output is always checked against a strict format, and an AI-created task is saved only after the student confirms it in a normal form.
- **CSRF and methods:** every action that changes data is POST-only (`@require_POST`) and protected by Django's CSRF middleware.
- **What is sent to Groq:** for task creation, the description you type and today's date. For summarisation, the note's title and body. Nothing is sent unless you trigger an AI action.
- **Not production-ready as-is:** `DEBUG=True`, empty `ALLOWED_HOSTS`, no authentication, and no HTTPS settings. Deploying it would need Django's [deployment checklist](https://docs.djangoproject.com/en/6.1/howto/deployment/checklist/), a fixed `DJANGO_SECRET_KEY`, user accounts and a production database.

---

## Known limitations

- **Single user and local only:** there are no accounts, logins or data separation between users.
- **No Django admin:** `django.contrib.admin` is not installed and `admin.py` registers nothing.
- **Summaries are not saved:** reloading the page removes them. This is intentional.
- **The AI features need internet access** and a valid Groq key. Results depend on the model.
- **Dates use UTC on the server:** "today" and "overdue" are calculated in UTC (`TIME_ZONE = 'UTC'`), which can differ from the student's local date near midnight. The greeting and theme use the browser's local time.
- **Priority sort order:** some lists order by `-priority`, which sorts the stored strings alphabetically (`medium`, `low`, `high`) rather than by importance.
- **Sidebar badges:** the Tasks, Planner and Settings links still show a "Soon" badge from early scaffolding, even though those pages are finished.
- **Browser coverage:** tested in a local desktop browser. Other browsers and devices have not been fully tested, and there are no automated browser tests.

Possible future improvements are listed in [docs/backlog.md](docs/backlog.md): user accounts, deadline reminders, export and backup, and browser-level tests.

---

## Project documentation

| Document | Contents |
|---|---|
| [docs/architecture.md](docs/architecture.md) | Runtime, app structure, request flows, deployment limits, component diagram |
| [docs/decisions.md](docs/decisions.md) | Technical decisions and the reasons for them |
| [docs/stories.md](docs/stories.md) | User stories with acceptance criteria |
| [docs/backlog.md](docs/backlog.md) | Product backlog with value ratings, story points and status |
| [docs/testing.md](docs/testing.md) | Test commands, recorded results, MVP acceptance checklist |
| [docs/retro.md](docs/retro.md) | Retrospective |
| [docs/ai-reflection.md](docs/ai-reflection.md) | Reflection on using AI tools during development |
| [`_bmad-output/initiative-smart-student-planner/`](_bmad-output/initiative-smart-student-planner/README.md) | BMAD planning records: epic, UX handoff and architecture spine (reconstructed afterwards, as marked), plus the original story plans |
| [Lean canvas](_bmad-output/lean-canvas-smart-student-planner/lean-canvas-smart-student-planner.md) ([HTML view](_bmad-output/lean-canvas-smart-student-planner/lean-canvas-smart-student-planner.html)) | BMAD Founder Advisor (Nadia): the business model on one page and its riskiest assumption |
| [company/company.md](company/company.md) | Founder business record: venture, stage, metrics, documents |
| [AGENTS.md](AGENTS.md) | Rules for AI coding agents working in this repository |

### BMAD agents

BMAD v7.2.1 is installed for Claude Code with three modules:

- **Core Tools:** the `bmad` setup and help agent.
- **Method:** the Analyst, PM, Product Owner, UX Designer, Architect and Developer agents.
- **Founder:** Nadia, the Founder Advisor.

To reinstall or update them, run `npx bmad-method install -m method,founder -t claude-code -y`. This needs Node 22+ and [uv](https://docs.astral.sh/uv/).

---

## Development workflow

- `main` holds the finished version. Work is done on feature or docs branches (for example, `feature/complete-smart-student-planner` and `docs/complete-assignment-evidence`) and merged through pull requests.
- Before committing, run the four checks in [Testing](#testing) and `git diff --check` to catch whitespace errors.
- After any change to `models.py`, run `python manage.py makemigrations` and commit the new migration.
- Keep `.env`, `data/` and virtual environments out of commits. `.gitignore` already handles this.
- `.vscode/settings.json` turns on `python.terminal.useEnvFile`, so VS Code terminals pick up `.env` automatically.
