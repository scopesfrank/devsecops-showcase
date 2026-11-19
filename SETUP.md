# devsecops-showcase — Setup

Örtliches Setup dieser **absichtlich verwundbaren** Demo-App für DevSecOps-Übungen.
Zweck: eine Anwendung mit bekannten, reproduzierbaren Schwachstellen, gegen die die
Security-Pipeline (Semgrep / Trivy / Checkov) und manuelle Checks laufen.

> ⚠️ **Nur lokal / Lernumgebung.** Nicht ins Internet stellen. Enthält bewusst
> Sicherheitslücken und in `app.py` ein Beispiel-Secret.

## Umgebung (hier eingerichtet)

- Interpreter: **Python 3.12**
  (`python`)
- Virtuelle Umgebung: `.venv/` im Projektroot
- Pakete (aus `requirements.txt`): Flask 2.0.1, Werkzeug 2.2.2

### Starten

```bash
cd <repo-root>
./.venv/Scripts/python.exe app.py
# -> http://<host>:5000
```

Endpunkte:
- `GET /` — Health/Info
- `GET /user?name=<username>` — Nutzerabfrage (bewusst per String-Konkatenation)

## Bewusste Schwachstellen (Lehrzweck)

| ID | Beschreibung | CWE |
|---|---|---|
| V1 | Hartcodiertes Admin-Secret in `app.py` | CWE-798 |
| V2 | SQL-Injection via String-Formatierung in `/user` | CWE-89 |
| V3 | `debug=True` und Binden an eine externe Adresse in `app.run` | CWE-489 / CWE-668 |

Verifiziert: `/user?name=' OR '1'='1` liefert alle Zeilen (inkl. `admin`).

## CI / Security-Tooling im Repo

- `.github/workflows/security-scan.yml`: Semgrep (SAST), Docker-Build, Trivy (Image-CVEs),
  Checkov (Dockerfile + GitHub Actions).
- `.pre-commit-config.yaml`: gitleaks.
- `Dockerfile`: bewusst älteres Base-Image (`python:3.9-slim`) für spätere CVE-Scans.

## Bekanntes Setup-Finding

`Flask 2.0.1` + `Werkzeug 2.2.2` sind für den **Test-Client** inkompatibel
(`EnvironBuilder got unexpected keyword argument 'as_tuple'`). Der Server selbst läuft
einwandfrei. Optionen für später: (a) Pin-Paar harmonisieren (z. B. Flask 2.0.x ↔ Werkzeug 2.1.x),
(b) auf aktuelles Flask 3.x heben, (c) Tests über den echten HTTP-Server statt `test_client` fahren.

## Lokale Änderungen (nicht committet)

- `.gitignore` ergänzt: `.venv/`, `__pycache__/`, `*.pyc`, `users.db`
- Diese `SETUP.md`