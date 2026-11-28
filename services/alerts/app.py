import os
import threading
import time

import requests
from flask import Flask, jsonify
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, generate_latest

app = Flask(__name__)

INVENTORY_URL = os.getenv("INVENTORY_URL", "http://inventory:5000")
INTERVAL = int(os.getenv("CHECK_INTERVAL", "10"))

low_stock_items = Gauge("low_stock_items", "Items currently below threshold")
alerts_total = Counter("low_stock_alerts_total", "Low-stock alerts raised")

current_alerts = []
already_alerted = set()


def check_loop():
    global current_alerts
    while True:
        try:
            items = requests.get(f"{INVENTORY_URL}/items", timeout=5).json()
            low = [i for i in items if i["quantity"] < i["threshold"]]
            for i in low:
                if i["name"] not in already_alerted:
                    already_alerted.add(i["name"])
                    alerts_total.inc()
                    print(f"ALERT: {i['name']} is low ({i['quantity']} < {i['threshold']})", flush=True)
            already_alerted.intersection_update({i["name"] for i in low})
            current_alerts = low
            low_stock_items.set(len(low))
        except Exception as e:
            print(f"check failed: {e}", flush=True)
        time.sleep(INTERVAL)


threading.Thread(target=check_loop, daemon=True).start()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/alerts")
def alerts():
    return jsonify(current_alerts)


@app.get("/metrics")
def metrics():
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}
