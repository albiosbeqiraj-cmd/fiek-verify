# FIEK Verify Certificate Schema

Schema version: 1.0

Credential type: WorkshopCertificate

## Registry Payload

| Field | Type | Constraint |
|---|---|---|
| schema_version | string | 1.0 |
| type | string | WorkshopCertificate |
| public_id | string | UUID v4 |
| participant_name | string | 1-100 characters |
| issuer | string | Configured demo issuer |
| event | string | 1-150 characters |
| issued_on | string | ISO 8601 date |
| pdf_sha256 | string | 64 lowercase hex characters |
| demo | boolean | true for demonstration |

## Integrity Rules

- Generate the public ID before the PDF.
- Embed the verification URL in the PDF QR code.
- Finalize the PDF before calculating its SHA-256.
- Register the metadata and PDF fingerprint.
- Preserve the exact original PDF bytes.
- Store the returned TAR ID in SQLite.
- Retrieve the live Registry record during verification.
- Do not confuse the Registry checksum with the PDF hash.
- A QR lookup alone does not authenticate PDF bytes.
