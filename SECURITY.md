# Security Policy

> [!WARNING]
> **This application is intentionally vulnerable.** It exists as a scanner target for a
> DevSecOps pipeline demonstration. **Do not deploy it** or expose it to any network.

## Reporting a vulnerability

The flaws in `app.py` are deliberate; they are not "vulnerabilities to report". If you find an
issue that is **not** part of the intended demonstration (for example, a flaw in the CI
configuration itself), please report it privately via
[GitHub private vulnerability reporting](https://github.com/scopesfrank/devsecops-showcase/security/advisories/new).

## Intended weaknesses (do not fix without intent)

- V1: hardcoded secret in source.
- V2: SQL injection (CWE-89) in a query.
- V3: debug mode enabled / binding to an external interface.

## Intent of the pipeline

The CI runs the scanners on pushes to main/feature branches and PRs to main. The SAST gate (Semgrep) fails the build on any
finding that is not a documented `# nosemgrep` suppression. The container CVE scan (Trivy)
is report-only: the intentionally outdated pinned dependencies would otherwise keep the build
permanently red. See the README ("Intentional findings - documented suppressions").
