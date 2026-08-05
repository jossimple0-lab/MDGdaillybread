# MDGDAILLYBREAD - OTA Validator (minimal)

This branch adds a minimal, unit-tested OTA validator script and guidance for safe deployment for the MDGDAILLYBREAD app.

What is included

- `ota_validator.py` - Minimal script exposing `validate_remote_ota_server(url, expected_version, ...)` and a CLI.
- `tests/test_validator.py` - Pytest-based unit tests that mock network responses.
- `emergency_reset_router.html` - Safe recovery page requiring explicit token confirmation (no silent wipes).
- `.github/workflows/ci.yml` - CI workflow that runs tests and creates releases on v* tags.

Quick usage

- Run locally:

  python ota_validator.py --url https://example.com/manifest.json --expected-version 1.0.1

- For local testing (unsafe, only behind a trusted network):

  python ota_validator.py --url https://self-signed.local/manifest.json --expected-version 1.0.1 --insecure

Running tests

- Install pytest if you don't have it:

  pip install pytest

- Run tests:

  pytest -q

Safety and deployment notes

- TLS Verification: Never use `--insecure` in production. It disables TLS certificate checks and exposes you to MITM attacks. The `--insecure` flag exists only to help local testing against self-signed test servers.

- Content-Type and Size: The validator checks Content-Type for `application/json` and limits the maximum bytes read to prevent resource exhaustion.

- Client-side wipes: This code does NOT perform any client-side storage modifications. The included recovery HTML requires an explicit token and user confirmation; it does not run silent `localStorage.clear()`.

- CDN and JS: If you serve a recovery HTML page, pin script versions and use subresource integrity (SRI) when referencing external CDNs. Prefer bundling small, audited scripts with your app package rather than relying on remote roots.

- CI Integration: Use the script's exit codes (0 success, non-zero failure) to gate deployments. Configure your CI to run the unit tests and the validator against a staging manifest before promoting.

Release checklist

Follow these steps to create a release for MDGDAILLYBREAD from this branch:

1. Open a Pull Request from `feature/ota-validator-minimal` into the default branch (e.g., `main`) and have it reviewed.
2. Merge the PR into the default branch.
3. Create a tag for the release and push it, e.g.:
   ```bash
   git tag v1.0.0
   git push origin v1.0.0
   ```
4. The CI workflow will detect the `v*.*.*` tag push, build a zip artifact, and create a GitHub Release with the artifact attached. The release name will include the app name (MDGDAILLYBREAD) followed by the tag.

Repository secrets (if you add more automation later)

- For the current automated release workflow, the built-in `GITHUB_TOKEN` is sufficient for creating releases and uploading assets. If you later publish to Docker Hub, Play Store, or S3, add provider-specific secrets to your repository settings.

Next steps I can take for you

- Open the PR URL for you to review and merge, or you can use the one-click compare URL provided earlier.
- Add a GitHub Pages-safe recovery page (already added as `emergency_reset_router.html`) — host and access control must be configured by maintainers.
- Add Dockerfile / publishing workflows if you want container images published.

Contact / Metadata

- App name: MDGDAILLYBREAD
- Support email: support@mdgdaillybread.com

