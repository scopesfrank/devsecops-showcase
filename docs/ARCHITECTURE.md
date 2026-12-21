# Architecture

This repository is a **demonstration of a DevSecOps pipeline**, not a product. The
application is a small Flask service that is intentionally vulnerable; the real subject of the
repo is the CI/CD security configuration around it.

## Components

- **Application** (`app.py`): Flask. Three deliberately vulnerable versions (V1 hardcoded
  secret, V2 SQL injection, V3 debug/external bind).
- **Container** (`Dockerfile`): builds a runnable image of the app.
- **CI pipeline** (`.github/workflows/security-scan.yml`): three scanners run on pushes to main/feature branches and PRs to main.
  - **Semgrep** - SAST (source).
  - **Trivy** - container / dependency vulnerabilities.
  - **Checkov** - infrastructure-as-code configuration.
  The SAST gate fails the job on any finding (exit code 1, no soft-fail), and the IaC gate
  (Checkov, `soft_fail: false`) blocks on any finding too; the intentional
  findings are documented suppressions (V2/V3 via `# nosemgrep`; V1's demo secret via the
  gitleaks allowlist). The container
  CVE scan (Trivy) is **report-only** - the base image is `python:3.13-slim` (Dependabot),
  only the pinned old dependencies (`Flask==2.3.3`, `Werkzeug==2.3.8`) are outdated and
  would otherwise keep the build permanently red.
- **Pre-commit** (`.pre-commit-config.yaml`, `.gitleaks.toml`): a `gitleaks` secret scan before commit.

## Flow

1. Push / pull request triggers the workflow.
2. Semgrep, Trivy and Checkov run and report.
3. The intentional findings are suppressed by documented markers (V2/V3: `# nosemgrep`;
   V1: gitleaks allowlist), so the pipeline is green; any *new* finding fails the gate.
