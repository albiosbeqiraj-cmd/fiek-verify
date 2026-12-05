from datetime import date
from io import BytesIO
from functools import wraps
from hmac import compare_digest

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    redirect,
    render_template,
    request,
    session,
    send_file,
    url_for,
)
from werkzeug.security import check_password_hash


from .certificates import (
    RegistryRecordMismatch,
    get_certificate,
    issue_certificate,
    list_certificates,
    reconcile_certificate,
    registry_payload,
)
from .registry import (
    RegistryClient,
    RegistryError,
    RegistryInvalidResponse,
    RegistryNotFound,
    RegistryUnavailable,
)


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
    return render_template(
        "organizer.html", certificates=list_certificates(), today=date.today().isoformat()
    )

@bp.post("/organizer/issue")
@organizer_required
def issue():
    participant = request.form.get("participant_name", "").strip()
    event = request.form.get("event", "").strip()
    try:
        issued_on = date.fromisoformat(request.form.get("issued_on", "")).isoformat()
    except ValueError:
        issued_on = ""

    if not (1 <= len(participant) <= 100 and 1 <= len(event) <= 150 and issued_on):
        flash("Enter a participant name, workshop name, and valid issue date.", "error")
        return render_template(
            "organizer.html", certificates=list_certificates(), today=date.today().isoformat()
        ), 400

    if issue_certificate(participant, event, issued_on):
        flash("Certificate issued and registered.", "success")
    else:
        flash("The registry did not confirm issuance. Check the registry before trying again.", "error")
    return redirect(url_for("main.organizer"), code=303)


@bp.post("/organizer/certificates/<uuid:public_id>/reconcile")
@organizer_required
def reconcile(public_id):
    certificate = get_certificate(public_id)
    if certificate is None:
        abort(404)
    if certificate["status"] not in ("pending", "uncertain"):
        return redirect(url_for("main.organizer"), code=303)

    tar_id = request.form.get("tar_id", "").strip()
    if not tar_id.startswith("urn:tar:") or len(tar_id) > 255:
        flash("Enter the TAR ID from Compellio.", "error")
    else:
        try:
            updated = reconcile_certificate(certificate, tar_id)
        except RegistryRecordMismatch:
            flash("That registry record does not match this certificate.", "error")
        except RegistryError:
            flash("Compellio could not confirm that TAR ID.", "error")
        else:
            if updated:
                flash("Registration recovered from Compellio.", "success")
    return redirect(url_for("main.organizer"), code=303)


@bp.get("/organizer/certificates/<uuid:public_id>/pdf")
@organizer_required
def download_certificate(public_id):
    certificate = get_certificate(public_id)
    if certificate is None or certificate["status"] != "registered":
        abort(404)
    return send_file(
        BytesIO(certificate["pdf_bytes"]),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"certificate-{public_id}.pdf",
    )


def verification_result(public_id):
    certificate = get_certificate(public_id)
    if certificate is None:
        return {"status": "not_found"}, 404
    if certificate["status"] != "registered" or not certificate["tar_id"]:
        return {"status": "unavailable"}, 503

    try:
        record = RegistryClient().get(certificate["tar_id"])
    except RegistryUnavailable:
        return {"status": "unavailable"}, 503
    except (RegistryInvalidResponse, RegistryNotFound):
        return {"status": "inconsistent"}, 409

    fields = ("public_id", "participant_name", "issuer", "event", "issued_on", "pdf_sha256")
    expected = {field: certificate[field] for field in fields}
    if (
        record["data"] != registry_payload(certificate)
        or record["checksum"] != certificate["registry_checksum"]
        or record["version"] != certificate["registry_version"]
    ):
        return {"status": "inconsistent"}, 409
    return {"status": "registered", "certificate": expected}, 200


@bp.get("/verify/<public_id>")
def verify(public_id):
    result, status = verification_result(public_id)
    return render_template("verify.html", result=result), status


@bp.get("/api/verify/<public_id>")
def verify_api(public_id):
    return verification_result(public_id)
