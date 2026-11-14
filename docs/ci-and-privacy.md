# CI and privacy checks

Local Git hooks plus a GitHub Actions workflow for pull requests and pushes.
Checks never call model APIs, so no API keys are needed in CI.

## Setup

```bash
uv sync --locked --group lint --directory langchain-tutorial
bash scripts/install-gitleaks.sh
bash scripts/setup-hooks.sh
bash runs/perform_ci.sh
```

The Gitleaks installer pins a release and checks its published checksum. CI pins
its GitHub actions to commit SHAs, has read-only repository permissions, and uses
the locked Python environment.

Hook setup saves the previous local Git identity and machine username in the
ignored `.privacy-identifiers.json` file with owner-only permissions. It then
sets the repository-local Git author and committer to the GitHub noreply
identity (`GIT_NAME` and `GIT_EMAIL` in `scripts/check_privacy.py`). Global Git
settings are unchanged. Environment variables that override this identity are
blocked by pre-commit.

## Gates

- Pre-commit checks author/committer identity, complete staged blobs for privacy
  and secrets, and a 20,000-byte limit on staged maintained files. Lockfiles and
  generated/vendor artifacts follow the reference project's documented exclusions.
- Commit-msg checks the commit message for personal information.
- Pre-push checks every outgoing ref's reachable history, then runs local CI.
  A later clean ref cannot hide an earlier failure; deletions skip the checks.
- CI checks working and staged files, history, hook regressions, Ruff lint and
  format, Pyright, offline unit tests, and shell syntax. All checks run even if
  an earlier check fails, and any failure makes the runner fail.

The privacy scanner rejects personal home-directory paths, non-example emails,
known local identity strings, and private file locations. Findings print rule
names, short commit IDs, and file-path hashes instead of matched personal data.
Gitleaks scans for credentials with redacted output. Force-staging ignored data,
audit logs, environment files, or private keys is rejected by the privacy hook.

The only email exceptions are the GitHub noreply address above and the
reserved example domains used for synthetic test fixtures. Names are matched
against locally known identifiers; this is not general person-name recognition.
CI cannot access the ignored local identifier file, so arbitrary names in prose
still need review. Generic path and email rules apply in both environments.

The Python project lives in `langchain-tutorial/`, so the runner uses
`langchain-tutorial/.venv` (override with `CI_ENV_DIR`). Ruff (`ruff.toml`) covers
`langchain-tutorial/src`, `scripts`, and `tests`; Pyright (`pyrightconfig.json`)
covers `langchain-tutorial/src` and the privacy scanner. Ruff checks only
tracked files, so uncommitted work does not block a push. Notebooks are outside
those gates but remain inside privacy and secret scans.

## Existing history

The initial commit (`9dae318`) has a personal author email and is already on
`origin/main`. Rather than force-pushing a rewrite, it is listed in
`.privacy-history-baseline`, which the history check skips along with its
ancestors. Only add commits that are already published; anything new must pass.
Files carried into later commits are still scanned in full. Hooks protect new work; they cannot erase data already in old
commits, clones, forks, caches, or hosting logs. Hooks can also be bypassed, so
make the CI check required in branch protection after the history is cleaned.
