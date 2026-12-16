# Shared GitHub configuration

Default community health files and reusable CI workflows for repositories owned by [@baranakgull](https://github.com/baranakgull).

- [`SECURITY.md`](SECURITY.md): the default security policy for every repository that has no policy of its own.
- [`CONTRIBUTING.md`](CONTRIBUTING.md), [issue templates](.github/ISSUE_TEMPLATE) and the [pull request template](.github/pull_request_template.md): used by every repository that has none of its own.
- [`.github/workflows/python-ci.yml`](.github/workflows/python-ci.yml): CI for Python projects managed with uv.
- [`.github/workflows/node-ci.yml`](.github/workflows/node-ci.yml): CI for Node.js projects managed with npm.
- [`.github/workflows/repo-koruma.yml`](.github/workflows/repo-koruma.yml): an hourly job that applies the standard settings and files to every repository, including new ones.

## Reusable CI workflows

Each workflow runs these jobs:

| Job | Python | Node.js |
| --- | --- | --- |
| **Tests** | `uv sync --locked`, then the test command | `npm ci --ignore-scripts`, optional lint and build, then the test command |
| **Lint** | Ruff, errors only by default (`E9,F63,F7,F82`) | Uses `lint-command` in the Tests job |
| **Security** | Gitleaks, pip-audit, Bandit, zizmor, Semgrep, Dependency Review | Gitleaks, `npm audit --omit=dev`, zizmor, Semgrep, Dependency Review |

What the Security job looks for:

| Tool | Finds | Fails the build on |
| --- | --- | --- |
| Gitleaks | API keys, tokens and passwords in the commits a push or PR adds | any finding |
| pip-audit / `npm audit` | Dependencies with known vulnerabilities | `high` and above (configurable) |
| Bandit (Python) | Risky Python calls such as `eval`, `pickle`, shell injection | `high` (configurable) |
| Semgrep (`p/default`) | SQL injection, command injection, XSS, path traversal, weak crypto, hard-coded secrets | rules marked `ERROR` |
| zizmor | Unsafe GitHub Actions workflows and Dependabot settings | `medium` and above |
| Dependency Review | Vulnerable packages a pull request adds (public repositories only) | `high` and above |

A checked false positive is silenced on its line with a `nosemgrep: <rule-id>` comment that says why.

The workflows are hardened in the same way:
- The token can only read.
- Every action is pinned to a commit SHA.
- Checkout does not keep credentials.
- Inputs reach shell commands only through environment variables, never through direct `${{ }}` interpolation.

### Use it in a Python repository

Create `.github/workflows/ci.yml`:

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:
  workflow_dispatch:

permissions:
  contents: read
  pull-requests: read

concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true

jobs:
  ci:
    uses: baranakgull/.github/.github/workflows/python-ci.yml@<commit-sha> # main
    with:
      python-version: "3.12"
      bandit-paths: src
```

### Use it in a Node.js repository

```yaml
jobs:
  ci:
    uses: baranakgull/.github/.github/workflows/node-ci.yml@<commit-sha> # main
    with:
      node-version: "22"
      lint-command: npm run lint
      build-command: npm run build
```

### Inputs

**python-ci.yml**

| Input | Default | Meaning |
| --- | --- | --- |
| `python-version` | `3.12` | Python version for the tests |
| `working-directory` | `.` | Folder with `pyproject.toml` and `uv.lock` |
| `test-command` | `uv run pytest` | Command that runs the tests |
| `lint-select` | `E9,F63,F7,F82` | Ruff rules that fail the build |
| `bandit-paths` | `.` | Paths Bandit scans; empty skips Bandit |
| `bandit-severity` | `high` | Lowest Bandit severity that fails the build |
| `apt-packages` | empty | Ubuntu packages the tests need, such as `ffmpeg`; installed before `uv sync` |

**node-ci.yml**

| Input | Default | Meaning |
| --- | --- | --- |
| `node-version` | `22` | Node.js version |
| `working-directory` | `.` | Folder with `package.json` and `package-lock.json` |
| `test-command` | `npm test` | Test command; empty skips it |
| `lint-command` | empty | Lint command; empty skips it |
| `build-command` | empty | Build command; empty skips it |
| `audit-level` | `high` | Lowest `npm audit` severity that fails the build |

### Branch rulesets

When a workflow is called from a job named `ci`, its checks are reported as `ci / Tests`, `ci / Lint` and `ci / Security`. Use these names as required status checks.

### Pinning

Callers pin the workflow to a commit SHA rather than `@main`, so a change in this repository reaches a project only when that project updates the SHA. The hourly `repo-koruma` job opens that update as a pull request.

## Automatic setup for every repository

[`scripts/koruma.py`](scripts/koruma.py) runs every hour from [`repo-koruma.yml`](.github/workflows/repo-koruma.yml) with the `KORUMA_TOKEN` secret. For each repository that is not a fork or archived it:

1. Turns on Dependabot alerts and security updates, and auto-deletes merged branches.
2. On public repositories, adds the `main-koruma` ruleset and turns on secret scanning, push protection, private vulnerability reporting and CodeQL.
3. Opens one pull request from the `otomatik/ci-standart` branch with whatever is missing:
   - `.github/workflows/ci.yml` calling the shared workflow, if the repository has no workflows yet;
   - `.github/dependabot.yml` with a 7-day cooldown;
   - `.github/workflows/scorecard.yml` (OpenSSF Scorecard), on public repositories;
   - shared workflow pins moved to the latest commit that changed `python-ci.yml` or `node-ci.yml`.

A repository gets these files only when it has `pyproject.toml` + `uv.lock` (Python) or `package.json` + `package-lock.json` (Node.js). While the branch exists, no new pull request is opened; delete the branch of a closed pull request to get a new one.

`KORUMA_TOKEN` is a fine-grained token for all repositories with these permissions: Administration, Contents, Pull requests and Workflows (read and write).
