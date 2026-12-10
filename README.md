🌐 [English](README.md) · [Deutsch](README.de.md)

# devsecops-showcase

[![DevSecOps Security Pipeline](https://github.com/scopesfrank/devsecops-showcase/actions/workflows/security-scan.yml/badge.svg)](https://github.com/scopesfrank/devsecops-showcase/actions/workflows/security-scan.yml)
![CI status: intentionally red](https://img.shields.io/badge/CI-absichtlich%20rot-red)

Docs: [architecture](docs/ARCHITECTURE.md) · [threat model](docs/THREAT_MODEL.md) · [testing](docs/TESTING.md) · [SECURITY.md](SECURITY.md) · [CHANGELOG.md](CHANGELOG.md)

An intentionally **vulnerable** Flask demo app with a complete security pipeline.
The repo demonstrates the DevSecOps loop end-to-end: vulnerable application -> pipeline finds
the gaps -> gate blocks the merge. The CI checks are deliberately red - the gates
find the intentional vulnerabilities (details under "The build is intentionally red").

> **For learning and demonstration purposes only.** Contains intentional security
> vulnerabilities and a dummy secret. Run the application locally only - never use it in
> production or deploy it publicly reachable.

## What the repo demonstrates

- **SAST** with [Semgrep](https://semgrep.dev) (official `semgrep/semgrep` image)
- **Container CVE scan** with [Trivy](https://trivy.dev)
- **IaC/config scan** with [Checkov](https://www.checkov.io) (Dockerfile + workflows)
- **Secret [SECRET]** with [gitleaks](https://gitleaks.io) as a `pre-commit` hook
- **CI gates**: findings from CRITICAL/HIGH fail the build
- **Supply-chain hardening**: all actions pinned to immutable commit SHAs,
  minimal token permissions (`contents: read`)

## Structure

```
app.py                                  # intentionally vulnerable Flask app
requirements.txt
Dockerfile                              # deliberately older base image (CVE material)
.github/workflows/security-scan.yml     # Semgrep + Trivy + Checkov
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
# -> http://[IP]:5000
```

Endpoints:

- `GET /` - health/info
- `GET /user?name=<username>` - user lookup (deliberately via string concatenation)

## Pipeline

`.github/workflows/security-scan.yml` runs on push to `main`/`feature/*` and on
pull requests against `main`. Two jobs:

1. **SAST (Semgrep)** - `semgrep scan --config auto --error`
2. **Container & IaC (Trivy, Checkov)** - Docker build, image CVE scan, IaC scan

All third-party actions are pinned to commit SHAs (no `@master`, no movable
tags) - this prevents tag-mutation attacks on the CI chain.

## The build is intentionally red

Because the app is intentionally vulnerable, the pipeline finds the gaps and the gates fail.
That is exactly the goal of the demo: proof that the pipeline works. If you need a
green pipeline, remove the vulnerabilities in `app.py` (parameterized queries,
secret from the environment, `debug=False`, bind to `[IP]`).

▶ Proof it runs: [the CI run on `main` that failed as intended](https://github.com/scopesfrank/devsecops-showcase/actions/runs/48314486559) - Semgrep (SAST) and the Trivy/Checkov gate both block the merge.

## pre-commit (local)

```bash
pip install pre-commit
pre-commit install
```

The gitleaks hook blocks accidental secret [SECRET] The intended demo secret
in `app.py` is explicitly excluded via `.gitleaks.toml`.

##

## Development & provenance

This project was initially developed in an isolated local environment for security reasons. The public repository starts with a sanitized snapshot; it does not contain the original private commit history. Future development is done incrementally in this repository with public CI, signed commits, and release tags. All secrets and environment-specific data were removed before publication.
