import os, sqlite3, requests
from flask import Flask, request, jsonify

app = Flask(__name__)
DB = os.getenv("DB_PATH", "/data/orders.db")
# Dans Docker, le nom du service sert de nom DNS
USERS_URL = os.getenv("USERS_URL", "http://users:5000")
PAYMENT_URL = os.getenv("PAYMENT_URL", "http://payment:5000")

def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c

with db() as c:
    c.execute("CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, user_id INTEGER, product TEXT, total INTEGER, status TEXT)")

def find(oid):
    with db() as c:
        r = c.execute("SELECT * FROM orders WHERE id=?", (oid,)).fetchone()
    return dict(r) if r else None

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/orders")
def create():
    d = request.get_json(silent=True) or {}
    uid, product = d.get("user_id"), d.get("product")
    qty, price = d.get("quantity"), d.get("price")
    if not product or not all(type(v) is int and v > 0 for v in (uid, qty, price)):
        return {"error": "user_id, product, quantity, price (entiers positifs) obligatoires"}, 400
    try:
        r = requests.get(f"{USERS_URL}/users/{uid}", timeout=3)
    except requests.RequestException:
        return {"error": "service utilisateurs indisponible"}, 503
    if r.status_code == 404:
        return {"error": "utilisateur introuvable"}, 404
    if not r.ok:
        return {"error": "erreur du service utilisateurs"}, 502
    with db() as c:
        oid = c.execute("INSERT INTO orders(user_id,product,total,status) VALUES(?,?,?,'PENDING')",
                        (uid, product, qty * price)).lastrowid
    return find(oid), 201

@app.get("/orders")
def all_orders():
    with db() as c:
        return jsonify([dict(r) for r in c.execute("SELECT * FROM orders")])

@app.get("/orders/<int:oid>")
def one(oid):
    return find(oid) or ({"error": "commande introuvable"}, 404)

@app.post("/orders/<int:oid>/pay")
def pay(oid):
    order = find(oid)
    if not order:
        return {"error": "commande introuvable"}, 404
    if order["status"] == "PAID":
        return order
    try:
        r = requests.post(f"{PAYMENT_URL}/payments",
                          json={"order_id": oid, "amount": order["total"]}, timeout=3)
    except requests.RequestException:
        # Reponse inconnue : la commande reste PENDING, on peut reessayer sans double debit
        return {"error": "service paiement indisponible, reessayez"}, 503
    if r.status_code == 402:
        return {"error": "paiement refuse"}, 402
    if not r.ok:
        return {"error": "erreur du service paiement"}, 502
    with db() as c:
        c.execute("UPDATE orders SET status='PAID' WHERE id=?", (oid,))
    return find(oid)
