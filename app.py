from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import mysql.connector
import os
import uuid
from datetime import datetime

app = Flask(__name__)
app.secret_key = "ecom_secret_2026"

# ─────────────────────────────────────────
#  CONFIG
# ─────────────────────────────────────────
DB_CONFIG = {
    "host":     "localhost",
    "user":     "root",
    "password": "root",      # ← change to your password
    "database": "ecom2_db"
}

UPLOAD_FOLDER = os.path.join("static", "images")
ALLOWED_EXT   = {"png", "jpg", "jpeg", "webp"}
app.config["UPLOAD_FOLDER"]      = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # 10 MB

CATEGORIES = [
    "Mobiles", "Laptops", "Tablets", "TVs", "AC",
    "Refrigerators", "Home Appliances", "Accessories",
    "Speakers", "Mens Watches", "Bags", "Shoes"
]


# ─────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────

def get_db():
    return mysql.connector.connect(**DB_CONFIG)


def ok_ext(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT


def gen_product_id():
    """Generate unique product ID: PRD-YYYYMMDD-XXXXX"""
    date_str = datetime.now().strftime("%Y%m%d")
    rand     = uuid.uuid4().hex[:5].upper()
    return f"PRD-{date_str}-{rand}"


def gen_order_id():
    """Generate unique order ID: ORD-YYYYMMDD-XXXXX"""
    date_str = datetime.now().strftime("%Y%m%d")
    rand     = uuid.uuid4().hex[:5].upper()
    return f"ORD-{date_str}-{rand}"


def save_images(product_id, files, first_is_primary=False):
    """Save uploaded images to disk, insert rows into product_images."""
    conn  = get_db()
    cur   = conn.cursor()
    first = first_is_primary
    saved = 0
    for f in files:
        if not (f and f.filename and ok_ext(f.filename)):
            continue
        ext    = f.filename.rsplit(".", 1)[1].lower()
        fname  = uuid.uuid4().hex + "." + ext
        folder = os.path.join(UPLOAD_FOLDER, product_id)
        os.makedirs(folder, exist_ok=True)
        f.save(os.path.join(folder, fname))
        url = f"/static/images/{product_id}/{fname}"
        cur.execute(
            "INSERT INTO product_images (product_id, img_url, is_primary) VALUES (%s,%s,%s)",
            (product_id, url, 1 if first else 0)
        )
        saved += 1
        first = False
    conn.commit()
    cur.close()
    conn.close()
    return saved


def primary_image(product_id):
    conn = get_db()
    cur  = conn.cursor(dictionary=True)
    cur.execute(
        "SELECT img_url FROM product_images "
        "WHERE product_id=%s ORDER BY is_primary DESC LIMIT 1",
        (product_id,)
    )
    row = cur.fetchone()
    cur.close(); conn.close()
    return row["img_url"] if row else "/static/images/placeholder.png"


def all_images(product_id):
    conn = get_db()
    cur  = conn.cursor(dictionary=True)
    cur.execute(
        "SELECT * FROM product_images WHERE product_id=%s ORDER BY is_primary DESC, id ASC",
        (product_id,)
    )
    rows = cur.fetchall()
    cur.close(); conn.close()
    return rows


def cart_count(username):
    conn = get_db()
    cur  = conn.cursor(dictionary=True)
    cur.execute(
        "SELECT COALESCE(SUM(quantity),0) AS n FROM cart WHERE username=%s",
        (username,)
    )
    n = int(cur.fetchone()["n"])
    cur.close(); conn.close()
    return n


def db_categories():
    conn = get_db()
    cur  = conn.cursor(dictionary=True)
    cur.execute("SELECT DISTINCT category FROM products ORDER BY category")
    cats = [r["category"] for r in cur.fetchall()]
    cur.close(); conn.close()
    return cats


def all_product_categories():
    cats = list(CATEGORIES)
    for cat in db_categories():
        if cat and cat not in cats:
            cats.append(cat)
    return cats


def form_category():
    category = request.form.get("category", "").strip()
    if category == "__new__":
        category = request.form.get("new_category", "").strip()
    return category


def discount_pct(price, original):
    """Return integer discount percentage or None."""
    if original and original > price:
        return int(round((original - price) / original * 100))
    return None


# ─────────────────────────────────────────
#  HOME
# ─────────────────────────────────────────

@app.route("/")
def home():
    return render_template("index.html")


# ─────────────────────────────────────────
#  ADMIN — AUTH
# ─────────────────────────────────────────

@app.route("/admin")
def admin_page():
    if "admin" in session:
        return redirect(url_for("admin_dashboard"))
    return render_template("admin_login.html")


@app.route("/admin_login", methods=["POST"])
def admin_login():
    name = request.form["admin_name"].strip()
    pwd  = request.form["admin_password"].strip()
    conn = get_db()
    cur  = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM admins WHERE username=%s AND password=%s", (name, pwd))
    admin = cur.fetchone()
    cur.close(); conn.close()
    if admin:
        session["admin"] = admin["username"]
        flash(f"Welcome back, {admin['username']}!", "success")
        return redirect(url_for("admin_dashboard"))
    flash("Incorrect username or password.", "error")
    return redirect(url_for("admin_page"))


@app.route("/admin_logout", methods=["POST"])
def admin_logout():
    session.pop("admin", None)
    return redirect(url_for("admin_page"))


# ─────────────────────────────────────────
#  ADMIN — DASHBOARD
# ─────────────────────────────────────────

@app.route("/admin_dashboard")
def admin_dashboard():
    if "admin" not in session:
        return redirect(url_for("admin_page"))

    search   = request.args.get("search",   "").strip()
    category = request.args.get("category", "").strip()

    conn = get_db()
    cur  = conn.cursor(dictionary=True)

    q, p = "SELECT * FROM products WHERE 1=1", []
    if search:
        q += " AND (product_name LIKE %s OR brand LIKE %s OR product_id LIKE %s)"
        p += [f"%{search}%", f"%{search}%", f"%{search}%"]
    if category:
        q += " AND category=%s"; p.append(category)
    q += " ORDER BY created_at DESC"

    cur.execute(q, p)
    products = cur.fetchall()
    for prod in products:
        prod["img"]      = primary_image(prod["product_id"])
        prod["discount"] = discount_pct(prod["price"], prod.get("original_price"))

    cur.execute("SELECT DISTINCT category FROM products ORDER BY category")
    cats = [r["category"] for r in cur.fetchall()]

    cur.execute("SELECT COUNT(*) AS n FROM products"); t_prod  = cur.fetchone()["n"]
    cur.execute("SELECT COUNT(*) AS n FROM users");    t_users = cur.fetchone()["n"]
    cur.execute("SELECT COALESCE(SUM(quantity),0) AS n FROM cart"); t_cart = int(cur.fetchone()["n"])
    cur.execute("SELECT COUNT(*) AS n FROM orders");   t_orders = cur.fetchone()["n"]

    cur.close(); conn.close()

    return render_template(
        "admin_dashboard.html",
        products=products, categories=cats, all_categories=all_product_categories(),
        search=search, selected_category=category,
        admin_name=session["admin"],
        t_prod=t_prod, t_users=t_users, t_cart=t_cart, t_orders=t_orders,
    )


# ─────────────────────────────────────────
#  ADMIN — ADD PRODUCT  (auto product ID)
# ─────────────────────────────────────────

@app.route("/admin/add_product", methods=["POST"])
def add_product():
    if "admin" not in session:
        return redirect(url_for("admin_page"))

    category = form_category()
    if not category:
        flash("Please select or enter a category.", "error")
        return redirect(url_for("admin_dashboard"))

    # Auto-generate a unique product_id — retry on collision
    for _ in range(5):
        pid = gen_product_id()
        conn = get_db()
        cur  = conn.cursor()
        try:
            cur.execute(
                "INSERT INTO products "
                "(product_id,product_name,price,original_price,category,brand,description,stock,rating) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",
                (
                    pid,
                    request.form["product_name"].strip(),
                    float(request.form["price"]),
                    float(request.form["original_price"]) if request.form.get("original_price") else None,
                    category,
                    request.form.get("brand", "").strip() or None,
                    request.form.get("description", "").strip(),
                    int(request.form.get("stock", 0)),
                    float(request.form.get("rating", 4.0)),
                )
            )
            conn.commit()
            cur.close(); conn.close()
            break
        except mysql.connector.IntegrityError:
            cur.close(); conn.close()
            continue
    else:
        flash("Could not generate unique Product ID. Try again.", "error")
        return redirect(url_for("admin_dashboard"))

    save_images(pid, request.files.getlist("images"), first_is_primary=True)
    flash(f'Product added! ID: {pid}', "success")
    return redirect(url_for("admin_dashboard"))


# ─────────────────────────────────────────
#  ADMIN — EDIT PRODUCT
# ─────────────────────────────────────────

@app.route("/admin/edit_product/<pid>", methods=["GET", "POST"])
def edit_product(pid):
    if "admin" not in session:
        return redirect(url_for("admin_page"))

    conn = get_db()
    cur  = conn.cursor(dictionary=True)

    if request.method == "POST":
        category = form_category()
        if not category:
            flash("Please select or enter a category.", "error")
            cur.close(); conn.close()
            return redirect(url_for("edit_product", pid=pid))

        cur.execute(
            "UPDATE products SET product_name=%s, price=%s, original_price=%s, "
            "category=%s, brand=%s, description=%s, stock=%s, rating=%s WHERE product_id=%s",
            (
                request.form["product_name"].strip(),
                float(request.form["price"]),
                float(request.form["original_price"]) if request.form.get("original_price") else None,
                category,
                request.form.get("brand", "").strip() or None,
                request.form.get("description", "").strip(),
                int(request.form.get("stock", 0)),
                float(request.form.get("rating", 4.0)),
                pid,
            )
        )
        conn.commit()

        cur.execute("SELECT COUNT(*) AS n FROM product_images WHERE product_id=%s", (pid,))
        existing = cur.fetchone()["n"]
        cur.close(); conn.close()

        saved = save_images(pid, request.files.getlist("images"), first_is_primary=(existing == 0))
        msg = "Product updated successfully!"
        if saved:
            msg += f" {saved} image{'s' if saved != 1 else ''} uploaded."
        flash(msg, "success")
        return redirect(url_for("edit_product", pid=pid))

    cur.execute("SELECT * FROM products WHERE product_id=%s", (pid,))
    product = cur.fetchone()
    cur.close(); conn.close()

    if not product:
        flash("Product not found.", "error")
        return redirect(url_for("admin_dashboard"))

    imgs = all_images(pid)
    return render_template(
        "admin_edit_product.html",
        product=product, imgs=imgs, all_categories=all_product_categories(),
    )


@app.route("/admin/upload_product_images/<pid>", methods=["POST"])
def upload_product_images(pid):
    if "admin" not in session:
        return redirect(url_for("admin_page"))

    conn = get_db()
    cur  = conn.cursor(dictionary=True)
    cur.execute("SELECT product_id FROM products WHERE product_id=%s", (pid,))
    product = cur.fetchone()
    if not product:
        cur.close(); conn.close()
        flash("Product not found.", "error")
        return redirect(url_for("admin_dashboard"))

    cur.execute("SELECT COUNT(*) AS n FROM product_images WHERE product_id=%s", (pid,))
    existing = cur.fetchone()["n"]
    cur.close(); conn.close()

    saved = save_images(pid, request.files.getlist("images"), first_is_primary=(existing == 0))
    if saved:
        flash(f"{saved} image{'s' if saved != 1 else ''} uploaded.", "success")
    else:
        flash("Please choose at least one valid image file.", "error")
    return redirect(url_for("edit_product", pid=pid))


# ─────────────────────────────────────────
#  ADMIN — DELETE IMAGE
# ─────────────────────────────────────────

@app.route("/admin/delete_image/<int:img_id>", methods=["POST"])
def delete_image(img_id):
    if "admin" not in session:
        return redirect(url_for("admin_page"))
    conn = get_db()
    cur  = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM product_images WHERE id=%s", (img_id,))
    img = cur.fetchone()
    if not img:
        cur.close(); conn.close()
        return redirect(url_for("admin_dashboard"))
    pid = img["product_id"]
    path = img["img_url"].lstrip("/")
    if os.path.exists(path):
        os.remove(path)
    cur.execute("DELETE FROM product_images WHERE id=%s", (img_id,))
    conn.commit()
    if img["is_primary"]:
        cur.execute("SELECT id FROM product_images WHERE product_id=%s ORDER BY id LIMIT 1", (pid,))
        nxt = cur.fetchone()
        if nxt:
            cur.execute("UPDATE product_images SET is_primary=1 WHERE id=%s", (nxt["id"],))
            conn.commit()
    cur.close(); conn.close()
    flash("Image deleted.", "success")
    return redirect(url_for("edit_product", pid=pid))


# ─────────────────────────────────────────
#  ADMIN — SET PRIMARY IMAGE
# ─────────────────────────────────────────

@app.route("/admin/set_primary/<int:img_id>/<pid>", methods=["POST"])
def set_primary(img_id, pid):
    if "admin" not in session:
        return redirect(url_for("admin_page"))
    conn = get_db()
    cur  = conn.cursor()
    cur.execute("UPDATE product_images SET is_primary=0 WHERE product_id=%s", (pid,))
    cur.execute("UPDATE product_images SET is_primary=1 WHERE id=%s", (img_id,))
    conn.commit()
    cur.close(); conn.close()
    flash("Primary image updated.", "success")
    return redirect(url_for("edit_product", pid=pid))


# ─────────────────────────────────────────
#  ADMIN — DELETE PRODUCT
# ─────────────────────────────────────────

@app.route("/admin/delete_product/<pid>", methods=["POST"])
def delete_product(pid):
    if "admin" not in session:
        return redirect(url_for("admin_page"))
    conn = get_db()
    cur  = conn.cursor(dictionary=True)
    cur.execute("SELECT img_url FROM product_images WHERE product_id=%s", (pid,))
    for row in cur.fetchall():
        path = row["img_url"].lstrip("/")
        if os.path.exists(path):
            os.remove(path)
    cur.execute("DELETE FROM products WHERE product_id=%s", (pid,))
    conn.commit()
    cur.close(); conn.close()
    flash("Product deleted.", "success")
    return redirect(url_for("admin_dashboard"))


# ─────────────────────────────────────────
#  USER — AUTH
# ─────────────────────────────────────────

@app.route("/login")
def login_page():
    if "user" in session:
        return redirect(url_for("user_dashboard"))
    return render_template("user_login.html")


@app.route("/user_login", methods=["POST"])
def user_login():
    uname = request.form["user_name"].strip()
    pwd   = request.form["user_password"].strip()
    conn  = get_db()
    cur   = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM users WHERE username=%s AND password=%s", (uname, pwd))
    user = cur.fetchone()
    cur.close(); conn.close()
    if user:
        session["user"]         = user["username"]
        session["profile_name"] = user["profile_name"]
        return redirect(url_for("user_dashboard"))
    flash("Invalid username or password.", "error")
    return redirect(url_for("login_page"))


@app.route("/register")
def register_page():
    return render_template("user_register.html")


@app.route("/register_user", methods=["POST"])
def register_user():
    uname = request.form["u_n"].strip()
    pwd   = request.form["pn"].strip()
    pname = request.form["pf_n"].strip()
    email = request.form["eml"].strip()
    conn  = get_db()
    cur   = conn.cursor()
    ok    = False
    try:
        cur.execute(
            "INSERT INTO users (username,password,profile_name,email) VALUES(%s,%s,%s,%s)",
            (uname, pwd, pname, email)
        )
        conn.commit()
        ok = True
        flash("Account created! Please log in.", "success")
    except mysql.connector.IntegrityError:
        flash("Username or email already exists.", "error")
    finally:
        cur.close(); conn.close()
    return redirect(url_for("login_page") if ok else url_for("register_page"))


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("home"))


