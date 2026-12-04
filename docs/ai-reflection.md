# AI-use reflection

## Individual reflection

This project was developed independently. I used AI tools, including ChatGPT
and Codex, as development assistants. I remained responsible for reviewing
the suggestions, deciding what to implement, testing the application, and
making the final project decisions.

### 1. Which parts of the work did I ask AI tools to help with?

I used AI assistance during project planning, implementation, debugging,
code improvement, and documentation.

Examples include:
- Exploring the project structure and breaking requirements into development tasks.
- Getting help with Django views, templates, models, forms, and application logic.
- Developing and improving the AI task creation and AI note summarisation features.
- Reviewing errors and troubleshooting implementation problems.
- Improving the user interface, responsiveness, and accessibility.
- Preparing project documentation and test instructions.

### 2. What did I verify independently, and how?

I ran the application locally and checked the implemented functionality.
I also ran automated checks in the final integration project.

The recorded verification results were:
- Django system check: no issues identified.
- Django automated tests: 53 tests passed.
- JavaScript theme tests: 4 tests passed.
- Migration check: no model changes detected.
- Git whitespace checks: no issues reported.

I also tested the AI task creation and note summarisation features using
the configured Groq integration.

### 3. Where was AI assistance useful, inaccurate, or limited?

AI assistance was useful for speeding up development, explaining unfamiliar
code, suggesting implementation approaches, and helping prepare documentation.

However, AI-generated code and suggestions were not automatically accepted.
I reviewed changes, ran tests, and corrected issues when the implementation
did not match the project requirements.

AI tools could not replace testing the application or making the final
decisions about scope, functionality, and design.

### 4. What data or project context did I share, and what did I deliberately keep private?

I shared project requirements, code context, error messages, and development
questions to receive technical assistance.

I kept credentials and API keys out of source control. The Groq API key is
configured locally through the environment file and is not included in the
repository.

### 5. What would I do differently in a future project?

I would define and track the acceptance criteria for every story earlier,
keep implementation branches and commits more closely aligned with individual
stories, and maintain testing evidence as each feature is completed.

I would also review documentation continuously instead of leaving some
reflection and reporting work until the end.
