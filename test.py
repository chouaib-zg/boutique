import json, time, urllib.request as u, urllib.error

def call(method, url, data=None):
    req = u.Request(url, method=method, headers={"Content-Type": "application/json"},
                    data=json.dumps(data).encode() if data else None)
    try:
        with u.urlopen(req) as r:
            code, body = r.status, json.load(r)
    except urllib.error.HTTPError as e:
        code, body = e.code, json.load(e)
    print(method, url, "->", code, body)
    return code, body

U, O = "http://localhost:5001", "http://localhost:5002"
_, user = call("POST", U + "/users", {"name": "Amine", "email": f"amine{time.time_ns()}@enp.dz"})
_, order = call("POST", O + "/orders", {"user_id": user["id"], "product": "Clavier", "quantity": 2, "price": 3000})
call("POST", f"{O}/orders/{order['id']}/pay")
call("POST", f"{O}/orders/{order['id']}/pay")   # 2e fois : pas de double paiement
call("POST", O + "/orders", {"user_id": 9999, "product": "X", "quantity": 1, "price": 10})   # 404
_, big = call("POST", O + "/orders", {"user_id": user["id"], "product": "Serveur", "quantity": 1, "price": 500000})
call("POST", f"{O}/orders/{big['id']}/pay")     # 402
