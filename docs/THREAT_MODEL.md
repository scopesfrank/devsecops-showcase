# Threat model

This is a deliberately vulnerable target; the "threat model" documents the intended
weaknesses and how the pipeline is meant to catch them.

## Intended weaknesses (by design)

| # | Weakness | Class | Expected to be caught by |
|---|---|---|---|
| V1 | Hardcoded secret in `app.py` | Secret in source | Semgrep / gitleaks (allowlisted as a demo secret) |
| V2 | SQL injection in a query | CWE-89 | Semgrep |
| V3 | `debug=True` / external bind | Misconfiguration | Semgrep (Checkov covers the Dockerfile / GH-Actions configs) |

## Assets (mock)

None real. The database is seeded with demo data only.

## Non-goals

- This app is not hardened and must never run on a reachable network.
- The pipeline is not a reference for a *passing* configuration; it demonstrates **blocking** gates.

## What the pipeline demonstrates

- Findings fail the build (fail-closed gates: SAST and IaC scan; the container CVE scan is intentionally report-only), so insecure changes cannot merge by accident.
- Secret scanning runs locally via the pre-commit hook (gitleaks); the CI runs the SAST, IaC and container scans.