# ─────────────────────────────────────────
#  USER — DASHBOARD
# ─────────────────────────────────────────

@app.route("/user_dashboard")
def user_dashboard():
    if "user" not in session:
        return redirect(url_for("login_page"))

    search   = request.args.get("search",   "").strip()
    category = request.args.get("category", "").strip()
    sort     = request.args.get("sort",     "newest").strip()

    conn = get_db()
    cur  = conn.cursor(dictionary=True)

    q, p = "SELECT * FROM products WHERE 1=1", []
    if search:
        q += " AND (product_name LIKE %s OR brand LIKE %s OR description LIKE %s)"
        p += [f"%{search}%", f"%{search}%", f"%{search}%"]
    if category:
        q += " AND category=%s"; p.append(category)

    sort_map = {
        "newest":    "created_at DESC",
        "price_asc": "price ASC",
        "price_desc":"price DESC",
        "rating":    "rating DESC",
    }
    q += f" ORDER BY {sort_map.get(sort, 'created_at DESC')}"

    cur.execute(q, p)
    products = cur.fetchall()
    for prod in products:
        prod["img"]      = primary_image(prod["product_id"])
        prod["discount"] = discount_pct(prod["price"], prod.get("original_price"))

    cur.execute("SELECT DISTINCT category FROM products ORDER BY category")
    cats = [r["category"] for r in cur.fetchall()]
    cur.close(); conn.close()

    return render_template(
        "user_dashboard.html",
        products=products,
        cart_count=cart_count(session["user"]),
        profile_name=session.get("profile_name", session["user"]),
        search=search, selected_category=category,
        categories=cats, sort=sort,
    )


