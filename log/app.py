from datetime import datetime, timezone

from flask import Flask, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest

app = Flask(__name__)

# Licznik prób z jedną etykietą: wynik sprawdzenia (true/false) - bez skrótu ani jego fragmentu
ATTEMPTS = Counter("log_attempts", "Liczba zarejestrowanych prób sprawdzenia", ["found"])


@app.post("/log")
def log_attempt():
    data = request.get_json(silent=True) or {}
    # Tylko metadane próby - usługa log nie dostaje pełnego skrótu, hasła ani dostępu do bazy
    entry = {
        "time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "hash_prefix": str(data.get("hash_prefix", ""))[:5],
        "found": bool(data.get("found")),
    }
    print(f"log: {entry}", flush=True)
    ATTEMPTS.labels(found=str(entry["found"]).lower()).inc()
    return jsonify({"status": "logged"}), 201


@app.get("/metrics")
def metrics():
    # Format tekstowy, który odczytuje (scrapuje) Prometheus
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
