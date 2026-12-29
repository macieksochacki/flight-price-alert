import fetch_prices
import pytest
import requests
from datetime import date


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
        fetch_prices.fetch_flights("GDN", "FNC", "2026-12", 5, 10)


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
        fetch_prices.fetch_flights("GDN", "FNC", "2026-12", 5, 10)


class FakeResponseOk:
    """Fake API response for HTTP 200 and json success: True"""
    def raise_for_status(self):
        pass

    def json(self):
        return {"success": True, "data": {"2026-12-05": {"price": 700}}}


def test_fetch_flights_success_true(monkeypatch):
    """Checks that fetch_flights returns a list of offers when the API returns success: True"""
    def fake_get(url, params=None, headers=None, timeout=None):
        return FakeResponseOk()

    monkeypatch.setattr(fetch_prices.requests, "get", fake_get)

    result = fetch_prices.fetch_flights("GDN", "FNC", "2026-12", 5, 10)
    assert result == [{"price": 700}]


def test_fetch_flights_timeout(monkeypatch):
    """Checks that fetch_flights raises ReadTimeout when the API times out"""
    def fake_get(url, params=None, headers=None, timeout=None):
        raise requests.ReadTimeout

    monkeypatch.setattr(fetch_prices.requests, "get", fake_get)

    with pytest.raises(requests.ReadTimeout):
        fetch_prices.fetch_flights("GDN", "FNC", "2026-12", 5, 10)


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
        fetch_prices.fetch_flights("GDN", "FNC", "2026-12", 5, 10)


class FakeResponseEmpty:
    """Fake API response for a month without offers"""
    def raise_for_status(self):
        pass

    def json(self):
        return {"success": True, "data": {}}


def test_fetch_flights_sends_params(monkeypatch):
    """Checks that month and length of stay are sent, and that no offers gives an empty list"""
    sent = {}

    def fake_get(url, params=None, headers=None, timeout=None):
        sent["url"] = url
        sent["params"] = params
        return FakeResponseEmpty()

    monkeypatch.setattr(fetch_prices.requests, "get", fake_get)

    result = fetch_prices.fetch_flights("GDN", "FNC", "2027-01", 5, 10)
    assert result == []
    assert sent["url"].endswith("/v3/grouped_prices")
    assert sent["params"]["departure_at"] == "2027-01"
    assert sent["params"]["min_trip_duration"] == 5
    assert sent["params"]["max_trip_duration"] == 10


def test_get_months_new_year():
    """Checks that after December comes January of the next year"""
    assert fetch_prices.get_months(date(2026, 12, 29)) == [
        "2026-12", "2027-01", "2027-02", "2027-03", "2027-04", "2027-05", "2027-06",
    ]


def test_get_months_last_is_december():
    """Checks that December is still in the same year"""
    assert fetch_prices.get_months(date(2027, 6, 1)) == [
        "2027-06", "2027-07", "2027-08", "2027-09", "2027-10", "2027-11", "2027-12",
    ]


def test_fetch_all_uses_stay_of_each_route(monkeypatch):
    """Checks that every route is asked with its own length of stay"""
    routes = {
        "FNC": {"min_stay": 5, "max_stay": 10},
        "IST": {"min_stay": 3, "max_stay": 4},
    }
    monkeypatch.setattr(fetch_prices, "ROUTES", routes)
    calls = []

    def fake_fetch(origin, destination, month, min_stay, max_stay):
        calls.append([destination, month, min_stay, max_stay])
        return []

    monkeypatch.setattr(fetch_prices, "fetch_flights", fake_fetch)

    fetch_prices.fetch_all(["2027-01"])
    assert calls == [["FNC", "2027-01", 5, 10], ["IST", "2027-01", 3, 4]]


def test_fetch_all_one_error(monkeypatch):
    """Checks that offers from other routes are kept when one request fails"""
    def fake_fetch(origin, destination, month, min_stay, max_stay):
        if destination == "FNC":
            raise requests.ReadTimeout("timeout")
        return [{"destination": destination, "price": 700}]

    monkeypatch.setattr(fetch_prices, "fetch_flights", fake_fetch)

    offers = fetch_prices.fetch_all(["2027-01"])
    assert len(offers) == len(fetch_prices.ROUTES) - 1


def test_fetch_all_only_errors(monkeypatch):
    """Checks that the program fails when every request fails"""
    def fake_fetch(origin, destination, month, min_stay, max_stay):
        raise requests.HTTPError("401 Unauthorized")

    monkeypatch.setattr(fetch_prices, "fetch_flights", fake_fetch)

    with pytest.raises(RuntimeError):
        fetch_prices.fetch_all(["2027-01"])
