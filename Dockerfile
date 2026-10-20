# Absichtlich älteres Base-Image für spätere CVE-Scans (Tag 12/13)
# FROM python:3.9-slim
FROM python:3.11-slim

# Einen nicht-privilegierten Systemuser anlegen
RUN useradd --create-home appuser

WORKDIR /app

# Abhängigkeiten kopieren und installieren
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir --upgrade setuptools jaraco.context wheel

# Anwendungscode übertragen
COPY app.py .
COPY robots.txt /app
COPY sitemap.xml /app

# Besitzrechte auf den App-Ordner an den User übergeben
RUN chown -R appuser:appuser /app

# Zum non-root User wechseln
USER appuser

# Healthcheck hinzufügen (nutzt Python statt curl, da curl im Slim-Image fehlt)
HEALTHCHECK --interval=30s --timeout=3s \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/')" || exit 1

# Port dokumentieren
EXPOSE 5000

# Server starten
CMD ["python", "app.py"]
