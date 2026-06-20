from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from flask_mysqldb import MySQL
from datetime import datetime
import hashlib

app = Flask(__name__)

# Secret key is required for sessions (login state) to work.
# In a real deployment, set this to a long random string and keep it secret.
app.secret_key = "change-this-to-a-random-secret-key"

# ----------------------------
# MySQL connection settings
# Update these to match your MAMP / MySQL setup
# ----------------------------
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'ATECH'
app.config['MYSQL_PASSWORD'] = '#Ash0102'      # MAMP's default MySQL password is often 'root'
app.config['MYSQL_PORT'] = 8889            # MAMP's default MySQL port (XAMPP usually uses 3306)
app.config['MYSQL_DB'] = 'netbill_isp'
app.config['MYSQL_CURSORCLASS'] = 'DictCursor'  # lets us access columns by name, e.g. row['full_name']

mysql = MySQL(app)


# ----------------------------
# Helper: simple password hashing
# ----------------------------
def hash_password(plain_text_password):
    """Turns a plain password into a hashed string so we never store real passwords."""
    return hashlib.sha256(plain_text_password.encode()).hexdigest()


# ----------------------------
# Helper: require login before accessing a page
# ----------------------------
def login_required(func):
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper


# ----------------------------
# LOGIN
# ----------------------------
@app.route("/", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cur.fetchone()
        cur.close()

        if user and user["password"] == hash_password(password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            return redirect(url_for("dashboard"))
        else:
            error = "Invalid username or password."

    return render_template("index.html", error=error)


# ----------------------------
# LOGOUT
# ----------------------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ----------------------------
# DASHBOARD
# ----------------------------
@app.route("/dashboard")
@login_required
def dashboard():
    cur = mysql.connection.cursor()

    # Total and active customers
    cur.execute("SELECT COUNT(*) AS total FROM customers")
    total_customers = cur.fetchone()["total"]

    cur.execute("SELECT COUNT(*) AS active FROM customers WHERE status = 'active'")
    active_customers = cur.fetchone()["active"]

    cur.execute("SELECT COUNT(*) AS expired FROM customers WHERE status = 'expired'")
    expired_customers = cur.fetchone()["expired"]

    # Today's revenue
    cur.execute("""
        SELECT COALESCE(SUM(amount), 0) AS today_total
        FROM payments
        WHERE DATE(payment_date) = CURDATE()
    """)
    today_revenue = cur.fetchone()["today_total"]

    # Recent payments (last 5)
    cur.execute("""
        SELECT p.invoice_number, c.full_name, p.amount, p.payment_method, p.payment_date
        FROM payments p
        JOIN customers c ON p.customer_id = c.id
        ORDER BY p.payment_date DESC
        LIMIT 5
    """)
    recent_payments = cur.fetchall()

    cur.close()

    return render_template(
        "dashboard.html",
        total_customers=total_customers,
        active_customers=active_customers,
        expired_customers=expired_customers,
        today_revenue=float(today_revenue),
        recent_payments=recent_payments
    )


# ----------------------------
# CUSTOMERS
# ----------------------------
@app.route("/customers", methods=["GET", "POST"])
@login_required
def customers():
    cur = mysql.connection.cursor()

    if request.method == "POST":
        full_name = request.form.get("full_name")
        phone = request.form.get("phone")
        email = request.form.get("email")
        address = request.form.get("address")
        package_id = request.form.get("package_id")

        cur.execute("""
            INSERT INTO customers (full_name, phone, email, address, package_id, status, installation_date)
            VALUES (%s, %s, %s, %s, %s, 'active', CURDATE())
        """, (full_name, phone, email, address, package_id))
        mysql.connection.commit()

    # Get all customers with their package name attached
    cur.execute("""
        SELECT c.id, c.full_name, c.phone, c.status, p.package_name
        FROM customers c
        LEFT JOIN packages p ON c.package_id = p.id
        ORDER BY c.id DESC
    """)
    all_customers = cur.fetchall()

    # Get all packages for the dropdown
    cur.execute("SELECT * FROM packages")
    all_packages = cur.fetchall()

    cur.close()

    return render_template("customers.html", customers=all_customers, packages=all_packages)


@app.route("/customers/delete/<int:customer_id>")
@login_required
def delete_customer(customer_id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM customers WHERE id = %s", (customer_id,))
    mysql.connection.commit()
    cur.close()
    return redirect(url_for("customers"))


# ----------------------------
# PACKAGES
# ----------------------------
@app.route("/packages", methods=["GET", "POST"])
@login_required
def packages():
    cur = mysql.connection.cursor()

    if request.method == "POST":
        package_name = request.form.get("package_name")
        speed_mbps = request.form.get("speed_mbps")
        price = request.form.get("price")

        cur.execute("""
            INSERT INTO packages (package_name, speed_mbps, price)
            VALUES (%s, %s, %s)
        """, (package_name, speed_mbps, price))
        mysql.connection.commit()

    cur.execute("SELECT * FROM packages ORDER BY id")
    all_packages = cur.fetchall()
    cur.close()

    return render_template("packages.html", packages=all_packages)


@app.route("/packages/delete/<int:package_id>")
@login_required
def delete_package(package_id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM packages WHERE id = %s", (package_id,))
    mysql.connection.commit()
    cur.close()
    return redirect(url_for("packages"))


# ----------------------------
# BILLING
# ----------------------------
@app.route("/billing", methods=["GET", "POST"])
@login_required
def billing():
    cur = mysql.connection.cursor()

    if request.method == "POST":
        customer_id = request.form.get("customer_id")
        amount = request.form.get("amount")
        payment_method = request.form.get("payment_method")

        # Generate the next invoice number based on how many payments exist so far
        cur.execute("SELECT COUNT(*) AS total FROM payments")
        count = cur.fetchone()["total"]
        invoice_number = "INV" + str(count + 1).zfill(5)

        cur.execute("""
            INSERT INTO payments (invoice_number, customer_id, amount, payment_method)
            VALUES (%s, %s, %s, %s)
        """, (invoice_number, customer_id, amount, payment_method))
        mysql.connection.commit()

    # Customers for the dropdown
    cur.execute("""
        SELECT c.id, c.full_name, p.package_name, p.price
        FROM customers c
        LEFT JOIN packages p ON c.package_id = p.id
        WHERE c.status = 'active'
        ORDER BY c.full_name
    """)
    active_customers = cur.fetchall()

    # Payment history (last 10)
    cur.execute("""
        SELECT p.invoice_number, c.full_name, p.amount, p.payment_method, p.payment_date
        FROM payments p
        JOIN customers c ON p.customer_id = c.id
        ORDER BY p.payment_date DESC
        LIMIT 10
    """)
    payment_history = cur.fetchall()

    cur.close()

    return render_template("billing.html", customers=active_customers, payments=payment_history)


# ----------------------------
# API: get a single customer's package + price
# Used by billing.js to auto-fill the form via fetch()
# ----------------------------
@app.route("/api/customer/<int:customer_id>")
@login_required
def api_customer(customer_id):
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT c.full_name, p.package_name, p.price
        FROM customers c
        LEFT JOIN packages p ON c.package_id = p.id
        WHERE c.id = %s
    """, (customer_id,))
    customer = cur.fetchone()
    cur.close()

    if customer:
        return jsonify({
            "package_name": customer["package_name"],
            "price": float(customer["price"]) if customer["price"] else 0
        })
    return jsonify({"error": "Customer not found"}), 404


# ----------------------------
# REPORTS
# ----------------------------
@app.route("/reports")
@login_required
def reports():
    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT COALESCE(SUM(amount), 0) AS today_total
        FROM payments WHERE DATE(payment_date) = CURDATE()
    """)
    today_revenue = float(cur.fetchone()["today_total"])

    cur.execute("""
        SELECT COALESCE(SUM(amount), 0) AS month_total
        FROM payments
        WHERE MONTH(payment_date) = MONTH(CURDATE())
        AND YEAR(payment_date) = YEAR(CURDATE())
    """)
    month_revenue = float(cur.fetchone()["month_total"])

    cur.execute("SELECT COUNT(*) AS active FROM customers WHERE status = 'active'")
    active_customers = cur.fetchone()["active"]

    # "Unpaid" here means active customers with no payment in the last 30 days
    cur.execute("""
        SELECT c.full_name, p.package_name, p.price
        FROM customers c
        LEFT JOIN packages p ON c.package_id = p.id
        WHERE c.status = 'active'
        AND c.id NOT IN (
            SELECT customer_id FROM payments
            WHERE payment_date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
        )
    """)
    unpaid_customers = cur.fetchall()

    cur.close()

    return render_template(
        "reports.html",
        today_revenue=today_revenue,
        month_revenue=month_revenue,
        active_customers=active_customers,
        unpaid_customers=unpaid_customers
    )


# ----------------------------
# RUN THE APP
# ----------------------------
if __name__ == "__main__":
    app.run(debug=True)