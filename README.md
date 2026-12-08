# mybrain

MyBrain: a second-brain command-line tool, built by the software factory.

## Set up

The easiest way to work on this repository is a GitHub Codespace: on the repository's page, choose **Code → Codespaces → Create codespace on main**. The recipe in `.devcontainer/` installs everything below and runs `scripts/setup` for you. Inside the Codespace, run `claude` once and sign in; nothing is stored in the repository.

To set up somewhere else, you need [uv](https://docs.astral.sh/uv/) and [Gitleaks](https://github.com/gitleaks/gitleaks). Then run:

```
scripts/setup
```

This turns on the repository's pre-commit hook (a secret scan and lint before every commit) and installs the Python packages.

## Run the tests

```
uv run pytest
```

## How this repository is built

The Input Documents in `input-docs/` say what to build. Each piece of work is a PR Order (a GitHub issue) that produces one pull request. Agents follow the rules in [CLAUDE.md](CLAUDE.md). To report a security problem, see [SECURITY.md](SECURITY.md).
