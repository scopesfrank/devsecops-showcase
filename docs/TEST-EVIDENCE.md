# Test-Evidenz - devsecops-showcase

> Automatisch erzeugt vom lokalen Tool `gen_evidence.py` (nicht Teil dieses Repos) - reproduzierbar, nicht handgepflegt.

## Metadaten

- **Lauf (CET):** 2026-12-21T21:32:00+0100
- **Testbefehl:** `<hermes-root>\devsecops-showcase\.venv\Scripts\python.exe -m py_compile app.py`
- **Commit:** `b57dac3014ca22f2b8cd97d66bd2fd2809305f87` (main)
- **Commit-Zeitstempel:** 2026-12-21T21:31:56+01:00
- **Working tree dirty:** ja
- **Status:** `pass`
- **Exit-Code:** 0
- **Dauer:** 0.4 s
- **Roh-Log:** `test-evidence/run-20261221T213207.log` (357 bytes)
- **SHA256 (Log):** `e7fe2df9b91dee89375beb537401be725e6d5ce8ec2c2d9969f6b2a1ed8d93d6`
- **Anmerkung:** SAST/IaC/Container-Scan laeuft in GitHub Actions (semgrep --config auto --error, trivy, checkov).

## App-Tests (pytest)

Zusaetzlich zur statischen Pruefung deckt `tests/test_app.py` das tatsaechliche
Verhalten von `app.py` ab: Startseite, Nutzerlookup, Randfall ohne `name`,
die SQL-Injection (V2) sowie den Fehlerpfad bei ungueltigem SQL (Status 500,
`error` als nicht-leerer String). Der Fehlerpfad liefert bewusst kein
`executed_query`.

- **Testbefehl (lokal, Windows):** `.venv/Scripts/python.exe -m pytest tests/test_app.py -q`
- **CI:** Job `Tests (pytest)` in `.github/workflows/security-scan.yml`
  (`python3 -m pytest tests/test_app.py -q`)

## Integrität

Der SHA256 des Roh-Logs + der Commit-SHA/Zeitstempel oben erlauben einem Prüfer, den Lauf eindeutig zu referenzieren. Der Befehl oben ist auf demselben Commit reproduzierbar.
