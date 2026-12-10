🌐 [English](README.md) · [Deutsch](README.de.md)

# devsecops-showcase

[![DevSecOps Security Pipeline](https://github.com/scopesfrank/devsecops-showcase/actions/workflows/security-scan.yml/badge.svg)](https://github.com/scopesfrank/devsecops-showcase/actions/workflows/security-scan.yml)
![CI-Status: absichtlich rot](https://img.shields.io/badge/CI-absichtlich%20rot-red)

Absichtlich **verwundbare** Flask-Demo-App mit einer vollständigen Security-Pipeline.
Das Repo zeigt den DevSecOps-Loop end-to-end: verwundbare Anwendung -> Pipeline findet
die Lücken -> Gate blockiert den Merge. Die CI-Checks stehen bewusst rot - die Gates
finden die absichtlichen Schwachstellen (Details unter "Der Build ist absichtlich rot").

> **Nur für Lern- und Demonstrationszwecke.** Enthält bewusst Sicherheitslücken und ein
> Dummy-Secret. Die Anwendung nur lokal ausführen - niemals produktiv einsetzen oder
> öffentlich erreichbar deployen.

## Was das Repo demonstriert

- **SAST** mit [Semgrep](https://semgrep.dev) (offizielles `semgrep/semgrep`-Image)
- **Container-CVE-Scan** mit [Trivy](https://trivy.dev)
- **IaC-/Config-Scan** mit [Checkov](https://www.checkov.io) (Dockerfile + Workflows)
- **Secret-Scanning** mit [gitleaks](https://gitleaks.io) als `pre-commit`-Hook
- **CI-Gates**: Findings ab CRITICAL/HIGH lassen den Build fehlschlagen
- **Supply-Chain-Härtung**: alle Actions auf unveränderliche Commit-SHAs gepinnt,
  minimale Token-Permissions (`contents: read`)

## Struktur

```
app.py                                  # absichtlich verwundbare Flask-App
requirements.txt
Dockerfile                              # bewusst älteres Base-Image (CVE-Material)
.github/workflows/security-scan.yml     # Semgrep + Trivy + Checkov
.pre-commit-config.yaml                 # gitleaks
.gitleaks.toml                          # Allowlist für das Demo-Secret
```

## Bewusste Schwachstellen (Lehrzweck)

| ID | Beschreibung | CWE |
|----|--------------|-----|
| V1 | Hartcodiertes Admin-Secret in `app.py` | CWE-798 |
| V2 | SQL-Injection via String-Formatierung in `/user` | CWE-89 |
| V3 | `debug=True` und Binden an eine externe Adresse in `app.run` | CWE-489 / CWE-668 |

Verifiziert: `/user?name=' OR '1'='1` liefert alle Zeilen (inkl. `admin`).

## Lokal starten

```bash
python -m venv .venv
source .venv/Scripts/activate     # Windows (Git Bash); Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python app.py
# -> http://[IP]:5000
```

Endpunkte:

- `GET /` - Health/Info
- `GET /user?name=<username>` - Nutzerabfrage (bewusst per String-Konkatenation)

## Pipeline

`.github/workflows/security-scan.yml` laeuft bei Push auf `main`/`feature/*` und bei
Pull Requests gegen `main`. Zwei Jobs:

1. **SAST (Semgrep)** - `semgrep scan --config auto --error`
2. **Container & IaC (Trivy, Checkov)** - Docker-Build, Image-CVE-Scan, IaC-Scan

Alle Drittanbieter-Actions sind auf Commit-SHAs gepinnt (kein `@master`, keine beweglichen
Tags) - das verhindert Tag-Mutation-Angriffe auf die CI-Kette.

## Der Build ist absichtlich rot

Da die App bewusst verwundbar ist, findet die Pipeline die Lücken und die Gates schlagen
fehl. Genau das ist das Ziel der Demo: der Nachweis, dass die Pipeline greift. Wer eine
gruene Pipeline braucht, entfernt die Schwachstellen in `app.py` (parametrisierte Queries,
Secret aus der Umgebung, `debug=False`, Binden an `[IP]`).

▶ Nachweis, dass es läuft: [der CI-Lauf auf `main`, der wie beabsichtigt fehlschlug](https://github.com/scopesfrank/devsecops-showcase/actions/runs/48314486559) - Semgrep (SAST) und das Trivy/Checkov-Gate blockieren beide den Merge.

## pre-commit (lokal)

```bash
pip install pre-commit
pre-commit install
```

Der gitleaks-Hook blockiert versehentliche Secret-Commits. Das beabsichtigte Demo-Secret
in `app.py` ist per `.gitleaks.toml` explizit ausgenommen.

##

## Entwicklung & Provenienz

Dieses Projekt wurde aus Sicherheitsgründen zunächst in einer isolierten lokalen Umgebung entwickelt. Das öffentliche Repository startet mit einem bereinigten Snapshot; es enthält nicht die ursprüngliche private Commit-Historie. Die Weiterentwicklung erfolgt inkrementell in diesem Repository - mit öffentlicher CI, signierten Commits und Release-Tags. Alle Secrets und umgebungsspezifischen Daten wurden vor der Veröffentlichung entfernt.
