# mybrain

MyBrain: a second-brain command-line tool, built by the software factory.

## Set up

You need [uv](https://docs.astral.sh/uv/) and [Gitleaks](https://github.com/gitleaks/gitleaks). Then run:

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
