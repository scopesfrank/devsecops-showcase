"""App-Tests fuer die absichtlich verwundbare Flask-Demo-App.

Getestet wird das tatsaechliche Verhalten von app.py (nicht die Haertung):
- GET / liefert 200 und den Hinweistext.
- GET /user?name=alice liefert den Nutzer alice aus der SQLite-DB.
- Der SQL-Injection-Fall (V2, CWE-89) wird als bewusstes Verhalten belegt.
- Randfall ohne name-Parameter und Fehlerfall mit ungueltigem SQL.

Jeder Test arbeitet in einem temporaeren Arbeitsverzeichnis, damit users.db
nicht im Repo-Wurzelverzeichnis landet.
"""

import sqlite3
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import app as app_module  # noqa: E402


@pytest.fixture()
def client(tmp_path, monkeypatch):
    """Testclient mit frisch initialisierter users.db im Temp-Verzeichnis."""
    monkeypatch.chdir(tmp_path)
    app_module.init_db()
    app_module.app.config.update(TESTING=True)
    with app_module.app.test_client() as test_client:
        yield test_client


def test_home_returns_200_with_info_text(client):
    response = client.get("/")
    assert response.status_code == 200
    assert b"DevSecOps Demo App" in response.data
    assert b"/user?name=alice" in response.data


def test_user_lookup_returns_alice(client):
    response = client.get("/user?name=alice")
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["results"] == [[2, "alice", "developer"]]
    assert payload["executed_query"].endswith("WHERE username = 'alice'")


def test_user_lookup_unknown_name_returns_empty_list(client):
    response = client.get("/user?name=nobody")
    assert response.status_code == 200
    assert response.get_json()["results"] == []


def test_missing_name_parameter_returns_empty_list(client):
    # Randfall: ohne name-Parameter wird mit leerem String gesucht.
    response = client.get("/user")
    assert response.status_code == 200
    assert response.get_json()["results"] == []


def test_sqli_returns_all_rows_including_admin(client):
    # V2 (CWE-89): bewusstes Verhalten der Demo. Der ungefilterte Name bricht
    # aus dem String-Literal aus; die Abfrage liefert alle Zeilen inkl. admin.
    response = client.get("/user?name=' OR '1'='1")
    assert response.status_code == 200
    payload = response.get_json()
    rows = payload["results"]
    assert len(rows) == 2
    assert [row[1] for row in rows] == ["admin", "alice"]
    assert ["admin", "superadmin"] in [row[1:] for row in rows]
    assert "OR '1'='1" in payload["executed_query"]


def test_malformed_name_returns_500_with_error(client):
    # Fehlerfall: ein einzelnes Quote erzeugt ungueltiges SQL. Die App faengt
    # die sqlite3-Exception und antwortet mit 500 und der Fehlermeldung.
    response = client.get("/user?name='")
    assert response.status_code == 500
    payload = response.get_json()
    assert "error" in payload
    assert isinstance(payload["error"], str) and payload["error"].strip()
    # Der Fehlerpfad in app.py gibt nur {"error": ...} zurueck; executed_query
    # und results sind dort bewusst nicht enthalten (der kaputte Query wird
    # nicht ausgeliefert). Der Meldungstext selbst ist sqlite-abhaengig
    # (z. B. 'unrecognized token' oder 'syntax error').
    assert set(payload.keys()) == {"error"}
    # Der Fehlerpfad schliesst die Verbindung und laesst die Daten intakt.
    conn = sqlite3.connect("users.db")
    try:
        assert conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 2
    finally:
        conn.close()
