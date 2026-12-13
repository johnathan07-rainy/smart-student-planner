---
title: "Smart Student Planner — UX Handoff"
template: ux-quick
agents: [bmad-agent-ux-designer]
status: done
provenance: reconstructed
reconstructed_on: "2026-12-13"
sources:
  - _bmad-output/initiative-smart-student-planner/tickets/epic-notes-todos/tickets/story-capture-and-find-study-notes-plan.md
  - _bmad-output/initiative-smart-student-planner/tickets/epic-notes-todos/tickets/story-manage-todos-and-completion-plan.md
  - planner/static/planner/theme.mjs
  - planner/static/planner/site.css
  - planner/templates/planner/
---

> **Provenance: reconstructed record.** The original UX Handoff, written by the BMAD UX Designer agent, was not kept in this repository. This file was **rebuilt on 2026-12-13**. The visual and accessibility contract below is quoted from the "Always" rules and acceptance criteria of the Story 1 and Story 2 plans, which restated the original handoff. Theme details were checked against `theme.mjs` and `site.css`. It is a retrospective record, **not** the original planning document.

# Smart Student Planner — UX Handoff

## Table of Contents

- [Goal and surfaces](#goal-and-surfaces)
- [Key flow](#key-flow)
- [States and microcopy](#states-and-microcopy)
- [Visual direction and mockups](#visual-direction-and-mockups)
- [Accessibility contract](#accessibility-contract)
- [Open questions](#open-questions)

## Goal and surfaces

**Goal:** a calm, friendly study space where a student can capture a note or a todo in seconds and find it again later.

**Target:** desktop and mobile browsers, responsive from 320 CSS px up to 1440 CSS px and at 200% zoom.

**Surfaces (as built):**

| Surface | Purpose |
|---|---|
| Dashboard `/` | Greeting, quick note and todo capture, recent items, deadlines, mini calendar |
| Notes `/notes/` | Create, search, filter, edit, summarise with AI |
| Tasks `/tasks/` | Create (manually or with AI), filter, edit, complete or reopen |
| Planner `/planner/` | Month calendar and grouped deadlines |
| Settings `/settings/` | Theme preference and app information |

## Key flow

1. The student opens the dashboard and sees a greeting that matches their local time.
2. They type a note (title, body, optional course) and save it. Their entries stay on screen, and the note appears in the list.
3. They filter by course label to find the note again.
4. They add a todo with an optional course and due date, edit it inline, and mark it complete with a separate control.
5. *(Optional AI)* They describe a task in a sentence, review the editable preview, and confirm. Or they ask for a summary of a note, which appears beside it.

## States and microcopy

| State | Behaviour |
|---|---|
| Invalid form | Nothing is saved. Inline errors appear beside each field ("Enter a note title.", "Enter the note body.", "Enter a todo title."). Other values stay filled in. Focus moves to the first invalid field. |
| Empty lists | Friendly empty-state text, for example "No completed tasks yet". |
| Todo status | Visible "Open" or "Completed" text and due-state labels ("Overdue", "Due today", "Upcoming", "No due date"). Never colour alone. |
| AI not configured | "AI … is not configured. Set GROQ_API_KEY in the environment." |
| AI preview expired | "This task preview expired or is no longer available. Generate a new preview to continue." |
| Theme saved | "Theme preference saved in this browser. Your greeting still follows local time." (announced politely) |

## Visual direction and mockups

**Local-time themes** (quoted from the Story 1 contract and confirmed in `theme.mjs`):

| Period | Greeting | Palette |
|---|---|---|
| 05:00–11:59 | "Good morning!" | Warm peach, gold, orange |
| 12:00–16:59 | "Good afternoon!" | Sky blue, turquoise |
| 17:00–04:59 | "Good evening!" | Deep purple, indigo |

The theme must update within 60 seconds without a reload. The app checks every 15 seconds and whenever the tab becomes visible.

**Visual system:**

- System font stack. Body and form text at least 16px, and paragraph line-height at least 1.5.
- Greeting, section and card titles at 32px, 24px and 20px.
- One column below 768px and two columns at 768px and above.
- Text cards are solid. Gradients appear only in the background or header.
- 12px card radius and 8px control radius.
- One shared shadow: `0 2px 8px rgba(0, 0, 0, 0.08)`.
- Transitions last 150–250ms, and non-essential motion is turned off under `prefers-reduced-motion`.

No standalone mockups survived. The built templates in `planner/templates/planner/` are the reference.

## Accessibility contract

Quoted from the Story 1 and Story 2 plans:

- Normal text contrast at least **4.5:1**. Large text and meaningful controls or graphics at least **3:1**, including the lowest-contrast part of each gradient.
- No clipping, overlap or horizontal scroll at 320, 375, 767, 768, 1024 and 1440 CSS px or at 200% zoom.
- Logical Tab and Shift+Tab order, Enter and Space activate controls, and no keyboard traps.
- Every field and button has an accessible name, and headings follow the page structure.
- Focus shown as a solid **2px outline** with at least 3:1 contrast.
- Touch targets at least **44×44px**.
- Status cues never rely on colour alone.

**Measured when built** (from the Story 1 and 2 Verification sections): lowest header contrast 8.66:1 (morning), 6.69:1 (afternoon) and 13.30:1 (evening). Todo card title 14.03:1, course label 7.24:1, status 9.74:1, completion button 9.43:1 and form input 17.74:1.

## Open questions

- Unknown: the original handoff may have included mockups or extra screens that are not recorded in the surviving story plans.
