# Changelog

All notable changes to this project are documented in this file. The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed
- `app.py`: the intentional findings are declared as documented suppressions (V2/V3 via
  `# nosemgrep`; V1's demo secret via the gitleaks allowlist), so the SAST gate is green
  while still failing on any *new* finding.
- The Trivy container CVE scan is now report-only (`exit-code: 0`): the intentionally
  outdated base image / pinned old deps would otherwise keep the build permanently red.
- Docs (README, README.de, ARCHITECTURE, SECURITY, TESTING) updated from "intentionally red"
  to the documented-suppression / report-only model.

## [0.1.0] - 2026-12-10
Initial public snapshot (sanitized). The repository does not contain the original private
commit history - see "Development & provenance" in the README.

### Added
- `app.py` - a deliberately vulnerable Flask application (V1 hardcoded secret, V2 SQL injection,
  V3 debug mode / external bind) used as a scanner target.
- A CI security pipeline (`.github/workflows/security-scan.yml`) running **Semgrep**, **Trivy**
  and **Checkov**. The intentional findings are documented suppressions (V2/V3 via
  `# nosemgrep`; V1 via the gitleaks allowlist), so the pipeline is green while the gate
  still fails on any *new* finding.
- A `gitleaks` pre-commit hook (`.pre-commit-config.yaml`, `.gitleaks.toml`).
