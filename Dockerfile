# Base-Image python:3.13-slim (Dependabot); CVE-Material aus gepinnten Alt-Deps (Flask 2.3.3 / Werkzeug 2.3.8)
FROM python:3.13-slim

WORKDIR /app

# Abhängigkeiten kopieren und installieren
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Anwendungscode übertragen
COPY app.py .

# Container-Härtung: Nicht-root-Benutzer anlegen und verwenden.
RUN useradd --create-home --shell /usr/sbin/nologin appuser
USER appuser

# Port dokumentieren
EXPOSE 5000

# Healthcheck ohne Zusatzpakete (über Python).
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:5000/').status == 200 else 1)"

# Server starten
CMD ["python", "app.py"]
