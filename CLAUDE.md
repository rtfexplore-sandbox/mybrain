# Rules for agents working in this repository

MyBrain is a command-line tool, `myb`, for capturing notes into a personal knowledge base. It is built by a software factory: a human writes the input documents and PR Orders, a coding agent builds, and a human reviews and merges.

## Before you start

- Read the input documents in `input-docs/` (the Requirements, Architecture and Testing Current State documents, and the glossary). They are the source of truth. If they don't answer a question you need answered, stop and ask; don't guess.
- Work from one PR Order: a GitHub issue labelled `sf:type:pr-order`. One PR Order produces exactly one pull request.

## How to work

- Test first: write a failing test for each piece of expected behaviour, then the code that makes it pass.
- Stay inside the PR Order. If you find a problem outside it, don't fix it: describe it under "Anything the reviewer should know" in the PR so it can become a Bug Report issue.
- Don't add a package unless the PR Order or the Architecture document names it.
- Use made-up test data only, never real personal notes.
- File and folder names are lowercase, except where convention calls for uppercase (README.md, CLAUDE.md).

## Commands

- Set up: `scripts/setup`
- Tests: `uv run pytest`
- Lint: `uv run ruff check`
- Format: `uv run ruff format`
- Format check: `uv run ruff format --check`
- Approved packages: `uv run --no-project python scripts/check_packages.py`

The tests, lint, format check and approved packages check must all pass before you finish.

## Never

- Never merge a pull request, and never push to `main`. Work on a branch; a human reviews and merges.
- Never put a secret (key, token, password) in the repository, and never read `.env` files.
- Never change `.github/` or `.claude/` unless the PR Order asks for it.

## Finishing

Fill in the pull request template, including "How to try this" and "Closes #N" for the PR Order.
