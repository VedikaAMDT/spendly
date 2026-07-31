from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import check_password_hash
from database.db import get_db, init_db, seed_db, create_user, get_user_by_email

app = Flask(__name__)
app.secret_key = "dev-secret-key-change-in-production"

with app.app_context():
    init_db()
    seed_db()


# ------------------------------------------------------------------ #
# Routes                                                              #
# ------------------------------------------------------------------ #

@app.route("/")
def landing():
    return render_template("landing.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    password = request.form.get("password", "")

    if not name or not email or not password:
        return render_template("register.html", error="All fields are required.", name=name, email=email)

    if "@" not in email or "." not in email.split("@")[-1]:
        return render_template("register.html", error="Please enter a valid email address.", name=name, email=email)

    if len(password) < 8:
        return render_template("register.html", error="Password must be at least 8 characters.", name=name, email=email)

    try:
        create_user(name, email, password)
    except ValueError:
        return render_template("register.html", error="An account with this email already exists.", name=name, email=email)

    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        user = get_user_by_email(email)
        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            return redirect(url_for("landing"))

        return render_template("login.html", error="Invalid email or password")

    return render_template("login.html")


@app.route("/terms")
def terms():
    return render_template("terms.html")


@app.route("/privacy")
def privacy():
    return render_template("privacy.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("landing"))


# ------------------------------------------------------------------ #
# Placeholder routes — students will implement these                  #
# ------------------------------------------------------------------ #


@app.route("/profile")
def profile():
    if not session.get("user_id"):
        return redirect(url_for("login"))

    user = {
        "name": "Nitish Singh",
        "email": "nitish@example.com",
        "initials": "NS",
        "member_since": "January 2025",
    }

    stats = {
        "total_spent": 284.49,
        "transaction_count": 8,
        "top_category": "Food",
    }

    transactions = [
        {"date": "2026-07-20", "description": "Lunch with friends", "category": "Food", "amount": 18.25},
        {"date": "2026-07-17", "description": "Miscellaneous", "category": "Other", "amount": 10.00},
        {"date": "2026-07-14", "description": "New shoes", "category": "Shopping", "amount": 60.75},
        {"date": "2026-07-11", "description": "Movie tickets", "category": "Entertainment", "amount": 22.99},
        {"date": "2026-07-08", "description": "Pharmacy", "category": "Health", "amount": 40.00},
    ]

    categories = [
        {"name": "Food", "total": 50.75, "percentage": 60},
        {"name": "Shopping", "total": 60.75, "percentage": 45},
        {"name": "Bills", "total": 85.00, "percentage": 35},
        {"name": "Entertainment", "total": 22.99, "percentage": 20},
    ]

    return render_template(
        "profile.html",
        user=user,
        stats=stats,
        transactions=transactions,
        categories=categories,
    )


@app.route("/expenses/add")
def add_expense():
    return "Add expense — coming in Step 7"


@app.route("/expenses/<int:id>/edit")
def edit_expense(id):
    return "Edit expense — coming in Step 8"


@app.route("/expenses/<int:id>/delete")
def delete_expense(id):
    return "Delete expense — coming in Step 9"


if __name__ == "__main__":
    app.run(debug=True, port=5001)
