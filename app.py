import os
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import (
    LoginManager, login_user, login_required, logout_user, current_user, UserMixin
)
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Contact

# -------------------- App setup --------------------
app = Flask(__name__)

# Change this in production
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-change-me")

# SQLite database
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///phonebook.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Init DB
db.init_app(app)

# Login manager
login_manager = LoginManager(app)
login_manager.login_view = "login"

# Make User model work with Flask-Login
User.__bases__ += (UserMixin,)

@login_manager.user_loader
def load_user(user_id: str):
    return User.query.get(int(user_id))

# Flask 3: create tables once using app context
with app.app_context():
    db.create_all()

# -------------------- Routes --------------------
@app.route("/")
def home():
    # if already logged in, go straight to phonebook
    if current_user.is_authenticated:
        return redirect(url_for("phonebook"))
    return redirect(url_for("login"))

# ---------- Sign up ----------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            flash("Please fill in username and password.", "error")
            return redirect(url_for("signup"))

        if User.query.filter_by(username=username).first():
            flash("That username is already taken.", "error")
            return redirect(url_for("signup"))

        user = User(username=username, password_hash=generate_password_hash(password))
        db.session.add(user)
        db.session.commit()
        flash("Account created! Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("signup.html", title="Sign up")

# ---------- Login ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        user = User.query.filter_by(username=username).first()
        if not user or not check_password_hash(user.password_hash, password):
            flash("Invalid username or password.", "error")
            return redirect(url_for("login"))

        login_user(user, remember=True)
        return redirect(url_for("phonebook"))

    return render_template("login.html", title="Login")

# ---------- Logout ----------
@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out.", "success")
    return redirect(url_for("login"))

# ---------- Phonebook (Create + Read + Search) ----------
@app.route("/phonebook", methods=["GET", "POST"])
@login_required
def phonebook():
    # Add new contact
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        number = request.form.get("number", "").strip()

        if not name or not number:
            flash("Please enter both name and number.", "error")
            return redirect(url_for("phonebook"))

        if len(number) < 3:
            flash("Phone number looks too short.", "error")
            return redirect(url_for("phonebook"))

        contact = Contact(name=name, number=number, owner=current_user)
        db.session.add(contact)
        db.session.commit()
        flash("Friend added!", "success")
        return redirect(url_for("phonebook"))

    # Search (GET)
    q = request.args.get("q", "").strip()
    query = Contact.query.filter_by(user_id=current_user.id)
    if q:
        query = query.filter(
            (Contact.name.ilike(f"%{q}%")) | (Contact.number.ilike(f"%{q}%"))
        )

    contacts = query.order_by(Contact.name.asc()).all()
    return render_template("phonebook.html", contacts=contacts, title="Phonebook")

# ---------- Delete contact ----------
@app.route("/phonebook/delete/<int:id>", methods=["POST"])
@login_required
def delete_contact(id):
    c = Contact.query.filter_by(id=id, user_id=current_user.id).first()
    if not c:
        flash("Not found.", "error")
        return redirect(url_for("phonebook"))
    db.session.delete(c)
    db.session.commit()
    flash("Deleted.", "success")
    return redirect(url_for("phonebook"))

# -------------------- Run --------------------
if __name__ == "__main__":
    app.run(debug=True)
