# Hosted pilot

Use an HTTPS address that organizers and verifiers can reach. This setup runs a
single FIEK Verify application process with SQLite on the host.

## Configure the host

1. Set up a Linux host, a DNS name pointing to it, and a reverse proxy that
   terminates HTTPS. Only expose the proxy publicly. Run the app and the Registry
   on the same host, or connect the app to an isolated Registry endpoint.
2. Install requirements with `python -m pip install -r requirements.lock.txt`.
3. Create a private `.env` using `.env.example`. Set `PUBLIC_BASE_URL` to the HTTPS
   origin, `REGISTRY_BASE_URL` to the internal Registry URL, and `DATABASE_PATH`
   to a persistent writable location outside the checkout. Generate a unique
   session secret and a password hash for the pilot organizer. Retain the
   session secret across restarts.
4. Run `.venv/bin/python serve.py` under a process manager that restarts it after
   reboots. The service listens on loopback port 5000.

The repository's Registry Compose stack uses a public test-chain key. Use that
stack for synthetic data only. A pilot involving real credentials needs an
approved issuer and Registry environment, plus an agreed policy for publishing
participant names and retaining certificate records.

## Route HTTPS to the app

Example Caddy configuration. Replace the example hostname with the pilot DNS
name and use the same origin in `PUBLIC_BASE_URL`.

```caddyfile
verify.example.org {
    reverse_proxy 127.0.0.1:5000
}
```

## Validate the deployment

- Check `/health` through the public HTTPS URL.
- Sign in as the organizer and issue a synthetic certificate. Scan the QR from
  a phone on another network and confirm the public record loads.
- Check that the original PDF matches and a modified copy shows a mismatch.
- Restart the app and confirm the same certificate still verifies. Keep
  backups of the SQLite database and the associated Registry data, and restore
  them together when testing recovery.

Existing QR codes keep the URL embedded at issuance. Issue fresh test
certificates after changing the public address.

## Railway

Use the root Dockerfile and a single app replica. Mount a volume at /data,
set DATABASE_PATH=/data/fiek_verify.db and PORT=8080, and set PUBLIC_BASE_URL
to the Railway HTTPS origin. Set SECRET_KEY and ORGANIZER_PASSWORD_HASH as
private service variables. Give the web service the only public domain.

Run the Compellio API and Anvil as private services in the same environment.
Use the image pins in registry/docker-compose.yml, with volumes at /data
for Compellio and /state for Anvil. Point REGISTRY_BASE_URL at the Compellio
internal address on port 8080 and DCAP__BlockchainUrl at Anvil on port 8545.
Start Anvil with anvil --host 0.0.0.0 --state /state/anvil.json.
Use a dedicated test signer and synthetic participant data. Confirm that a
certificate still verifies after restarting the private services.
