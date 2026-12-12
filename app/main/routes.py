from flask import Blueprint, render_template, request, redirect, url_for
from flask_login import login_required, current_user
from .. import db
from ..models import Consent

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