# ─────────────────────────────────────────
#  PRODUCT PAGE
# ─────────────────────────────────────────

@app.route("/product/<pid>")
def product_page(pid):
    if "user" not in session:
        return redirect(url_for("login_page"))
    conn = get_db()
    cur  = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM products WHERE product_id=%s", (pid,))
    product = cur.fetchone()
    cur.execute("SELECT DISTINCT category FROM products ORDER BY category")
    cats = [r["category"] for r in cur.fetchall()]
    # Related products
    if product:
        cur.execute(
            "SELECT * FROM products WHERE category=%s AND product_id!=%s ORDER BY rating DESC LIMIT 4",
            (product["category"], pid)
        )
        related = cur.fetchall()
        for r in related:
            r["img"]      = primary_image(r["product_id"])
            r["discount"] = discount_pct(r["price"], r.get("original_price"))
    else:
        related = []
    cur.close(); conn.close()

    if not product:
        flash("Product not found.", "error")
        return redirect(url_for("user_dashboard"))

    product["imgs"]     = all_images(pid)
    product["img"]      = primary_image(pid)
    product["discount"] = discount_pct(product["price"], product.get("original_price"))

    return render_template(
        "product.html",
        product=product, related=related,
        cart_count=cart_count(session["user"]),
        profile_name=session.get("profile_name", session["user"]),
        categories=cats,
    )


