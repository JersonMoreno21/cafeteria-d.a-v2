
from flask import Flask, render_template, request, jsonify
import sqlite3
from datetime import datetime

app = Flask(__name__)
DB = "cafeteria.db"

def db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/")
def index():
    return render_template("cafeteria.html")

@app.route("/api/products", methods=["GET"])
def get_products():
    c = db()
    data = c.execute("SELECT * FROM products").fetchall()
    c.close()
    return jsonify([dict(p) for p in data])

@app.route("/api/products", methods=["POST"])
def add_product():
    p = request.json
    c = db()
    c.execute(
        "INSERT INTO products (name, description, price, stock) VALUES (?,?,?,?)",
        (p["name"], p["description"], p["price"], p["stock"])
    )
    c.commit()
    c.close()
    return jsonify({"ok": True})

@app.route("/api/orders", methods=["POST"])
def save_order():
    o = request.json
    c = db()
    cur = c.execute(
        "INSERT INTO orders (date, customer_name, address, phone, payment, total) VALUES (?,?,?,?,?,?)",
        (datetime.now().strftime("%Y-%m-%d %H:%M"),
         o["customer"]["name"],
         o["customer"]["address"],
         o["customer"]["phone"],
         o["payment"],
         o["total"])
    )
    order_id = cur.lastrowid

    for item in o["items"]:
        c.execute(
            "INSERT INTO order_items (order_id, product_name, quantity, price) VALUES (?,?,?,?)",
            (order_id, item["name"], item["quantity"], item["price"])
        )
        c.execute(
            "UPDATE products SET stock = stock - ? WHERE id = ?",
            (item["quantity"], item["id"])
        )

    c.commit()
    c.close()
    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run()
