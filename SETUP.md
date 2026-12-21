# Setup

Diese Anwendung ist eine **absichtlich verwundbare** Flask-Demo für DevSecOps-Übungen.
Zweck: eine App mit bekannten, reproduzierbaren Schwachstellen, gegen die die
Security-Pipeline (Semgrep / Trivy / Checkov) und manuelle Checks laufen.

> ⚠️ **Nur für Lern- und Demonstrationszwecke.** Enthält bewusst Sicherheitslücken und
> ein Dummy-Secret. Die Anwendung nur lokal ausführen - niemals produktiv einsetzen oder
> öffentlich erreichbar deployen.

## Anwendung starten

```bash
python -m venv .venv
source .venv/Scripts/activate     # Windows (Git Bash); Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python app.py
# -> http://localhost:5000
```

Endpunkte:

- `GET /` - Health/Info
- `GET /user?name=<username>` - Nutzerabfrage (bewusst per String-Konkatenation)

## Bewusste Schwachstellen (Lehrzweck)

| ID | Beschreibung | CWE |
|----|--------------|-----|
| V1 | Hartcodiertes Admin-Secret in `app.py` | CWE-798 |
| V2 | SQL-Injection via String-Formatierung in `/user` | CWE-89 |
| V3 | `debug=True` und Binden an eine externe Adresse in `app.run` | CWE-489 / CWE-668 |

Verifiziert: `/user?name=' OR '1'='1` liefert alle Zeilen (inkl. `admin`).

## Security-Tooling

- `.github/workflows/security-scan.yml`: Semgrep (SAST), Docker-Build, Trivy (Image-CVEs),
  Checkov (Dockerfile + GitHub Actions). Alle Actions auf Commit-SHAs gepinnt.
- `.pre-commit-config.yaml`: gitleaks (Secret-Scanning). Lokal aktivieren mit
  `pip install pre-commit && pre-commit install`. Hinweis: der Hook baut gitleaks per Go;
  auf Systemen ohne Go-Toolchain laeuft er nicht - dort gitleaks als System-Binary
  einbinden (oder Go installieren); den Hook bitte nicht umgehen.
- `.gitleaks.toml`: nimmt das beabsichtigte Demo-Secret vom Scan aus.
- `Dockerfile`: `python:3.13-slim` (Dependabot) plus gepinnte Alt-Deps (`Flask==2.3.3`, `Werkzeug==2.3.8`) als reproduzierbares CVE-Material;
  gehaertet gegenueber der Demo-Version (nicht-root `USER`, `HEALTHCHECK`).
- `.github/dependabot.yml`: `cooldown: default-days: 7` je Ökosystem (Supply-Chain-Haertung).

## Hinweis zu den Abhängigkeiten

`requirements.txt` pinnt bewusst aeltere Versionen (Flask 2.3.3 / Werkzeug 2.3.8, 2.x-Linie), damit der
Container-Scan reproduzierbar CVEs findet. Das ist Teil der Demo, kein Versehen.
