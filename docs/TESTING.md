# Testing

## Run the app locally

```bash
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt     # Windows
# or: source .venv/bin/activate && pip install -r requirements.txt
python app.py
```

## Run the scanners locally

```bash
# Semgrep (SAST)
semgrep --config auto app.py

# Trivy (container)
docker build -t devsecops-showcase . && trivy image devsecops-showcase

# gitleaks (secrets, staged)
pre-commit run gitleaks --all-files
```

## Expected result

Locally, `semgrep --config auto app.py` reports the by-design issues; in CI the affected
code lines carry documented `# nosemgrep` markers (V2/V3) and the demo secret is excluded
via the gitleaks allowlist (V1), so the SAST gate is green (but still fails on any
*new* finding). The container CVE scan (Trivy) is report-only and prints the CVEs of the
intentionally outdated pinned dependencies to the job log. See the README
("Intentional findings - documented suppressions").
