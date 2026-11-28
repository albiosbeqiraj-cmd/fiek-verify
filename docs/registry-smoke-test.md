# Compellio Registry Smoke Test

Date: 2026-11-28
Status: PASSED

## Environment

- Ubuntu 24.04 LTS under WSL2
- Python 3.12.3
- Docker 29.1.3
- Docker Compose 2.40.3
- Compellio Registry API 1.0
- Ethereum Anvil, Chain ID 31337

## Results

- POST /api/v1/TAR: HTTP 201
- GET /api/v1/TAR/{tarID}: HTTP 200
- Data comparison: 6/6 checks passed
- Block number before registration: 0
- Block number after registration: 1
- Smart contract bytecode: 5727 bytes
- Registry persistence after restart: PASS
- Smart contract persistence after restart: PASS

## Registered Test Record

Public ID: smoke-test-001

TAR ID:
urn:tar:eip155.31337:0x5fbdb2315678afecb367f032d93f642f64180aa3

TAR version: 1

## Reproducibility

Docker images are pinned by SHA-256 digest.
Registry and blockchain state use named volumes.
Published ports are bound to localhost.

## Limitations

The test uses fictional data and a local Ethereum chain.
Independent on-chain checksum verification has not
been implemented.

PDF generation and fingerprint verification are pending.

A fresh installation on a second machine remains
to be verified.
