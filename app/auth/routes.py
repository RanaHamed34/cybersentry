import re
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required
from .. import db
from ..models import User

auth = Blueprint("auth", __name__)

def signup_error(name, email, password):
    if not name or not email:
        return "Name and email are required."
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return "Enter a valid email."
    if len(password) < 8 or not all(re.search(p, password) for p in ("[A-Z]", "[a-z]", r"\d")):
        return "Password needs 8+ characters with a capital, a small letter and a number."
    if User.query.filter_by(email=email).first():
        return "Email is already registered."

@auth.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        error = signup_error(name, email, password)
        if error:
            flash(error)
        else:
            user = User(name=name, email=email)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            login_user(user)
            return redirect(url_for("main.consent"))
    return render_template("signup.html")

@auth.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(request.form.get("password", "")):
            login_user(user)
            return redirect(url_for("main.dashboard"))
        flash("Wrong email or password.")
    return render_template("login.html")

@auth.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))
