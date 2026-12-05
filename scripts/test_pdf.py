from pathlib import Path
from uuid import uuid4
from datetime import date

from app.pdf_generator import (
    generate_certificate_pdf,
    calculate_pdf_sha256,
)


public_id = str(uuid4())

metadata = {
    "public_id": public_id,
    "participant_name": "Demo Participant",
    "issuer": "FIEK Verify Demo Organizer",
    "event": "Web Development Workshop",
    "issued_on": date.today().isoformat(),
}

verification_url = (
    f"http://localhost:5000/verify/{public_id}"
)

pdf_bytes = generate_certificate_pdf(
    metadata,
    verification_url,
)

fingerprint = calculate_pdf_sha256(pdf_bytes)

output = Path("instance/test_certificate.pdf")
output.parent.mkdir(parents=True, exist_ok=True)
output.write_bytes(pdf_bytes)

assert pdf_bytes.startswith(b"%PDF-")
assert len(fingerprint) == 64

assert calculate_pdf_sha256(
    output.read_bytes()
) == fingerprint

print("PDF generation: PASS")
print("SHA-256 fingerprint: PASS")
print("Saved PDF integrity: PASS")
print("Public ID:", public_id)
print("Verification URL:", verification_url)
print("SHA-256:", fingerprint)
print("PDF size:", len(pdf_bytes), "bytes")
print("Output:", output)