# ─────────────────────────────────────────
#  CART
# ─────────────────────────────────────────

@app.route("/cart")
def cart():
    if "user" not in session:
        return redirect(url_for("login_page"))
    conn = get_db()
    cur  = conn.cursor(dictionary=True)
    cur.execute(
        """SELECT c.product_id, c.quantity,
                  p.product_name, p.price, p.category, p.stock
           FROM cart c JOIN products p ON c.product_id=p.product_id
           WHERE c.username=%s""",
        (session["user"],)
    )
    items = cur.fetchall()
    cur.execute("SELECT DISTINCT category FROM products ORDER BY category")
    cats = [r["category"] for r in cur.fetchall()]
    cur.close(); conn.close()

    for item in items:
        item["img"]      = primary_image(item["product_id"])
        item["subtotal"] = float(item["price"]) * item["quantity"]
    total    = sum(i["subtotal"] for i in items)
    savings  = sum(0 for i in items)   # extend for discount logic

    return render_template(
        "cart.html",
        items=items, total=total,
        cart_count=cart_count(session["user"]),
        profile_name=session.get("profile_name", session["user"]),
        categories=cats,
    )


@app.route("/add_to_cart/<pid>", methods=["POST"])
def add_to_cart(pid):
    if "user" not in session:
        return redirect(url_for("login_page"))
    # Check stock
    conn = get_db()
    cur  = conn.cursor(dictionary=True)
    cur.execute("SELECT stock FROM products WHERE product_id=%s", (pid,))
    prod = cur.fetchone()
    if not prod or prod["stock"] == 0:
        cur.close(); conn.close()
        flash("Sorry, this product is out of stock.", "error")
        return redirect(request.form.get("next") or url_for("user_dashboard"))
    cur.execute("SELECT quantity FROM cart WHERE username=%s AND product_id=%s", (session["user"], pid))
    existing = cur.fetchone()
    if existing:
        cur.execute("UPDATE cart SET quantity=quantity+1 WHERE username=%s AND product_id=%s", (session["user"], pid))
    else:
        cur.execute("INSERT INTO cart (username,product_id,quantity) VALUES(%s,%s,1)", (session["user"], pid))
    conn.commit()
    cur.close(); conn.close()
    flash("Added to cart!", "success")
    return redirect(request.form.get("next") or url_for("user_dashboard"))


