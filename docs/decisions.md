# Decision record

This file records decisions visible in the current implementation. It does not claim that undocumented stakeholder discussions took place.

| Decision | Current implementation | Rationale/evidence |
|---|---|---|
| Use Django with one `planner` app | Server-rendered Django views, templates, forms, and ORM | Matches the current application structure and requirements. |
| Use SQLite for local persistence | Database at `data/db.sqlite3`, with migrations | Keeps local setup self-contained. |
| Keep AI features optional | Existing manual note and task flows remain usable without `GROQ_API_KEY` | Missing configuration is handled as a user-facing error in AI flows. |
| Share the official Groq SDK integration | One JSON request helper in `planner/ai_tasks.py` uses configured `GROQ_API_KEY` and `GROQ_MODEL` | Avoids a second client and keeps request/error handling shared. |
| Require confirmation before saving AI-created tasks | Preview is editable; a session-bound, expiring, single-use POST performs the save | The student reviews and confirms task details. |
| Do not persist AI note summaries | Summary is rendered in the response; Note model is left untouched | Preserves original note data. |
| Store configuration outside source | `.env` is ignored; `.env.example` has an empty key placeholder and documents the model setting | Prevents committing credentials while documenting setup. |

## Unrecorded decisions

No additional stakeholder decision log was present in the inspected files. Add future decisions with their date, owner, and rationale when agreed.
