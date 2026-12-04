---
title: "AI-powered task creation"
type: feature
ticket: 5
status: implemented
---

# Story 5: AI-Powered Task Creation

## User story

As a student, I want to describe a task in natural language and review an AI-generated draft, so I can create a task more quickly while keeping control of what is saved.

## Implemented behaviour

- The Tasks page provides an AI task-description form separate from manual task creation.
- A POST to `/tasks/ai/` sends the description to the shared Groq Python SDK integration. It uses `GROQ_API_KEY` and the configured `GROQ_MODEL` (`openai/gpt-oss-120b` by default).
- The request asks for JSON containing a title, course name, due date, and priority. The result is validated against the existing Todo fields and rendered in an editable preview.
- Generating a preview does not save a Todo. The student must explicitly confirm the edited preview to save it.
- The session-bound preview expires after 30 minutes and cannot be replayed after confirmation.
- Missing configuration, provider failures, and invalid responses produce user-facing errors. Server logs omit the API key and secret headers.
- The existing manual task create/edit flows remain available.

## Acceptance criteria

- Given a non-empty task description and working Groq configuration, when the student requests a preview, then a validated editable draft is shown and no Todo is saved yet.
- Given a generated preview, when the student edits its fields and explicitly confirms it, then exactly one Todo is saved with the confirmed values.
- Given an expired, unavailable, invalid, or replayed preview, when confirmation is submitted, then no additional Todo is saved and the student is asked to create a fresh preview.
- Given missing credentials, a provider/network error, or malformed/invalid JSON, when preview generation is requested, then a friendly error is shown and no Todo is saved.
- Given a user who prefers manual entry, when they use the existing manual form, then task creation continues to work independently of AI configuration.
- Given any provider error, when the server logs the failure, then neither the API key nor secret request headers appear in the log.

## Verification coverage

Automated coverage is in `planner/test_ai_tasks.py`: valid and invalid responses, missing configuration, HTTP/network failures, preview-without-save, explicit confirmation, replay protection, and manual task creation.
