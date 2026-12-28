🌐 [English](README.md) · [Deutsch](README.de.md)

# devsecops-showcase

[![DevSecOps Security Pipeline](https://github.com/scopesfrank/devsecops-showcase/actions/workflows/security-scan.yml/badge.svg)](https://github.com/scopesfrank/devsecops-showcase/actions/workflows/security-scan.yml)

Docs: [architecture](docs/ARCHITECTURE.md) · [threat model](docs/THREAT_MODEL.md) · [testing](docs/TESTING.md) · [SECURITY.md](SECURITY.md) · [CHANGELOG.md](CHANGELOG.md)

An intentionally **vulnerable** Flask demo app with a complete security pipeline.
The repo demonstrates the DevSecOps loop end-to-end: vulnerable application -> the pipeline
finds the gaps -> the gate blocks the merge. The three intentional vulnerabilities are
declared as documented suppressions (V2/V3 via `# nosemgrep` markers, V1 via the gitleaks
allowlist), so CI stays **green** while the pipeline still catches any *new* finding
(details under "Intentional findings - documented suppressions").

> **Status: demonstration repository.** **For learning and demonstration purposes only.** Contains intentional security
> vulnerabilities and a dummy secret. Run the application locally only - never use it in
> production or deploy it publicly reachable.

## What the repo demonstrates

- **SAST** with [Semgrep](https://semgrep.dev) (official `semgrep/semgrep` image)
- **Container CVE scan** with [Trivy](https://trivy.dev)
- **IaC/config scan** with [Checkov](https://www.checkov.io) (Dockerfile + workflows)
- **Secret scanning** with [gitleaks](https://gitleaks.io) as a `pre-commit` hook
- **CI gates**: SAST findings fail the build; the container CVE scan runs report-only (see below)
- **Supply-chain hardening**: all actions pinned to immutable commit SHAs,
  minimal token permissions (`contents: read`)

## Structure

```
app.py                                  # intentionally vulnerable Flask app
requirements.txt
Dockerfile                              # python:3.13-slim; CVE material from pinned old deps
.github/workflows/security-scan.yml     # Semgrep + Trivy + Checkov + pytest
tests/test_app.py                       # app tests (pytest)
.pre-commit-config.yaml                 # gitleaks
.gitleaks.toml                          # allowlist for the demo secret
```

## Intentional vulnerabilities (for teaching purposes)

| ID | Description | CWE |
|----|-------------|-----|
| V1 | Hardcoded admin secret in `app.py` | CWE-798 |
| V2 | SQL injection via string formatting in `/user` | CWE-89 |
| V3 | `debug=True` and binding to an external address in `app.run` | CWE-489 / CWE-668 |

Verified: `/user?name=' OR '1'='1` returns all rows (including `admin`).

## Run locally

```bash
python -m venv .venv
source .venv/Scripts/activate     # Windows (Git Bash); Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python app.py
# -> http://localhost:5000
```

Endpoints:

- `GET /` - health/info
- `GET /user?name=<username>` - user lookup (deliberately via string concatenation)

## Pipeline

`.github/workflows/security-scan.yml` runs on push to `main`/`feature/*` and on
pull requests against `main`. Three jobs:

1. **SAST (Semgrep)** - `semgrep scan --config auto --error`
2. **Container & IaC (Trivy, Checkov)** - Docker build, image CVE scan (report-only), IaC scan
3. **Tests (pytest)** - `python3 -m pytest tests/test_app.py -q`

All third-party actions are pinned to commit SHAs (no `@master`, no movable
tags) - this prevents tag-mutation attacks on the CI chain.

## Intentional findings - documented suppressions

The three intentional vulnerabilities (V1-V3) are the *subject* of the demo, not
accidents. So the SAST gate does not fail on them: the affected code lines in `app.py`
carry `# nosemgrep` markers with a justification (V2/V3), and the demo secret is excluded
from the secret scan via the gitleaks allowlist (V1). That keeps CI **green** while the
pipeline still runs on every push to main/feature branches and every PR to main, and would fail on any *new* finding.

Prove the gate still bites: remove a `# nosemgrep` marker and push - Semgrep fails the
build. To remove the vulnerabilities entirely, fix them in `app.py` (parameterized
queries, secret from the environment, `debug=False`, bind to `0.0.0.0`) and drop the
suppression markers.

### Container CVE scan is report-only

The pinned old dependencies (`Flask==2.3.3`, `Werkzeug==2.3.8`) are intentionally left
outdated to produce reproducible CVE findings - that is part of the demo; the base image
(`python:3.13-slim`) was bumped by Dependabot (commit `6b20221`). The Trivy gate is
therefore **report-only** (`exit-code: 0`): it prints the CVEs it reports (CRITICAL/HIGH,
only findings with an available fix) to the job log but does not fail the build. The hard
merge gates are the SAST job (Semgrep) and the IaC job (Checkov, `soft_fail: false`); both
fail on any finding that is not a documented suppression.

## pre-commit (local)

```bash
pip install pre-commit
pre-commit install
```

The gitleaks hook blocks accidental secret commits. The intended demo secret
in `app.py` is explicitly excluded via `.gitleaks.toml`.

## Development & provenance

This project was initially developed in an isolated local environment for security reasons. The public repository starts with a sanitized snapshot; it does not contain the original private commit history. Future development is done incrementally in this repository with public CI and release tags. All secrets and credentials were removed before publication; absolute local paths are sanitized.
