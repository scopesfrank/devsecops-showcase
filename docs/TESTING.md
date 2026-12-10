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

The scanners **find the by-design issues** and the CI gates **fail** - a green pipeline here
would mean the scanners missed the intended weaknesses. This is documented in the README
("CI status: intentionally red").
