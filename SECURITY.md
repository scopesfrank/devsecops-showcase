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

The CI gates are **supposed** to fail - a green pipeline here would mean the scanners did not
detect the by-design issues. See the README for the "intentionally red" note.
