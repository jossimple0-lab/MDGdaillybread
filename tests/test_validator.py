# Minimal unit tests for ota_validator.py

import json
import pytest
from types import SimpleNamespace
import urllib.error

from ota_validator import validate_remote_ota_server


class MockResponse:
    def __init__(self, status=200, headers=None, body=b''):
        self._status = status
        self._headers = headers or {}
        self._body = body

    def getcode(self):
        return self._status

    @property
    def headers(self):
        return self._headers

    def read(self, amt=None):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False


def make_urlopen_return(mock_resp):
    def _urlopen(req, context=None, timeout=None):
        return mock_resp
    return _urlopen


def test_success_matching_version(monkeypatch):
    body = json.dumps({'targetVersion': '1.0.1'}).encode('utf-8')
    resp = MockResponse(status=200, headers={'Content-Type': 'application/json'}, body=body)
    monkeypatch.setattr('urllib.request.urlopen', make_urlopen_return(resp))

    ok, details = validate_remote_ota_server('http://example/manifest.json', '1.0.1')
    assert ok is True
    assert details['detected_version'] == '1.0.1'


def test_version_mismatch(monkeypatch):
    body = json.dumps({'targetVersion': '1.0.0'}).encode('utf-8')
    resp = MockResponse(status=200, headers={'Content-Type': 'application/json'}, body=body)
    monkeypatch.setattr('urllib.request.urlopen', make_urlopen_return(resp))

    ok, details = validate_remote_ota_server('http://example/manifest.json', '1.0.1')
    assert ok is False
    assert details['detected_version'] == '1.0.0'
    assert 'Version mismatch' in details['error']


def test_non_json_content_type(monkeypatch):
    body = b"<html></html>"
    resp = MockResponse(status=200, headers={'Content-Type': 'text/html; charset=utf-8'}, body=body)
    monkeypatch.setattr('urllib.request.urlopen', make_urlopen_return(resp))

    ok, details = validate_remote_ota_server('http://example/manifest.json', '1.0.1')
    assert ok is False
    assert 'Unexpected Content-Type' in details['error']


def test_non_2xx_response(monkeypatch):
    def _raise_http_error(req, context=None, timeout=None):
        raise urllib.error.HTTPError(req.full_url if hasattr(req, 'full_url') else str(req), 404, 'Not Found', hdrs=None, fp=None)

    monkeypatch.setattr('urllib.request.urlopen', _raise_http_error)

    ok, details = validate_remote_ota_server('http://example/manifest.json', '1.0.1')
    assert ok is False
    assert details['status_code'] == 404
    assert 'HTTP error' in details['error']


def test_json_parse_error(monkeypatch):
    body = b"{not valid json}"
    resp = MockResponse(status=200, headers={'Content-Type': 'application/json'}, body=body)
    monkeypatch.setattr('urllib.request.urlopen', make_urlopen_return(resp))

    ok, details = validate_remote_ota_server('http://example/manifest.json', '1.0.1')
    assert ok is False
    assert 'JSON parse error' in details['error']
