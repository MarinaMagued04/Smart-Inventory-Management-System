import os
import time

import psycopg2
from flask import Flask, jsonify, request
from prometheus_client import CONTENT_TYPE_LATEST, Gauge, generate_latest

app = Flask(__name__)

DB = dict(
    host=os.getenv("DB_HOST", "db"),
    dbname=os.getenv("DB_NAME", "inventory"),
    user=os.getenv("DB_USER", "inventory"),
    password=os.getenv("DB_PASSWORD", "inventory"),
)

stock_gauge = Gauge("inventory_stock_level", "Current stock per product", ["product"])


def query(sql, params=(), fetch=False):
    conn = psycopg2.connect(**DB)
    try:
        with conn, conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall() if fetch else None
    finally:
        conn.close()


def init_db():
    for _ in range(15):
        try:
            query(
                """CREATE TABLE IF NOT EXISTS items (
                       id SERIAL PRIMARY KEY,
                       name TEXT UNIQUE NOT NULL,
                       quantity INT NOT NULL DEFAULT 0,
                       threshold INT NOT NULL DEFAULT 10)"""
            )
            return
        except psycopg2.OperationalError:
            time.sleep(2)
    raise RuntimeError("database not reachable")


init_db()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/items")
def list_items():
    rows = query("SELECT id, name, quantity, threshold FROM items ORDER BY id", fetch=True)
    return jsonify([dict(id=r[0], name=r[1], quantity=r[2], threshold=r[3]) for r in rows])


@app.post("/items")
def add_item():
    d = request.get_json(force=True)
    query(
        "INSERT INTO items (name, quantity, threshold) VALUES (%s, %s, %s)",
        (d["name"], d.get("quantity", 0), d.get("threshold", 10)),
    )
    return {"created": d["name"]}, 201


@app.put("/items/<int:item_id>")
def update_item(item_id):
    d = request.get_json(force=True)
    query("UPDATE items SET quantity = %s WHERE id = %s", (d["quantity"], item_id))
    return {"updated": item_id}


@app.get("/metrics")
def metrics():
    for name, qty in query("SELECT name, quantity FROM items", fetch=True):
        stock_gauge.labels(product=name).set(qty)
    return generate_latest(), 200, {"Content-Type": CONTENT_TYPE_LATEST}
