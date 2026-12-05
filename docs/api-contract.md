# FIEK Verify Application API Contract

## Public Routes

- GET / — Landing page.
- GET /verify/&lt;public_id&gt; — Public certificate verification page.
- GET /api/verify/&lt;public_id&gt; — Retrieve live Registry-backed verification data.

## Organizer Routes

- GET /login — Organizer login form.
- POST /login — Authenticate organizer.
- POST /logout — End organizer session.
- GET /organizer — Organizer dashboard.
- POST /organizer/issue — Validate data and issue a certificate.
- GET /organizer/certificates/&lt;public_id&gt;/pdf — Download the original issued PDF.

## Verification States

- registered: Registry record found and consistent.
- not_found: Public certificate ID is unknown.
- unavailable: Registry lookup could not be completed.
- inconsistent: Registry data fails validation.

## File Comparison States

- matched
- mismatched
- unavailable

File hashing is performed in the browser using Web Crypto API where supported.

## Security

- Organizer routes require authentication.
- Write operations require CSRF protection.
- Public verification exposes only intended fields.
- Registry writes are performed sequentially.
- Uncertain write outcomes require reconciliation.
