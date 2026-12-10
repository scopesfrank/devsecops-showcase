# Architecture

This repository is a **demonstration of a DevSecOps pipeline**, not a product. The
application is a small Flask service that is intentionally vulnerable; the real subject of the
repo is the CI/CD security configuration around it.

## Components

- **Application** (`app.py`): Flask. Three deliberately vulnerable versions (V1 hardcoded
  secret, V2 SQL injection, V3 debug/external bind).
- **Container** (`Dockerfile`): builds a runnable image of the app.
- **CI pipeline** (`.github/workflows/security-scan.yml`): three scanners run on every push/PR.
  - **Semgrep** - SAST (source).
  - **Trivy** - container / dependency vulnerabilities.
  - **Checkov** - infrastructure-as-code configuration.
  The SAST gate fails the job on any finding (exit code 1, no soft-fail); the three
  intentional vulnerabilities are documented suppressions (`# nosemgrep`). The container
  CVE scan (Trivy) is **report-only** - the intentionally outdated base image would
  otherwise keep the build permanently red.
- **Pre-commit** (`.pre-commit-config.yaml`, `.gitleaks.toml`): a `gitleaks` secret scan before commit.

## Flow

1. Push / pull request triggers the workflow.
2. Semgrep, Trivy and Checkov run and report.
3. The three intentional vulnerabilities are suppressed by documented `# nosemgrep` markers,
   so the pipeline is green; any *new* finding fails the gate.
