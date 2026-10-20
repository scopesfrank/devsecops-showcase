import sqlite3
from flask import Flask, request, jsonify

app = Flask(__name__)

# SCHWACHSTELLE 1: Hartcodiertes Secret (CWE-798)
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

@app.after_request
def add_security_headers(response):
    response.headers['X-Frame-Options'] = 'SAMEORIGIN'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers['X-XSS-Protection'] = '1; mode=block'
    response.headers['Content-Security-Policy'] = "default-src 'self'; script-src 'self'; object-src 'none'"
    response.headers['Permissions-Policy'] = "geolocation=(), microphone=(), camera=()"
    response.headers['Cross-Origin-Embedder-Policy'] = "require-corp"
    response.headers['Cross-Origin-Opener-Policy'] = "same-origin"
    response.headers['Cache-Control'] = "no-store, max-age=0"
    response.headers['Server'] = "Hidden"
    return response

@app.route("/")
def home():
    return "DevSecOps Demo App läuft! Teste /user?name=alice"

# SCHWACHSTELLE 2: SQL Injection via String-Formatierung (CWE-89)
@app.route("/user", methods=["GET"])
def get_user():
    username = request.args.get("name", "")
    
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    
    # Unsichere String-Konkatenation statt Parametrisierung
    query = f"SELECT id, username, role FROM users WHERE username = '{username}'"
    print(f"[DEBUG QUERY] {query}")
    
    try:
        cursor.execute(query)
        rows = cursor.fetchall()
        conn.close()
        return jsonify({"results": rows, "executed_query": query})
    except Exception as e:
        conn.close()
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)