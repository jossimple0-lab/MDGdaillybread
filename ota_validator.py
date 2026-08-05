"""
Minimal OTA validator script for MDG Daily Bread

Provides a safe, tested function to validate a remote manifest.json for an expected version.

Usage:
    python ota_validator.py --url https://example.com/manifest.json --expected-version 1.0.1

NOTE: Do NOT use --insecure in production. It disables TLS verification.
"""

import urllib.request
import json
import ssl
import argparse
import sys
import logging
from urllib.error import URLError, HTTPError

logger = logging.getLogger(__name__)


def validate_remote_ota_server(url, expected_version, verify_tls=True, timeout=10, max_read=5_000_000):
    """Validate a remote OTA manifest.json and check the targetVersion.

    Returns (success: bool, details: dict).
    """
    details = {
        'url': url,
        'expected_version': expected_version,
        'detected_version': None,
        'status_code': None,
        'content_type': None,
        'error': None,
    }

    ctx = ssl.create_default_context()
    if not verify_tls:
        logger.warning("TLS verification DISABLED. Only use for testing.")
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE

    req = urllib.request.Request(url, headers={
        'User-Agent': 'MDG-Admin-Validator-Bot/2026',
        'Cache-Control': 'no-cache'
    })

    try:
        with urllib.request.urlopen(req, context=ctx, timeout=timeout) as resp:
            status = resp.getcode()
            details['status_code'] = status
            # resp.headers is an http.client.HTTPMessage or similar
            ctype = resp.headers.get('Content-Type', '') if hasattr(resp, 'headers') else ''
            details['content_type'] = ctype

            # Guard: only accept JSON content types
            if 'application/json' not in ctype.lower():
                details['error'] = f"Unexpected Content-Type: {ctype!r}"
                logger.error(details['error'])
                return False, details

            raw = resp.read(max_read)
            try:
                parsed = json.loads(raw.decode('utf-8'))
            except Exception as je:
                details['error'] = f"JSON parse error: {je}"
                logger.error(details['error'])
                return False, details

            detected = parsed.get('targetVersion', 'UNKNOWN')
            details['detected_version'] = detected
            if detected == expected_version:
                return True, details
            else:
                details['error'] = f"Version mismatch: expected {expected_version}, got {detected}"
                logger.error(details['error'])
                return False, details

    except HTTPError as he:
        details['status_code'] = getattr(he, 'code', None)
        details['error'] = f"HTTP error: {he}"
        logger.error(details['error'])
        return False, details
    except URLError as ue:
        details['error'] = f"Network/URL error: {ue}"
        logger.error(details['error'])
        return False, details
    except Exception as e:
        details['error'] = f"Unexpected error: {e}"
        logger.exception(e)
        return False, details


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate remote OTA manifest.json targetVersion")
    parser.add_argument('--url', required=True, help='Full URL to manifest.json')
    parser.add_argument('--expected-version', required=True, help='Expected targetVersion')
    parser.add_argument('--insecure', action='store_true', help='Disable TLS verification (testing only)')
    parser.add_argument('--timeout', type=float, default=10.0, help='Timeout seconds for the request')

    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

    success, details = validate_remote_ota_server(
        args.url, args.expected_version, verify_tls=not args.insecure, timeout=args.timeout
    )

    if success:
        logger.info('Remote manifest validated and version matches.')
        sys.exit(0)
    else:
        logger.error('Remote manifest validation failed.')
        # Print details to stderr for automation visibility
        print(json.dumps(details, indent=2), file=sys.stderr)
        sys.exit(2)


if __name__ == '__main__':
    main()
