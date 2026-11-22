import fetch_prices
import pytest
import requests


class FakeResponse:
    def raise_for_status(self):
        pass

    def json(self):
        return {"success": False, "error": "bad token"}


def test_fetch_flights_success_false(monkeypatch):
    def fake_get(url, params=None, headers=None, timeout=None):
        return FakeResponse()

    monkeypatch.setattr(fetch_prices.requests, "get", fake_get)

    with pytest.raises(RuntimeError):
        fetch_prices.fetch_flights("GDN", "FNC", "2026-12")


class FakeResponse500:
    def raise_for_status(self):
        raise requests.exceptions.HTTPError("500 Server Error")


def test_fetch_flights_http_error(monkeypatch):
    def fake_get(url, params=None, headers=None, timeout=None):
        return FakeResponse500()

    monkeypatch.setattr(fetch_prices.requests, "get", fake_get)

    with pytest.raises(requests.exceptions.HTTPError):
        fetch_prices.fetch_flights("GDN", "FNC", "2026-12")


class FakeResponseOk:
    def raise_for_status(self):
        pass

    def json(self):
        return {"success": True, "data": [{"price": 700}]}


def test_fetch_flights_success_true(monkeypatch):
    def fake_get(url, params=None, headers=None, timeout=None):
        return FakeResponseOk()

    monkeypatch.setattr(fetch_prices.requests, "get", fake_get)

    result = fetch_prices.fetch_flights("GDN", "FNC", "2026-12")
    assert result == {"success": True, "data": [{"price": 700}]}


def test_fetch_flights_timeout(monkeypatch):
    def fake_get(url, params=None, headers=None, timeout=None):
        raise requests.ReadTimeout

    monkeypatch.setattr(fetch_prices.requests, "get", fake_get)

    with pytest.raises(requests.ReadTimeout):
        fetch_prices.fetch_flights("GDN", "FNC", "2026-12")


class FakeResponse401:
    def raise_for_status(self):
        raise requests.HTTPError("401 Unauthorized")


def test_fetch_flights_unauthorized(monkeypatch):
    def fake_get(url, params=None, headers=None, timeout=None):
        return FakeResponse401()

    monkeypatch.setattr(fetch_prices.requests, "get", fake_get)

    with pytest.raises(requests.HTTPError):
        fetch_prices.fetch_flights("GDN", "FNC", "2026-12")