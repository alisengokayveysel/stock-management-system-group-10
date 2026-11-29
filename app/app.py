import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session
import psycopg2
from psycopg2.extras import RealDictCursor
from werkzeug.security import check_password_hash

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-key")


def get_db_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "postgres"),
        port=int(os.getenv("DB_PORT", "5432")),
        dbname=os.getenv("DB_NAME", "stock_db"),
        user=os.getenv("DB_USER", "stock_user"),
        password=os.getenv("DB_PASSWORD", "stock_password"),
        cursor_factory=RealDictCursor,
    )


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in first.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)

    return decorated_function


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("role") != "admin":
            flash("Access denied: Only admin users can perform this action.", "danger")
            return redirect(url_for("products"))
        return f(*args, **kwargs)

    return decorated_function


@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("products"))
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        conn = get_db_connection()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT user_id, username, password_hash, role, full_name FROM users WHERE username = %s",
                    (username,),
                )
                user = cur.fetchone()
        finally:
            conn.close()

        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["user_id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            session["full_name"] = user["full_name"]
            flash(f"Welcome, {user['full_name']} ({user['role']}).", "success")
            return redirect(url_for("products"))

        flash("Invalid username or password.", "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


@app.route("/products")
@login_required
def products():
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT
                    p.product_id,
                    p.sku,
                    p.product_name,
                    c.category_name,
                    s.company_name AS supplier_name,
                    p.stock_quantity,
                    p.unit_price
                FROM products p
                JOIN categories c ON p.category_id = c.category_id
                JOIN suppliers s ON p.supplier_id = s.supplier_id
                ORDER BY p.product_id ASC
                """
            )
            product_list = cur.fetchall()

            cur.execute(
                """
                SELECT
                    m.movement_id,
                    p.product_name,
                    u.username,
                    m.movement_type,
                    m.quantity,
                    m.movement_date
                FROM stock_movements m
                JOIN products p ON m.product_id = p.product_id
                JOIN users u ON m.user_id = u.user_id
                ORDER BY m.movement_date DESC, m.movement_id DESC
                LIMIT 10
                """
            )
            movements = cur.fetchall()
    finally:
        conn.close()

    return render_template("products.html", products=product_list, movements=movements)


@app.route("/products/new", methods=["GET", "POST"])
@login_required
@admin_required
def add_product():
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT category_id, category_name FROM categories ORDER BY category_name")
            categories = cur.fetchall()
            cur.execute("SELECT supplier_id, company_name FROM suppliers ORDER BY company_name")
            suppliers = cur.fetchall()

            if request.method == "POST":
                sku = request.form.get("sku", "").strip()
                product_name = request.form.get("product_name", "").strip()
                category_id = int(request.form.get("category_id"))
                supplier_id = int(request.form.get("supplier_id"))
                stock_quantity = int(request.form.get("stock_quantity", "0"))
                unit_price = float(request.form.get("unit_price", "0"))

                cur.execute(
                    """
                    INSERT INTO products (sku, product_name, category_id, supplier_id, stock_quantity, unit_price)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    (sku, product_name, category_id, supplier_id, stock_quantity, unit_price),
                )
                conn.commit()
                flash("Product added successfully.", "success")
                return redirect(url_for("products"))
    except Exception as e:
        conn.rollback()
        flash(f"Error adding product: {e}", "danger")
    finally:
        conn.close()

    return render_template(
        "product_form.html",
        mode="create",
        product=None,
        categories=categories,
        suppliers=suppliers,
    )


@app.route("/products/<int:product_id>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def edit_product(product_id):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM products WHERE product_id = %s", (product_id,))
            product = cur.fetchone()
            if not product:
                flash("Product not found.", "warning")
                return redirect(url_for("products"))

            cur.execute("SELECT category_id, category_name FROM categories ORDER BY category_name")
            categories = cur.fetchall()
            cur.execute("SELECT supplier_id, company_name FROM suppliers ORDER BY company_name")
            suppliers = cur.fetchall()

            if request.method == "POST":
                sku = request.form.get("sku", "").strip()
                product_name = request.form.get("product_name", "").strip()
                category_id = int(request.form.get("category_id"))
                supplier_id = int(request.form.get("supplier_id"))
                stock_quantity = int(request.form.get("stock_quantity", "0"))
                unit_price = float(request.form.get("unit_price", "0"))

                cur.execute(
                    """
                    UPDATE products
                    SET sku = %s,
                        product_name = %s,
                        category_id = %s,
                        supplier_id = %s,
                        stock_quantity = %s,
                        unit_price = %s
                    WHERE product_id = %s
                    """,
                    (sku, product_name, category_id, supplier_id, stock_quantity, unit_price, product_id),
                )
                conn.commit()
                flash("Product updated successfully.", "success")
                return redirect(url_for("products"))
    except Exception as e:
        conn.rollback()
        flash(f"Error updating product: {e}", "danger")
    finally:
        conn.close()

    return render_template(
        "product_form.html",
        mode="edit",
        product=product,
        categories=categories,
        suppliers=suppliers,
    )


@app.route("/products/<int:product_id>/delete", methods=["POST"])
@login_required
@admin_required
def delete_product(product_id):
    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM products WHERE product_id = %s", (product_id,))
            conn.commit()
            flash("Product deleted successfully.", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Error deleting product: {e}", "danger")
    finally:
        conn.close()

    return redirect(url_for("products"))


@app.route("/movements/add", methods=["POST"])
@login_required
def add_movement():
    product_id = int(request.form.get("product_id"))
    movement_type = request.form.get("movement_type")
    quantity = int(request.form.get("quantity", "0"))

    if quantity <= 0 or movement_type not in ("IN", "OUT"):
        flash("Invalid stock movement data.", "danger")
        return redirect(url_for("products"))

    conn = get_db_connection()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT stock_quantity FROM products WHERE product_id = %s", (product_id,))
            prod = cur.fetchone()
            if not prod:
                flash("Product not found.", "warning")
                return redirect(url_for("products"))

            if movement_type == "OUT" and prod["stock_quantity"] < quantity:
                flash("Insufficient stock quantity for OUT movement.", "danger")
                return redirect(url_for("products"))

            delta = quantity if movement_type == "IN" else -quantity
            cur.execute(
                "UPDATE products SET stock_quantity = stock_quantity + %s WHERE product_id = %s",
                (delta, product_id),
            )
            cur.execute(
                """
                INSERT INTO stock_movements (product_id, user_id, movement_type, quantity)
                VALUES (%s, %s, %s, %s)
                """,
                (product_id, session["user_id"], movement_type, quantity),
            )
            conn.commit()
            flash("Stock movement recorded.", "success")
    except Exception as e:
        conn.rollback()
        flash(f"Error recording movement: {e}", "danger")
    finally:
        conn.close()

    return redirect(url_for("products"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)