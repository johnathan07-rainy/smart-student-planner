---
title: "AI-powered note summarisation"
type: feature
ticket: 6
status: implemented
---

# Story 6: AI-Powered Note Summarisation

## User story

As a student, I want a concise summary, key concepts, and revision points from a saved note, so I can review its main ideas efficiently.

## Implemented behaviour

- Each saved note on the Notes page has a **Summarise with AI** action.
- A POST to `/notes/<note-id>/summarise/` sends that note's title and body to the shared Groq Python SDK helper. It uses the existing `GROQ_API_KEY` and configured `GROQ_MODEL` (`openai/gpt-oss-120b` by default).
- The JSON response is validated for a non-empty summary and non-empty lists of key concepts and revision points. The result appears in a readable panel on the selected note.
- Summary output is rendered for the response only. It is not written to the Note model, and the original note is not overwritten or modified.
- Empty notes, missing configuration, provider errors, and invalid responses return a friendly message.

## Acceptance criteria

- Given a saved note with a title and non-whitespace body and working Groq configuration, when the student chooses **Summarise with AI**, then a panel shows the summary, key concepts, and revision points for that note.
- Given a note summarisation response, when the page is rendered, then the original title, body, course, and stored note count remain unchanged.
- Given an empty or whitespace-only note body, when summarisation is requested, then an explanatory error is shown and no Groq request is made.
- Given missing credentials, an API/network failure, or malformed/incomplete JSON, when summarisation is requested, then a friendly error is shown and the original note remains unchanged.
- Given notes are created, edited, searched, or filtered through existing flows, then those flows continue to work independently of summarisation.

## Verification coverage

Automated coverage is in `planner/test_ai_tasks.py`: successful rendering and preservation, invalid model output, provider HTTP failure, empty-note handling, and missing-key handling.
