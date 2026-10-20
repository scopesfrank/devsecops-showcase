# Absichtlich älteres Base-Image für spätere CVE-Scans (Tag 12/13)
# FROM python:3.9-slim
FROM python:3.11-slim

WORKDIR /app

# Abhängigkeiten kopieren und installieren
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir --upgrade setuptools jaraco.context wheel

# Anwendungscode übertragen
COPY app.py .

# Port dokumentieren
EXPOSE 5000

# Server starten
CMD ["python", "app.py"]
