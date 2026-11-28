# FIEK Verify

Registry-backed digital certificate issuance and verification.

## Competition

BlockJump Kosovo 2026
Challenge 1 - Certifications

## Team

- Albios Beqiraj - Product, frontend and delivery
- Enes - Backend, Registry and infrastructure

## Objective

Enable workshop organizers to issue PDF certificates
with QR verification links and registered SHA-256
document fingerprints.

## Technology Stack

- Python 3.12
- Flask
- SQLite
- ReportLab
- QR Code
- Compellio Registry API
- Docker Compose
- pytest

## Development Setup

Create and activate a Python virtual environment:

    python3 -m venv .venv
    source .venv/bin/activate

Install dependencies:

    python -m pip install -r requirements.lock.txt

Check dependencies:

    python -m pip check

## Project Status

Initial development environment configured.

Compellio Registry smoke test passed. Application integration is pending.

## Disclaimer

This is an independent demonstration project.
It is not an officially authorized university
certificate issuance system.
