# MDG Daily Bread - OTA Validator (minimal)

This branch adds a minimal, unit-tested OTA validator script and guidance for safe deployment.

What is included

- ota_validator.py - Minimal script exposing `validate_remote_ota_server(url, expected_version, ...)` and a CLI.
- tests/test_validator.py - Pytest-based unit tests that mock network responses.

Quick usage

- Run locally:
  python ota_validator.py --url https://example.com/manifest.json --expected-version 1.0.1

- For testing (unsafe, only for local testing behind a trusted network):
  python ota_validator.py --url https://self-signed.local/manifest.json --expected-version 1.0.1 --insecure

Running tests

- Install pytest if you don't have it:
  pip install pytest

- Run tests:
  pytest -q

Safety and deployment notes

- TLS Verification: Never use --insecure in production. It disables TLS certificate checks and exposes you to MITM attacks. The --insecure flag exists only to help local testing against self-signed test servers.

- Content-Type and Size: The validator checks Content-Type for application/json and limits the maximum bytes read to prevent resource exhaustion.

- Client-side wipes: This code does NOT perform any client-side storage modifications. If you plan to deploy an emergency index.html that clears local storage on clients, implement a consent mechanism, signed token-based authorization, server-side logging, and an approval workflow. Silent wipes can result in irrecoverable user data loss.

- CDN and JS: If you serve a recovery HTML page, pin script versions and use subresource integrity (SRI) when referencing external CDNs. Prefer bundling small, audited scripts with your app package rather than relying on remote roots.

- CI Integration: Use the script's exit codes (0 success, non-zero failure) to gate deployments. Configure your CI to run the unit tests and the validator against a staging manifest before promoting.

Next steps

- I can open a PR from this branch into your default branch, or if you prefer I can also add a simple GitHub Actions workflow that runs pytest on push.

