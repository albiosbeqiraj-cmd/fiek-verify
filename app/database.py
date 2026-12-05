import sqlite3
from pathlib import Path

from flask import current_app, g


SCHEMA = """
CREATE TABLE IF NOT EXISTS certificates (
    public_id TEXT PRIMARY KEY,
    participant_name TEXT NOT NULL,
    issuer TEXT NOT NULL,
    event TEXT NOT NULL,
    issued_on TEXT NOT NULL,
    pdf_sha256 TEXT NOT NULL
        CHECK(length(pdf_sha256) = 64),
    pdf_bytes BLOB NOT NULL,
    tar_id TEXT UNIQUE,
    registry_receipt TEXT,
    registry_checksum TEXT,
    registry_version INTEGER,
    status TEXT NOT NULL DEFAULT 'pending'
        CHECK(status IN (
            'pending',
            'registered',
            'failed',
            'uncertain'
        )),
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def get_db():
    if "db" not in g:
        db_path = current_app.config["DATABASE_PATH"]

        g.db = sqlite3.connect(
            db_path,
            timeout=30,
        )
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")

    return g.db


def close_db(error=None):
    db = g.pop("db", None)

    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.executescript(SCHEMA)
    db.commit()


def init_app(app):
    Path(app.config["DATABASE_PATH"]).parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    app.teardown_appcontext(close_db)

    with app.app_context():
        init_db()
