# Changelog

All notable changes to this project are documented in this file. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.0] - 2026-12-10
Initial public snapshot (sanitized). The repository does not contain the original private
commit history - see "Development & provenance" in the README.

### Added
- `app.py` - a deliberately vulnerable Flask application (V1 hardcoded secret, V2 SQL injection,
  V3 debug mode / external bind) used as a scanner target.
- A CI security pipeline (`.github/workflows/security-scan.yml`) running **Semgrep**, **Trivy**
  and **Checkov**, with gates set to fail the build on findings (red by design).
- A `gitleaks` pre-commit hook (`.pre-commit-config.yaml`, `.gitleaks.toml`).