@app.route("/update_cart/<pid>", methods=["POST"])
def update_cart(pid):
    if "user" not in session:
        return redirect(url_for("login_page"))
    qty  = int(request.form.get("quantity", 1))
    conn = get_db()
    cur  = conn.cursor()
    if qty <= 0:
        cur.execute("DELETE FROM cart WHERE username=%s AND product_id=%s", (session["user"], pid))
    else:
        cur.execute("UPDATE cart SET quantity=%s WHERE username=%s AND product_id=%s", (qty, session["user"], pid))
    conn.commit()
    cur.close(); conn.close()
    return redirect(url_for("cart"))


@app.route("/remove_from_cart/<pid>", methods=["POST"])
def remove_from_cart(pid):
    if "user" not in session:
        return redirect(url_for("login_page"))
    conn = get_db()
    cur  = conn.cursor()
    cur.execute("DELETE FROM cart WHERE username=%s AND product_id=%s", (session["user"], pid))
    conn.commit()
    cur.close(); conn.close()
    return redirect(url_for("cart"))


# ─────────────────────────────────────────
#  CHECKOUT / PLACE ORDER
# ─────────────────────────────────────────

@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    if "user" not in session:
        return redirect(url_for("login_page"))

    conn = get_db()
    cur  = conn.cursor(dictionary=True)
    cur.execute(
        """SELECT c.product_id, c.quantity, p.product_name, p.price, p.stock
           FROM cart c JOIN products p ON c.product_id=p.product_id
           WHERE c.username=%s""",
        (session["user"],)
    )
    items = cur.fetchall()
    if not items:
        cur.close(); conn.close()
        flash("Your cart is empty.", "error")
        return redirect(url_for("cart"))

    for item in items:
        item["subtotal"] = float(item["price"]) * item["quantity"]
    total = sum(i["subtotal"] for i in items)

    if request.method == "POST":
        order_id = gen_order_id()
        try:
            cur.execute(
                "INSERT INTO orders (order_id,username,total) VALUES(%s,%s,%s)",
                (order_id, session["user"], total)
            )
            for item in items:
                cur.execute(
                    "INSERT INTO order_items (order_id,product_id,quantity,price) VALUES(%s,%s,%s,%s)",
                    (order_id, item["product_id"], item["quantity"], item["price"])
                )
                cur.execute(
                    "UPDATE products SET stock=stock-%s WHERE product_id=%s",
                    (item["quantity"], item["product_id"])
                )
            cur.execute("DELETE FROM cart WHERE username=%s", (session["user"],))
            conn.commit()
            cur.close(); conn.close()
            flash(f"Order placed! Order ID: {order_id}", "success")
            return redirect(url_for("user_dashboard"))
        except Exception as e:
            conn.rollback()
            cur.close(); conn.close()
            flash("Order failed. Please try again.", "error")
            return redirect(url_for("cart"))

    cur.close(); conn.close()
    return render_template(
        "checkout.html",
        items=items, total=total,
        profile_name=session.get("profile_name", session["user"]),
        cart_count=cart_count(session["user"]),
    )


if __name__ == "__main__":
    app.run(debug=True)
