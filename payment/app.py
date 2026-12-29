import os, sqlite3
from flask import Flask, request

app = Flask(__name__)
DB = os.getenv("DB_PATH", "/data/payment.db")
LIMIT = 100000  # paiement simule : refus au-dela de ce montant (DA)

def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c

with db() as c:
    c.execute("CREATE TABLE IF NOT EXISTS payments(order_id INTEGER PRIMARY KEY, amount INTEGER)")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/payments")
def pay():
    d = request.get_json(silent=True) or {}
    oid, amount = d.get("order_id"), d.get("amount")
    if not all(type(v) is int and v > 0 for v in (oid, amount)):
        return {"error": "order_id et amount obligatoires"}, 400
    if amount > LIMIT:
        return {"error": "montant refuse"}, 402
    # La cle primaire garantit un seul paiement par commande (idempotence)
    with db() as c:
        new = c.execute("INSERT OR IGNORE INTO payments VALUES(?,?)", (oid, amount)).rowcount
    return {"order_id": oid, "status": "PAID"}, 201 if new else 200
