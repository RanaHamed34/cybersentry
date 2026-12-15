from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from .. import db
from ..models import Consent, User

main = Blueprint("main", __name__)

@main.route("/")
@login_required
def dashboard():
    if not current_user.consent:
        return redirect(url_for("main.consent"))
    return render_template("dashboard.html")

@main.route("/consent", methods=["GET", "POST"])
@login_required
def consent():
    if current_user.consent:
        return redirect(url_for("main.dashboard"))
    if request.method == "POST" and request.form.get("agree"):
        db.session.add(Consent(user_id=current_user.id))
        db.session.commit()
        return redirect(url_for("main.dashboard"))
    return render_template("consent.html")

@main.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if not current_user.consent:
        return redirect(url_for("main.consent"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()

        if not name or not email:
            flash("Name and email cannot be empty.")
        elif "@" not in email or "." not in email:
            flash("Please enter a valid email.")
        elif len(name) > 80:
            flash("Name is too long.")
        elif User.query.filter(User.email == email, User.id != current_user.id).first():
            flash("This email is already used by another account.")
        else:
            current_user.name = name
            current_user.email = email
            db.session.commit()
            flash("Profile updated.")
            return redirect(url_for("main.profile"))

    return render_template("profile.html")