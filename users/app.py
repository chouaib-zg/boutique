import os, sqlite3
from flask import Flask, request, jsonify

app = Flask(__name__)
DB = os.getenv("DB_PATH", "/data/users.db")

def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c

with db() as c:
    c.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, name TEXT, email TEXT UNIQUE)")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/users")
def create():
    d = request.get_json(silent=True) or {}
    if not d.get("name") or not d.get("email"):
        return {"error": "name et email obligatoires"}, 400
    try:
        with db() as c:
            uid = c.execute("INSERT INTO users(name,email) VALUES(?,?)", (d["name"], d["email"])).lastrowid
    except sqlite3.IntegrityError:
        return {"error": "email deja utilise"}, 409
    return {"id": uid, "name": d["name"], "email": d["email"]}, 201

@app.get("/users")
def all_users():
    with db() as c:
        return jsonify([dict(r) for r in c.execute("SELECT * FROM users")])

@app.get("/users/<int:uid>")
def one(uid):
    with db() as c:
        r = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    return dict(r) if r else ({"error": "utilisateur introuvable"}, 404)
