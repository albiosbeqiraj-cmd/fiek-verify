# Compellio Registry Infrastructure

Based on the official Compellio DCAP.Web repository:
https://github.com/compellio/DCAP.Web

Run commands from the FIEK Verify project root.

## Start

    docker compose -p fiek-verify-registry -f registry/docker-compose.yml up -d

## Status

    docker compose -p fiek-verify-registry -f registry/docker-compose.yml ps

## Stop

    docker compose -p fiek-verify-registry -f registry/docker-compose.yml stop

## Services

- Registry API: http://127.0.0.1:6060
- Swagger: http://127.0.0.1:6060/swagger/index.html
- Ethereum RPC: http://127.0.0.1:8545
- Otterscan: http://127.0.0.1:5100

## Persistence

Named volumes preserve Registry and blockchain data.
Do not remove volumes during normal development.

## Security

All published ports are restricted to localhost.
The included blockchain key is a public test key.
Never use it on a live blockchain network.
