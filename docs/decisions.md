# Individual Decision Record

This project was developed independently. The following table records
technical and implementation decisions reflected in the application.
The decisions were made by the individual developer.

| Decision | Implementation | Rationale |
|---|---|---|
| Use Django with one `planner` app | Server-rendered Django views, templates, forms, and ORM | Provides a structured Python web framework for the application. |
| Use SQLite for local persistence | SQLite database with Django migrations | Keeps local development and setup self-contained. |
| Keep AI features optional | Manual note and task workflows remain available without a configured Groq API key | Core application functionality should not depend on an external AI service. |
| Use the official Groq SDK integration | Shared request helper in `planner/ai_tasks.py` uses `GROQ_API_KEY` and `GROQ_MODEL` | Centralises AI request and error handling. |
| Require confirmation before saving AI-created tasks | AI-generated task details are previewed and editable before confirmation | Keeps the student in control of what is saved. |
| Do not persist AI note summaries | Summaries are displayed without modifying the original Note record | Preserves the student's original notes. |
| Keep configuration outside source control | `.env` is ignored; `.env.example` documents required settings with an empty API key | Avoids committing credentials and helps other developers configure the project. |
| Use automated tests for verification | Django tests and JavaScript theme tests | Helps check application behaviour and reduce regressions. |
| Integrate completed work through a feature branch and pull request | `feature/complete-smart-student-planner` was merged into `main` | Provides a traceable integration step and keeps the main branch as the completed version. |

## Ownership

All project decisions were made by the individual developer. AI tools were
used for assistance and suggestions, but final implementation choices and
verification remained the developer's responsibility.
