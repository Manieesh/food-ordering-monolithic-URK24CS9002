import os
import re
import sqlite3
from functools import wraps
from pathlib import Path
from werkzeug.security import generate_password_hash, check_password_hash
from flask import Flask, jsonify, render_template, request, session, g

BASE_DIR = Path(__file__).resolve().parent
DATABASE_DIR = BASE_DIR / "database"
DATABASE_DIR.mkdir(exist_ok=True)
DATABASE = DATABASE_DIR / "food_ordering.db"

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-development-secret-key")
app.config["JSON_SORT_KEYS"] = False
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL,
        is_admin INTEGER NOT NULL DEFAULT 0,
        phone TEXT DEFAULT '',
        address TEXT DEFAULT '',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS restaurants (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        cuisine TEXT NOT NULL,
        address TEXT NOT NULL,
        is_active INTEGER NOT NULL DEFAULT 1
    );
    CREATE TABLE IF NOT EXISTS menu_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        restaurant_id INTEGER NOT NULL REFERENCES restaurants(id),
        name TEXT NOT NULL,
        description TEXT DEFAULT '',
        price REAL NOT NULL CHECK(price >= 0),
        emoji TEXT DEFAULT '🍲',
        is_available INTEGER NOT NULL DEFAULT 1
    );
    CREATE TABLE IF NOT EXISTS cart_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        menu_item_id INTEGER NOT NULL REFERENCES menu_items(id),
        quantity INTEGER NOT NULL CHECK(quantity > 0),
        UNIQUE(user_id, menu_item_id)
    );
    CREATE TABLE IF NOT EXISTS orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL REFERENCES users(id),
        total REAL NOT NULL,
        status TEXT NOT NULL DEFAULT 'placed',
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS order_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
        menu_item_id INTEGER REFERENCES menu_items(id),
        item_name TEXT NOT NULL,
        unit_price REAL NOT NULL,
        quantity INTEGER NOT NULL
    );
    CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL UNIQUE REFERENCES orders(id),
        method TEXT NOT NULL,
        amount REAL NOT NULL,
        status TEXT NOT NULL,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    CREATE TABLE IF NOT EXISTS deliveries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL UNIQUE REFERENCES orders(id),
        delivery_person TEXT DEFAULT 'Not assigned',
        phone TEXT DEFAULT '',
        status TEXT NOT NULL DEFAULT 'pending',
        updated_at TEXT DEFAULT CURRENT_TIMESTAMP
    );
    """)
    user_columns = {row["name"] for row in db.execute("PRAGMA table_info(users)").fetchall()}
    if "is_admin" not in user_columns:
        db.execute("ALTER TABLE users ADD COLUMN is_admin INTEGER NOT NULL DEFAULT 0")
    admin_email = "admin@foodexpress.local"
    admin_password_hash = generate_password_hash("Admin@123")
    admin_exists = db.execute("SELECT id FROM users WHERE email=?", (admin_email,)).fetchone()
    if admin_exists is None:
        db.execute("INSERT INTO users(name,email,password_hash,is_admin) VALUES(?,?,?,1)",
                   ("FoodExpress Admin", admin_email, admin_password_hash))
    else:
        # Reset the local classroom demo account to the documented credentials.
        db.execute("UPDATE users SET name=?,password_hash=?,is_admin=1 WHERE email=?",
                   ("FoodExpress Admin", admin_password_hash, admin_email))
    if db.execute("SELECT COUNT(*) FROM restaurants").fetchone()[0] == 0:
        cur = db.execute("INSERT INTO restaurants(name,cuisine,address) VALUES(?,?,?)",
                         ("Green Bowl Kitchen", "Multi-cuisine", "Coimbatore, Tamil Nadu"))
        rid = cur.lastrowid
        samples = [
            (rid, "Classic Veg Burger", "Crispy vegetable patty, lettuce and house sauce.", 119, "🍔"),
            (rid, "Margherita Pizza", "Cheese, basil and tomato on a baked crust.", 229, "🍕"),
            (rid, "Masala Fries", "Golden fries tossed with Indian spices.", 89, "🍟"),
            (rid, "Paneer Wrap", "Grilled paneer with fresh vegetables.", 149, "🌯"),
            (rid, "Chocolate Brownie", "Warm chocolate brownie for dessert.", 99, "🍫"),
            (rid, "Fresh Lime Soda", "Refreshing lime drink.", 59, "🥤"),
        ]
        db.executemany("INSERT INTO menu_items(restaurant_id,name,description,price,emoji) VALUES(?,?,?,?,?)", samples)
    db.commit()


def json_error(message, status=400):
    return jsonify({"error": message}), status


def current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    return get_db().execute("SELECT id,name,email,phone,address,is_admin FROM users WHERE id=?", (user_id,)).fetchone()


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if current_user() is None:
            return json_error("Please log in to continue.", 401)
        return fn(*args, **kwargs)
    return wrapper


def admin_required(fn):
    @wraps(fn)
    @login_required
    def wrapper(*args, **kwargs):
        user = current_user()
        if not user or not user["is_admin"]:
            return json_error("Administrator access is required.", 403)
        return fn(*args, **kwargs)
    return wrapper


@app.get("/")
def home():
    return render_template("index.html")


# 1. USER MANAGEMENT
@app.post("/api/register")
def register():
    data = request.get_json(silent=True) or {}
    name, email, password = (str(data.get(k, "")).strip() for k in ("name", "email", "password"))
    if len(name) < 2 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return json_error("Enter a valid name and email address.")
    if len(password) < 6:
        return json_error("Password must contain at least 6 characters.")
    db = get_db()
    try:
        cur = db.execute("INSERT INTO users(name,email,password_hash) VALUES(?,?,?)",
                         (name, email.lower(), generate_password_hash(password)))
        db.commit()
    except sqlite3.IntegrityError:
        return json_error("An account with this email already exists.", 409)
    session["user_id"] = cur.lastrowid
    return jsonify({"message": "Account created", "user": dict(current_user())}), 201


@app.post("/api/login")
def login():
    data = request.get_json(silent=True) or {}
    user = get_db().execute("SELECT * FROM users WHERE email=?", (str(data.get("email", "")).strip().lower(),)).fetchone()
    if not user or not check_password_hash(user["password_hash"], str(data.get("password", ""))):
        return json_error("Incorrect email or password.", 401)
    session["user_id"] = user["id"]
    return jsonify({"message": "Logged in", "user": dict(current_user())})


@app.post("/api/logout")
def logout():
    session.clear()
    return jsonify({"message": "Logged out"})


@app.get("/api/me")
def me():
    user = current_user()
    return jsonify({"user": dict(user) if user else None})


@app.patch("/api/profile")
@login_required
def update_profile():
    data = request.get_json(silent=True) or {}
    db = get_db()
    db.execute("UPDATE users SET name=?,phone=?,address=? WHERE id=?",
               (str(data.get("name", "")).strip(), str(data.get("phone", "")).strip(),
                str(data.get("address", "")).strip(), session["user_id"]))
    db.commit()
    return jsonify({"user": dict(current_user())})


# 2. RESTAURANT MANAGEMENT
@app.get("/api/restaurants")
def list_restaurants():
    rows = get_db().execute("SELECT * FROM restaurants ORDER BY name").fetchall()
    return jsonify({"restaurants": [dict(r) for r in rows]})


@app.post("/api/restaurants")
@admin_required
def create_restaurant():
    data = request.get_json(silent=True) or {}
    if not all(str(data.get(k, "")).strip() for k in ("name", "cuisine", "address")):
        return json_error("Name, cuisine and address are required.")
    db = get_db()
    cur = db.execute("INSERT INTO restaurants(name,cuisine,address) VALUES(?,?,?)",
                     (data["name"].strip(), data["cuisine"].strip(), data["address"].strip()))
    db.commit()
    return jsonify({"restaurant_id": cur.lastrowid}), 201


# 3. MENU MANAGEMENT
@app.get("/api/menu")
def list_menu():
    rows = get_db().execute("""SELECT m.*,r.name AS restaurant_name FROM menu_items m
        JOIN restaurants r ON r.id=m.restaurant_id WHERE m.is_available=1 AND r.is_active=1
        ORDER BY m.id""").fetchall()
    return jsonify({"items": [dict(r) for r in rows]})


@app.post("/api/menu")
@admin_required
def create_menu_item():
    data = request.get_json(silent=True) or {}
    try:
        restaurant_id = int(data["restaurant_id"])
        price = float(data["price"])
        if price < 0:
            raise ValueError()
    except (KeyError, TypeError, ValueError):
        return json_error("A valid restaurant_id and non-negative price are required.")
    if not str(data.get("name", "")).strip():
        return json_error("Menu item name is required.")
    db = get_db()
    cur = db.execute("""INSERT INTO menu_items(restaurant_id,name,description,price,emoji)
        VALUES(?,?,?,?,?)""", (restaurant_id, data["name"].strip(),
        str(data.get("description", "")), price, str(data.get("emoji", "🍲"))))
    db.commit()
    return jsonify({"menu_item_id": cur.lastrowid}), 201


@app.patch("/api/restaurants/<int:restaurant_id>")
@admin_required
def edit_restaurant(restaurant_id):
    data = request.get_json(silent=True) or {}
    fields = {k: str(data.get(k, "")).strip() for k in ("name", "cuisine", "address")}
    if not all(fields.values()):
        return json_error("Name, cuisine and address are required.")
    db = get_db()
    cur = db.execute("UPDATE restaurants SET name=?,cuisine=?,address=? WHERE id=?",
                     (fields["name"], fields["cuisine"], fields["address"], restaurant_id))
    db.commit()
    return (jsonify({"message":"Restaurant updated"}) if cur.rowcount else json_error("Restaurant not found.",404))


@app.delete("/api/restaurants/<int:restaurant_id>")
@admin_required
def remove_restaurant(restaurant_id):
    db = get_db()
    cur = db.execute("UPDATE restaurants SET is_active=0 WHERE id=?", (restaurant_id,))
    db.commit()
    return (jsonify({"message":"Restaurant archived"}) if cur.rowcount else json_error("Restaurant not found.",404))


@app.patch("/api/menu/<int:item_id>")
@admin_required
def edit_menu_item(item_id):
    data = request.get_json(silent=True) or {}
    try:
        price = float(data.get("price"))
        if price < 0: raise ValueError()
    except (TypeError, ValueError):
        return json_error("Enter a valid non-negative price.")
    name = str(data.get("name", "")).strip()
    if not name: return json_error("Menu item name is required.")
    db = get_db()
    cur = db.execute("UPDATE menu_items SET name=?,description=?,price=?,emoji=? WHERE id=?",
                     (name, str(data.get("description", "")).strip(), price,
                      str(data.get("emoji", "🍲")), item_id))
    db.commit()
    return (jsonify({"message":"Menu item updated"}) if cur.rowcount else json_error("Menu item not found.",404))


@app.delete("/api/menu/<int:item_id>")
@admin_required
def remove_menu_item(item_id):
    db = get_db()
    cur = db.execute("UPDATE menu_items SET is_available=0 WHERE id=?", (item_id,))
    db.commit()
    return (jsonify({"message":"Menu item archived"}) if cur.rowcount else json_error("Menu item not found.",404))


# 4. SHOPPING CART
@app.get("/api/cart")
@login_required
def get_cart():
    rows = get_db().execute("""SELECT c.id,c.quantity,m.id AS menu_item_id,m.name,m.price,m.emoji
        FROM cart_items c JOIN menu_items m ON m.id=c.menu_item_id
        WHERE c.user_id=? ORDER BY c.id""", (session["user_id"],)).fetchall()
    return jsonify({"items": [dict(r) for r in rows]})


@app.post("/api/cart/items")
@login_required
def add_cart_item():
    data = request.get_json(silent=True) or {}
    try:
        item_id, quantity = int(data["menu_item_id"]), int(data.get("quantity", 1))
        if quantity < 1 or quantity > 50:
            raise ValueError()
    except (KeyError, TypeError, ValueError):
        return json_error("Choose a valid menu item and quantity (1–50).")
    db = get_db()
    item = db.execute("SELECT id FROM menu_items WHERE id=? AND is_available=1", (item_id,)).fetchone()
    if not item:
        return json_error("Menu item is unavailable.", 404)
    db.execute("""INSERT INTO cart_items(user_id,menu_item_id,quantity) VALUES(?,?,?)
        ON CONFLICT(user_id,menu_item_id) DO UPDATE SET quantity=MIN(quantity+excluded.quantity,50)""",
        (session["user_id"], item_id, quantity))
    db.commit()
    return jsonify({"message": "Cart updated"}), 201


@app.patch("/api/cart/items/<int:item_id>")
@login_required
def update_cart_item(item_id):
    data = request.get_json(silent=True) or {}
    try:
        quantity = int(data["quantity"])
    except (KeyError, TypeError, ValueError):
        return json_error("Quantity must be a whole number.")
    db = get_db()
    row = db.execute("SELECT id FROM cart_items WHERE id=? AND user_id=?", (item_id, session["user_id"])).fetchone()
    if not row:
        return json_error("Cart item not found.", 404)
    if quantity <= 0:
        db.execute("DELETE FROM cart_items WHERE id=?", (item_id,))
    elif quantity <= 50:
        db.execute("UPDATE cart_items SET quantity=? WHERE id=?", (quantity, item_id))
    else:
        return json_error("Maximum quantity is 50.")
    db.commit()
    return jsonify({"message": "Cart updated"})


@app.delete("/api/cart/items/<int:item_id>")
@login_required
def delete_cart_item(item_id):
    db = get_db()
    db.execute("DELETE FROM cart_items WHERE id=? AND user_id=?", (item_id, session["user_id"]))
    db.commit()
    return jsonify({"message": "Cart item removed"})


# 5. ORDER MANAGEMENT + 6. SIMULATED PAYMENT + 8. DELIVERY MANAGEMENT
@app.post("/api/checkout")
@login_required
def checkout():
    data = request.get_json(silent=True) or {}
    method = str(data.get("payment_method", "UPI (simulated)"))
    allowed_methods = {"UPI (simulated)", "Card (simulated)", "Cash on delivery"}
    if method not in allowed_methods:
        return json_error("Choose a supported simulated payment method.")
    db = get_db()
    cart = db.execute("""SELECT c.menu_item_id,c.quantity,m.name,m.price FROM cart_items c
        JOIN menu_items m ON m.id=c.menu_item_id WHERE c.user_id=? AND m.is_available=1""",
        (session["user_id"],)).fetchall()
    if not cart:
        return json_error("Your cart is empty.")
    total = round(sum(row["price"] * row["quantity"] for row in cart), 2)
    try:
        db.execute("BEGIN")
        cur = db.execute("INSERT INTO orders(user_id,total,status) VALUES(?,?,?)",
                         (session["user_id"], total, "placed"))
        order_id = cur.lastrowid
        db.executemany("""INSERT INTO order_items(order_id,menu_item_id,item_name,unit_price,quantity)
            VALUES(?,?,?,?,?)""", [(order_id, r["menu_item_id"], r["name"], r["price"], r["quantity"]) for r in cart])
        payment_status = "pending" if method == "Cash on delivery" else "successful"
        db.execute("INSERT INTO payments(order_id,method,amount,status) VALUES(?,?,?,?)",
                   (order_id, method, total, payment_status))
        db.execute("INSERT INTO deliveries(order_id,status) VALUES(?,?)", (order_id, "pending"))
        db.execute("DELETE FROM cart_items WHERE user_id=?", (session["user_id"],))
        db.commit()
    except Exception:
        db.rollback()
        raise
    return jsonify({"message": "Order placed", "order": {"id": order_id, "total": total,
        "status": "placed", "payment_status": payment_status}}), 201


# 7. ORDER TRACKING
@app.get("/api/orders")
@login_required
def list_orders():
    db = get_db()
    orders = db.execute("""SELECT o.*,p.status AS payment_status,d.status AS delivery_status
        FROM orders o LEFT JOIN payments p ON p.order_id=o.id
        LEFT JOIN deliveries d ON d.order_id=o.id
        WHERE o.user_id=? ORDER BY o.id DESC""", (session["user_id"],)).fetchall()
    result = []
    for order in orders:
        item_rows = db.execute("SELECT item_name AS name,unit_price AS price,quantity FROM order_items WHERE order_id=?",
                               (order["id"],)).fetchall()
        item = dict(order)
        item["items"] = [dict(x) for x in item_rows]
        result.append(item)
    return jsonify({"orders": result})


@app.get("/api/orders/<int:order_id>")
@login_required
def get_order(order_id):
    order = get_db().execute("""SELECT o.*,p.status AS payment_status,d.status AS delivery_status,
        d.delivery_person,d.phone AS delivery_phone FROM orders o
        LEFT JOIN payments p ON p.order_id=o.id LEFT JOIN deliveries d ON d.order_id=o.id
        WHERE o.id=? AND o.user_id=?""", (order_id, session["user_id"])).fetchone()
    if not order:
        return json_error("Order not found.", 404)
    data = dict(order)
    data["items"] = [dict(x) for x in get_db().execute(
        "SELECT item_name AS name,unit_price AS price,quantity FROM order_items WHERE order_id=?", (order_id,)).fetchall()]
    return jsonify({"order": data})


@app.get("/api/admin/orders")
@admin_required
def admin_orders():
    rows = get_db().execute("""SELECT o.*,u.name AS customer_name,u.phone AS customer_phone,
        p.method AS payment_method,p.status AS payment_status,d.id AS delivery_id,
        d.delivery_person,d.phone AS delivery_phone,d.status AS delivery_status
        FROM orders o JOIN users u ON u.id=o.user_id
        LEFT JOIN payments p ON p.order_id=o.id LEFT JOIN deliveries d ON d.order_id=o.id
        ORDER BY o.id DESC""").fetchall()
    return jsonify({"orders":[dict(r) for r in rows]})


@app.patch("/api/admin/orders/<int:order_id>/status")
@admin_required
def admin_update_order_status(order_id):
    data=request.get_json(silent=True) or {}
    status=str(data.get("status","")).lower()
    allowed={"placed","confirmed","preparing","out_for_delivery","delivered","cancelled"}
    if status not in allowed: return json_error("Invalid order status.")
    db=get_db()
    cur=db.execute("UPDATE orders SET status=? WHERE id=?",(status,order_id))
    if not cur.rowcount: return json_error("Order not found.",404)
    db.commit()
    return jsonify({"message":"Order status updated"})


@app.get("/api/deliveries")
@login_required
def list_deliveries():
    rows = get_db().execute("""SELECT d.*,o.user_id FROM deliveries d JOIN orders o ON o.id=d.order_id
        WHERE o.user_id=? ORDER BY d.id DESC""", (session["user_id"],)).fetchall()
    return jsonify({"deliveries": [dict(r) for r in rows]})


@app.get("/api/admin/deliveries")
@admin_required
def admin_deliveries():
    rows=get_db().execute("""SELECT d.*,o.id AS order_id,u.name AS customer_name,u.address AS customer_address
        FROM deliveries d JOIN orders o ON o.id=d.order_id JOIN users u ON u.id=o.user_id
        ORDER BY d.id DESC""").fetchall()
    return jsonify({"deliveries":[dict(r) for r in rows]})


@app.patch("/api/admin/deliveries/<int:delivery_id>")
@admin_required
def update_delivery(delivery_id):
    data=request.get_json(silent=True) or {}
    status=str(data.get("status","")).lower()
    allowed={"pending","assigned","picked_up","delivered"}
    if status not in allowed: return json_error("Invalid delivery status.")
    db=get_db()
    cur=db.execute("""UPDATE deliveries SET delivery_person=?,phone=?,status=?,updated_at=CURRENT_TIMESTAMP
        WHERE id=?""",(str(data.get("delivery_person","")).strip(),str(data.get("phone","")).strip(),status,delivery_id))
    if not cur.rowcount: return json_error("Delivery not found.",404)
    db.commit()
    return jsonify({"message":"Delivery updated"})


@app.errorhandler(404)
def not_found(_error):
    if request.path.startswith("/api/"):
        return json_error("API endpoint not found.", 404)
    return "Page not found", 404


@app.errorhandler(500)
def server_error(_error):
    if request.path.startswith("/api/"):
        return json_error("An internal server error occurred.", 500)
    return "An internal server error occurred.", 500


with app.app_context():
    init_db()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5000)), debug=os.environ.get("FLASK_DEBUG") == "1")
