# AGENTS.md

Instructions for AI coding agents (BMAD agents, Claude Code, Codex, Cursor and others) working in this repository.

> The BMAD story plans list an earlier root `AGENTS.md` as context. That file was not kept. This version was written on 2026-12-13. Its rules come from the surviving plans, `docs/decisions.md` and the code.

## Project

Smart Student Planner is a local, single-user Django/SQLite app for study notes and todos, with optional Groq AI features. See [README.md](README.md) for setup and [docs/architecture.md](docs/architecture.md) for the design.

## Hard rules

1. **Never commit secrets.** `DJANGO_SECRET_KEY` and `GROQ_API_KEY` come from the environment or a git-ignored `.env`. Never put a real value in `settings.py`, `.env.example`, tests or docs.
2. **Never call the real Groq API in tests.** Mock it, as `planner/test_ai_tasks.py` does.
3. **AI never writes data on its own.** AI task output must go through an editable preview and an explicit student confirmation. AI summaries are never saved, and notes are never changed by AI.
4. **Schema changes go through migrations.** Add a new migration and never rewrite an applied one.
5. **Completion changes only through the toggle action.** `TodoForm` must not include `completed`.
6. **Keep accessibility.** Inline errors linked with `aria-describedby`, status never shown by colour alone, keyboard access, and support for reduced motion. See the [UX handoff](_bmad-output/initiative-smart-student-planner/ux-handoff-smart-student-planner/ux-handoff-smart-student-planner.md).
7. **Don't change frozen intent.** Sections of the story plans marked `<frozen-after-approval>` are human-owned.

## Before you finish a change

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
node --test
git diff --check
```

All of these must pass.

## Where things are

| Need | Location |
|---|---|
| Epic, UX handoff, architecture spine, story plans | `_bmad-output/initiative-smart-student-planner/` |
| Founder business record (BMAD Founder module) | `company/` |
| Stories, backlog, decisions, testing, retro | `docs/` |
| BMAD skills (Core Tools, Method, Founder) | `.claude/skills/`, configured in `_bmad/` |
