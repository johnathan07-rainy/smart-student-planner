# Smart Student Planner

A simple local Django/SQLite application for capturing and finding plain-text study notes and managing todos.

AI-assisted task creation and note summarisation are optional and use Groq when configured. The existing note and todo features work without it.

## Requirements

- Python 3.15.0
- Django 6.1.4
- Groq Python SDK 1.7.0 (installed from `requirements.txt`)
- Node.js for the JavaScript test suite

The app uses `DJANGO_SECRET_KEY` when set; otherwise, Django generates a local development key at startup.

## AI features

On the Tasks page, describe a task to get an editable AI preview. A task is saved only after you confirm it. On the Notes page, choose **Summarise with AI** on a saved note to get a concise summary, key concepts and revision points. Summaries appear beside the note and never change its original title or content.

Both features share the official Groq Python SDK and use `GROQ_API_KEY` plus `GROQ_MODEL`. The model defaults to `openai/gpt-oss-120b`. For local development, copy `.env.example` to `.env` and set your key; Django loads those values without overriding variables already exported by the process. AI features show a friendly error when the key is missing or Groq cannot return valid JSON.

To configure Groq locally after installing dependencies:

```bash
cp .env.example .env
```

Set `GROQ_API_KEY` in `.env`. `GROQ_MODEL` is optional; the example records the current default. Do not commit `.env` or paste an API key into `.env.example`.

## Local setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 manage.py migrate
python3 manage.py runserver
```

Open `http://127.0.0.1:8000/`. Notes and todos are stored in `data/db.sqlite3`, which is local and not source-controlled.

## Tests

```bash
python3 manage.py check
python3 manage.py makemigrations --check --dry-run
python3 manage.py test
node --test
```
