from functools import wraps
from hmac import compare_digest

from flask import (
    Blueprint,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash


bp = Blueprint("main", __name__)


def organizer_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if session.get("organizer_authenticated") is not True:
            return redirect(url_for("main.login"))

        return view(*args, **kwargs)

    return wrapped_view


@bp.get("/")
def index():
    return render_template("index.html")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")

        expected_username = current_app.config[
            "ORGANIZER_USERNAME"
        ]

        expected_hash = current_app.config[
            "ORGANIZER_PASSWORD_HASH"
        ]

        valid_username = compare_digest(
            username.encode("utf-8"),
            expected_username.encode("utf-8"),
        )

        valid_password = check_password_hash(
            expected_hash,
            password,
        )

        if valid_username and valid_password:
            session.clear()
            session["organizer_authenticated"] = True

            return redirect(url_for("main.organizer"))

        flash("Invalid username or password.", "error")

        return render_template("login.html"), 401

    return render_template("login.html")


@bp.post("/logout")
@organizer_required
def logout():
    session.clear()

    return redirect(url_for("main.index"))


@bp.get("/organizer")
@organizer_required
def organizer():
    return render_template("organizer.html")

