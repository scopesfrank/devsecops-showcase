import sqlite3
from flask import Flask, request, jsonify

app = Flask(__name__)

# SCHWACHSTELLE 1: Hartcodiertes Secret (CWE-798). Dummy-Wert, kein echtes Credential;
# per .gitleaks.toml vom Secret-Scan ausgenommen.
ADMIN_SECRET_TOKEN = "DEV_SECRET_SUPERADMIN_KEY_2026_DO_NOT_LEAK"

def init_db():
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, role TEXT);")
    cursor.execute("DELETE FROM users;")
    cursor.execute("INSERT INTO users (username, role) VALUES ('admin', 'superadmin');")
    cursor.execute("INSERT INTO users (username, role) VALUES ('alice', 'developer');")
    conn.commit()
    conn.close()

@app.route("/")
def home():
    return "DevSecOps Demo App läuft! Teste /user?name=alice"

# SCHWACHSTELLE 2: SQL Injection via String-Formatierung (CWE-89).
# Bewusste, dokumentierte Ausnahme vom SAST-Gate: die betroffenen Zeilen tragen
# `# nosemgrep`, damit die Pipeline gruen bleibt (siehe README, Abschnitt
# "Bewusste Findings / dokumentierte Ausnahmen"). Der Scanner laeuft weiter und
# wuerde NEUE Findings jederzeit wieder blockieren.
@app.route("/user", methods=["GET"])
def get_user():
    username = request.args.get("name", "")  # nosemgrep
    
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    
    # Unsichere String-Konkatenation statt Parametrisierung (bewusst, Lehrzweck)
    query = f"SELECT id, username, role FROM users WHERE username = '{username}'"  # nosemgrep
    
    try:
        cursor.execute(query)  # nosemgrep
        rows = cursor.fetchall()
        conn.close()
        return jsonify({"results": rows, "executed_query": query})
    except Exception as e:
        conn.close()
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    init_db()
    # SCHWACHSTELLE 3: debug=True und Binden an eine externe Adresse (CWE-489 / CWE-668).
    app.run(host="0.0.0.0", port=5000, debug=True)  # nosemgrep
