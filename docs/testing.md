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
