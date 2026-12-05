from uuid import uuid4

from flask import current_app, url_for

from .database import get_db
from .pdf_generator import calculate_pdf_sha256, generate_certificate_pdf
from .registry import RegistryClient, RegistryWriteUncertain


def registry_payload(certificate):
    fields = ("public_id", "participant_name", "issuer", "event", "issued_on", "pdf_sha256")
    return {
        "schema_version": "1.0",
        "type": "WorkshopCertificate",
        "demo": True,
        **{field: certificate[field] for field in fields},
    }


class RegistryRecordMismatch(Exception):
    pass


def issue_certificate(participant_name, event, issued_on):
    public_id = str(uuid4())
    payload = {
        "public_id": public_id,
        "participant_name": participant_name,
        "issuer": current_app.config["ISSUER"],
        "event": event,
        "issued_on": issued_on,
    }
    verification_path = url_for("main.verify", public_id=public_id)
    verification_url = current_app.config["PUBLIC_BASE_URL"] + verification_path
    pdf_bytes = generate_certificate_pdf(payload, verification_url)
    payload["pdf_sha256"] = calculate_pdf_sha256(pdf_bytes)

    db = get_db()
    with db:
        db.execute(
            """
            INSERT INTO certificates (
                public_id, participant_name, issuer, event, issued_on,
                pdf_sha256, pdf_bytes
            ) VALUES (
                :public_id, :participant_name, :issuer, :event, :issued_on,
                :pdf_sha256, :pdf_bytes
            )
            """,
            {**payload, "pdf_bytes": pdf_bytes},
        )

    try:
        record = RegistryClient().register(registry_payload(payload))
    except RegistryWriteUncertain:
        with db:
            db.execute(
                "UPDATE certificates SET status = 'uncertain' "
                "WHERE public_id = ? AND status = 'pending'",
                (public_id,),
            )
        return False

    save_registration(public_id, record, expected_status="pending")
    return True


def save_registration(public_id, record, expected_status):
    db = get_db()
    with db:
        cursor = db.execute(
            """
            UPDATE certificates
            SET tar_id = ?, registry_receipt = ?, registry_checksum = ?,
                registry_version = ?, status = 'registered'
            WHERE public_id = ? AND status = ?
            """,
            (
                record["id"], record["receipt"], record["checksum"],
                record["version"], public_id, expected_status,
            ),
        )
    return cursor.rowcount == 1


def reconcile_certificate(certificate, tar_id):
    record = RegistryClient().get(tar_id)
    if record["data"] != registry_payload(certificate):
        raise RegistryRecordMismatch
    return save_registration(
        certificate["public_id"], record, expected_status=certificate["status"]
    )


def get_certificate(public_id):
    return get_db().execute(
        "SELECT * FROM certificates WHERE public_id = ?", (str(public_id),)
    ).fetchone()


def list_certificates():
    return get_db().execute(
        """
        SELECT public_id, participant_name, event, status
        FROM certificates ORDER BY created_at DESC, rowid DESC
        """
    ).fetchall()
