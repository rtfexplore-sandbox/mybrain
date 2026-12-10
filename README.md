# mybrain

MyBrain: a second-brain command-line tool, built by the software factory.

## Set up

The easiest way to work on this repository is a GitHub Codespace: on the repository's page, choose **Code → Codespaces → Create codespace on main**. The recipe in `.devcontainer/` installs everything below and runs `scripts/setup` for you. Inside the Codespace, run `claude` once and sign in; nothing is stored in the repository.

In a Codespace opened in the browser, signing in can end on a `localhost` "connection refused" page, because the browser can't reach the Codespace's sign-in listener. Instead, copy the login URL that `claude` prints above its "paste code" prompt, open it in your browser, sign in, and paste the code the browser shows into that prompt.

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

The Input Documents in `input-docs/` say what to build. Each piece of work is a PR Order (a GitHub issue) that produces one pull request. Agents follow the rules in [CLAUDE.md](CLAUDE.md). To build a PR Order with Claude Code, run `/sf:build-pr <issue number>` inside `claude`. The skill comes from the Software Factory's Claude Code plugin (`plugin/` in [software-factory](https://github.com/rtfexplore-sandbox/software-factory)), which a Codespace loads for you. To report a security problem, see [SECURITY.md](SECURITY.md).
