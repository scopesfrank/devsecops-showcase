🌐 [English](README.md) · [Deutsch](README.de.md)

# devsecops-showcase

[![DevSecOps Security Pipeline](https://github.com/scopesfrank/devsecops-showcase/actions/workflows/security-scan.yml/badge.svg)](https://github.com/scopesfrank/devsecops-showcase/actions/workflows/security-scan.yml)

Doku: [Architektur](docs/ARCHITECTURE.md) · [Threat Model](docs/THREAT_MODEL.md) · [Testing](docs/TESTING.md) · [SECURITY.md](SECURITY.md) · [CHANGELOG.md](CHANGELOG.md)

Absichtlich **verwundbare** Flask-Demo-App mit einer vollständigen Security-Pipeline.
Das Repo zeigt den DevSecOps-Loop end-to-end: verwundbare Anwendung -> Pipeline findet
die Lücken -> Gate blockiert den Merge. Die drei bewussten Schwachstellen sind als
dokumentierte Ausnahmen deklariert (V2/V3 per `# nosemgrep`, V1 über die
gitleaks-Allowlist), damit die CI **gruen** bleibt - der Scanner läuft weiter und
blockiert jedes *neue* Finding (Details unter "Bewusste Findings - dokumentierte Ausnahmen").

> **Status: Demonstrations-Repository.** **Nur für Lern- und Demonstrationszwecke.** Enthält bewusst Sicherheitslücken und ein
> Dummy-Secret. Die Anwendung nur lokal ausführen - niemals produktiv einsetzen oder
> öffentlich erreichbar deployen.

## Was das Repo demonstriert

- **SAST** mit [Semgrep](https://semgrep.dev) (offizielles `semgrep/semgrep`-Image)
- **Container-CVE-Scan** mit [Trivy](https://trivy.dev)
- **IaC-/Config-Scan** mit [Checkov](https://www.checkov.io) (Dockerfile + Workflows)
- **Secret-Scanning** mit [gitleaks](https://gitleaks.io) als `pre-commit`-Hook
- **CI-Gates**: SAST-Findings lassen den Build fehlschlagen; der Container-CVE-Scan laeuft report-only (siehe unten)
- **Supply-Chain-Härtung**: alle Actions auf unveränderliche Commit-SHAs gepinnt,
  minimale Token-Permissions (`contents: read`)

## Struktur

```
app.py                                  # absichtlich verwundbare Flask-App
requirements.txt
Dockerfile                              # python:3.13-slim; CVE-Material aus gepinnten Alt-Deps
.github/workflows/security-scan.yml     # Semgrep + Trivy + Checkov + pytest
tests/test_app.py                       # App-Tests (pytest)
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
# -> http://localhost:5000
```

Endpunkte:

- `GET /` - Health/Info
- `GET /user?name=<username>` - Nutzerabfrage (bewusst per String-Konkatenation)

## Pipeline

`.github/workflows/security-scan.yml` laeuft bei Push auf `main`/`feature/*` und bei
Pull Requests gegen `main`. Drei Jobs:

1. **SAST (Semgrep)** - `semgrep scan --config auto --error`
2. **Container & IaC (Trivy, Checkov)** - Docker-Build, Image-CVE-Scan (report-only), IaC-Scan
3. **Tests (pytest)** - `python3 -m pytest tests/test_app.py -q`

Alle Drittanbieter-Actions sind auf Commit-SHAs gepinnt (kein `@master`, keine beweglichen
Tags) - das verhindert Tag-Mutation-Angriffe auf die CI-Kette.

## Bewusste Findings - dokumentierte Ausnahmen

Die drei bewussten Schwachstellen (V1-V3) sind das *Thema* der Demo, keine Versehen.
Deshalb laesst das SAST-Gate sie nicht fehlschlagen: die betroffenen Code-Zeilen in
`app.py` tragen `# nosemgrep`-Marker mit Begruendung (V2/V3), das Demo-Secret ist per
gitleaks-Allowlist vom Secret-Scan ausgenommen (V1). So bleibt die CI **gruen**, waehrend
die Pipeline bei jedem Push/PR laeuft und bei jedem *neuen* Finding fehlschlaegt.

Nachweis, dass das Gate noch greift: einen `# nosemgrep`-Marker entfernen und pushen -
Semgrep laesst den Build fehlschlagen. Um die Schwachstellen ganz zu entfernen, `app.py`
haerten (parametrisierte Queries, Secret aus der Umgebung, `debug=False`, Binden an
`0.0.0.0`) und die Suppression-Marker entfernen.

### Container-CVE-Scan ist report-only

Die gepinnten Alt-Abhaengigkeiten (`Flask==2.3.3`, `Werkzeug==2.3.8`) sind bewusst
veraltet, um reproduzierbar CVEs zu erzeugen - das ist Teil der Demo; das Basis-Image
(`python:3.13-slim`) wurde per Dependabot aktualisiert (Commit `6b20221`). Das Trivy-Gate
ist daher **report-only** (`exit-code: 0`): es schreibt die gefundenen CVEs (CRITICAL/HIGH,
nur Findings mit verfuegbarem Fix) ins Job-Log, laesst den Build aber nicht fehlschlagen.
Harte Merge-Blocker sind der SAST-Job (Semgrep) und der IaC-Job (Checkov, `soft_fail: false`);
beide schlagen bei jedem Finding fehl, das keine dokumentierte Ausnahme ist.

## pre-commit (lokal)

```bash
pip install pre-commit
pre-commit install
```

Der gitleaks-Hook blockiert versehentliche Secret-Commits. Das beabsichtigte Demo-Secret
in `app.py` ist per `.gitleaks.toml` explizit ausgenommen.

## Entwicklung & Provenienz

Dieses Projekt wurde aus Sicherheitsgründen zunächst in einer isolierten lokalen Umgebung entwickelt. Das öffentliche Repository startet mit einem bereinigten Snapshot; es enthält nicht die ursprüngliche private Commit-Historie. Die Weiterentwicklung erfolgt inkrementell in diesem Repository - mit öffentlicher CI und Release-Tags. Alle Secrets und Zugangsdaten wurden vor der Veröffentlichung entfernt; absolute lokale Pfade sind sanitisiert.
