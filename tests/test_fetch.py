import fetch_prices
import pytest
import requests


class FakeResponse:
    """Fake API response, success: False with HTTP 200"""
    def raise_for_status(self):
        pass

    def json(self):
        return {"success": False, "error": "bad token"}


def test_fetch_flights_success_false(monkeypatch):
    """Checks that fetch_flights raises RuntimeError when the API returns success: False with HTTP 200"""
    def fake_get(url, params=None, headers=None, timeout=None):
        return FakeResponse()

    monkeypatch.setattr(fetch_prices.requests, "get", fake_get)

    with pytest.raises(RuntimeError):
        fetch_prices.fetch_flights("GDN", "FNC", "2026-12")


class FakeResponse500:
    """Fake API response, raising HTTPError 500"""
    def raise_for_status(self):
        raise requests.exceptions.HTTPError("500 Server Error")


def test_fetch_flights_http_error(monkeypatch):
    """Checks that fetch_flights raises HTTPError when the API returns 500"""
    def fake_get(url, params=None, headers=None, timeout=None):
        return FakeResponse500()

    monkeypatch.setattr(fetch_prices.requests, "get", fake_get)

    with pytest.raises(requests.exceptions.HTTPError):
        fetch_prices.fetch_flights("GDN", "FNC", "2026-12")


class FakeResponseOk:
    """Fake API response for HTTP 200 and json success: True"""
    def raise_for_status(self):
        pass

    def json(self):
        return {"success": True, "data": [{"price": 700}]}


def test_fetch_flights_success_true(monkeypatch):
    """Checks that fetch_flights returns data when the API returns success: True"""
    def fake_get(url, params=None, headers=None, timeout=None):
        return FakeResponseOk()

    monkeypatch.setattr(fetch_prices.requests, "get", fake_get)

    result = fetch_prices.fetch_flights("GDN", "FNC", "2026-12")
    assert result == {"success": True, "data": [{"price": 700}]}


def test_fetch_flights_timeout(monkeypatch):
    """Checks that fetch_flights raises ReadTimeout when the API times out"""
    def fake_get(url, params=None, headers=None, timeout=None):
        raise requests.ReadTimeout

    monkeypatch.setattr(fetch_prices.requests, "get", fake_get)

    with pytest.raises(requests.ReadTimeout):
        fetch_prices.fetch_flights("GDN", "FNC", "2026-12")


class FakeResponse401:
    """Fake API response, raising HTTPError 401"""
    def raise_for_status(self):
        raise requests.HTTPError("401 Unauthorized")


def test_fetch_flights_unauthorized(monkeypatch):
    """Checks that fetch_flights raises HTTPError when the API returns 401"""
    def fake_get(url, params=None, headers=None, timeout=None):
        return FakeResponse401()

    monkeypatch.setattr(fetch_prices.requests, "get", fake_get)

    with pytest.raises(requests.HTTPError):
        fetch_prices.fetch_flights("GDN", "FNC", "2026-12")