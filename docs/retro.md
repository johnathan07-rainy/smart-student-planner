# Individual Retrospective

This project was completed independently. This retrospective records my
own experience of planning, implementing, testing, and documenting the
Smart Student Planner.

## What went well?

- I developed a working Django application with separate pages for Overview,
  Notes, Tasks, Planner, and Settings.
- I implemented persistent storage for notes and tasks.
- I added task priorities, due dates, completion controls, and calendar views.
- I implemented AI-assisted task creation and note summarisation using Groq.
- I kept AI-generated task details subject to user review and confirmation.
- I ran automated tests and checks during final integration.
- I used Git branches and a pull request to integrate the completed project
  into the main branch.

## What was difficult or took longer than expected?

- Integrating features developed in separate project copies required careful
  checking of files, dependencies, and migrations.
- Debugging Django functionality and keeping the user interface consistent
  across pages required repeated testing.
- Integrating an external AI API required configuration and error handling.
- Preparing the final documentation and checking the submission requirements
  took additional time.

## What would I improve next time?

- I would keep one main development workspace and use a clearer branch
  strategy from the beginning.
- I would create and review a pull request for each individual story where
  practical.
- I would document decisions and testing evidence as development progresses.
- I would test the application from a fresh environment earlier.
- I would plan time for documentation and final submission checks from the
  beginning.

## Follow-up actions

As the project was completed individually, these are my own improvement
actions rather than team-assigned tasks:

1. Complete a fresh-environment setup and persistence check.
2. Review all documentation against the assignment handout.
3. Keep API credentials and local database files out of version control.
4. Use smaller, clearly scoped branches and pull requests in future projects.
