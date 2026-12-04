# Testing and verification

## Commands

Run from the repository root with the project's virtual environment active:

```bash
python3 manage.py test
node --test
python3 manage.py check
python3 manage.py makemigrations --check --dry-run
git diff --check
git diff --cached --check
```

## Actual results — 2026-12-04

- Django test suite: **53 tests passed**.
- JavaScript test suite: **4 tests passed**.
- Django system check: **passed**, no issues identified.
- Migration consistency check: **passed**, no changes detected.
- Worktree `git diff --check`: **passed**, no whitespace errors.
- Staged `git diff --cached --check`: **passed**, no whitespace errors.

The Django test run used a temporary test database, which was destroyed after the run. The JavaScript suite ran with `node --test`.

## MVP acceptance checklist

| Acceptance criterion | Result | Evidence |
|---|---|---|
| Application starts locally in the browser | Passed | Django system check and local application testing |
| Student can create and save notes | Passed | Note creation tests |
| Saved notes can be listed and filtered | Passed | Note and filtering tests |
| Student can create and edit todos | Passed | Todo tests |
| Student can mark todos done and reopen them | Passed | Completion tests |
| Notes and todos use persistent database storage | Passed in implementation tests | Django persistence tests; Story 1 plan also records browser restart verification |
| AI task creation requires confirmation before saving | Passed | AI task tests |
| AI note summarisation preserves original notes | Passed | AI summarisation tests |

## Known bugs and limitations

- No known failing automated tests were reported in the recorded test run.
- AI features require a valid Groq API key and network access.
- The application is intended for local development and does not provide user accounts or multi-user data isolation.
- Browser compatibility beyond the tested local environment has not been fully established.
