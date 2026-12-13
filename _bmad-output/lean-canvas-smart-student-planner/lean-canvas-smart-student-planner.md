---
title: "Smart Student Planner — Lean Canvas"
template: lean-canvas
version: 1.2.0
status: final
created: "2026-12-13"
updated: "2026-12-13"
agent: bmad-founder-agent-advisor (Nadia)
sources:
  - README.md
  - docs/backlog.md
  - docs/stories.md
  - company/company.md
---
# Smart Student Planner — Lean Canvas

> **How this was made.** This canvas comes from a session with the BMAD Founder Advisor (Nadia) on 2026-12-13. Nadia proposed a short description of the product from the project documentation, and the founder accepted it as their answer without changes. Product facts (the Solution box) come from the built app. **No customer interviews, prices or cost figures exist yet.** Every gap is listed as an open question rather than estimated, and anything inferred is tagged `[ASSUMPTION]`.

## Customer segments

- **Segment:** university students taking several courses with many deadlines.
- **Early adopters:** students in that segment who already try to keep track with a diary, phone notes or Google Calendar and still miss assignments. `[ASSUMPTION: these are the people who feel the problem most]`

## Problem

1. They forget assignments and deadlines.
2. Their notes are scattered across different places.

*Evidence:* stated by the founder, **not yet heard from students**. The founder has not shown the app to anyone.

## Existing alternatives

- Paper diaries
- Phone notes apps
- Google Calendar
- *Cost to the student:* `[ASSUMPTION: no money, since these tools are free or cheap]`. The real cost is time and missed deadlines.

## Unique value

Your notes and your deadlines in one place, and AI that turns a sentence into a task and a note into revision points. `[ASSUMPTION: worded by Nadia from the product docs; not yet tested with students]`

## Solution

| Problem | Smallest thing that solves it (built) |
|---|---|
| Forgotten deadlines | Tasks with due dates and priorities, labels for overdue, due today and upcoming, a monthly planner, and AI task creation from one sentence |
| Scattered notes | One notes page with course labels and search, plus an AI summary with key concepts and revision points |

## Channels

**Unknown.** No first channel has been chosen. See the open questions.

## Revenue

- **Model:** core features free, with AI features possibly paid.
- **Price:** not set.
- **Revenue to date:** none (2026-12-13). The app runs locally and has not been launched.

## Costs

- **Running costs today:** none apart from Groq API usage for AI requests. The app runs on the founder's own machine.
- **Groq cost per AI request or per student:** unknown.
- **Cost to win a customer:** unknown.

## Key metric

**None yet:** there are no users (2026-12-13).
*Candidate once students use it:* students who complete at least one task each week. `[ASSUMPTION: proposed by Nadia; founder to confirm]`

## Unfair advantage

**None yet.**

## Riskiest assumption

**Students will move their deadlines and notes out of tools they already use for free into a separate planner.**

This rests on the Customer segments, Problem and Existing alternatives boxes. If it is false, nothing else on the canvas matters.

**Cheapest test:** give the app to 5 students from the segment for one week, without coaching them, and count how many are still adding tasks on day 7. Test by **2027-01-15**. `[ASSUMPTION: date, group size and pass mark proposed by Nadia; founder to confirm]` A formal pass mark belongs in a `validation-experiment` document.

## Open questions

- **First channel:** how will the first 5 students hear about it, for example a course group chat or a class you're in? Owner: founder. Revisit: before the test.
- **Price for AI features:** what price, if any? Owner: founder. Revisit: after the test shows students use the app.
- **Groq cost:** what does one AI request cost, so unit economics can be run with Nadia's NUMBERS tool? Owner: founder. Revisit: before setting a price.
- **Hosting:** charging students needs a hosted version with accounts, which is not built (see the README's Known limitations). Owner: founder. Revisit: if the test passes.
