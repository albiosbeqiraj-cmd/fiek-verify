import os
from ipaddress import ip_address
from pathlib import Path
from urllib.parse import urlsplit

from waitress import serve

from app import create_app


def main():
    app = create_app()
    public_url = urlsplit(app.config["PUBLIC_BASE_URL"])
    hostname = public_url.hostname
    if (
        public_url.scheme != "https"
        or not hostname
        or "." not in hostname
        or hostname == "localhost"
        or hostname.endswith(".localhost")
        or public_url.username is not None
        or public_url.path
        or public_url.query
        or public_url.fragment
    ):
        raise SystemExit("Set PUBLIC_BASE_URL to the pilot HTTPS origin, without a path.")
    try:
        address = ip_address(hostname)
    except ValueError:
        pass
    else:
        if not address.is_global:
            raise SystemExit("PUBLIC_BASE_URL must be reachable by pilot verifiers.")

    on_railway = bool(os.getenv("RAILWAY_ENVIRONMENT_ID"))
    if on_railway and not os.getenv("RAILWAY_VOLUME_MOUNT_PATH"):
        raise SystemExit("Attach a persistent volume before starting the Railway service.")
    if on_railway:
        database = Path(app.config["DATABASE_PATH"]).resolve()
        volume = Path(os.environ["RAILWAY_VOLUME_MOUNT_PATH"]).resolve()
        if not database.is_relative_to(volume):
            raise SystemExit("Set DATABASE_PATH inside the Railway volume.")

    host = "0.0.0.0" if on_railway else "127.0.0.1"
    port = int(os.environ["PORT"]) if on_railway else 5000
    serve(app, host=host, port=port, url_scheme="https")


if __name__ == "__main__":
    main()
