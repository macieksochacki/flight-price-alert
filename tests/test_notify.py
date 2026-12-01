import notify
import pytest
import requests

ALERT = {
    "origin": "GDN",
    "destination": "FNC",
    "price": 650,
    "departure_at": "2026-12-05T06:00:00+01:00",
    "return_at": "2026-12-12T10:00:00+00:00",
    "link": "/search/GDN0512FNC12121",
}


def test_format_message():
    """Checks that the message has the route, price, dates and full link"""
    text = notify.format_message(ALERT)
    assert "GDN to FNC" in text
    assert (
        '<a href="https://www.aviasales.com/search/GDN0512FNC12121">650 PLN</a>' in text
    )
    assert "2026-12-05 to 2026-12-12" in text


def test_send_telegram_no_token(monkeypatch, capsys):
    """Checks that without a token the message is only printed, not sent"""
    monkeypatch.setattr(notify, "TELEGRAM_TOKEN", None)

    def fake_post(url, data=None, timeout=None):
        raise AssertionError("post should not be called")

    monkeypatch.setattr(notify.requests, "post", fake_post)

    notify.send_telegram("test")
    assert "test" in capsys.readouterr().out


class FakeResponse400:
    """Fake Telegram response, raising HTTPError 400"""

    def raise_for_status(self):
        raise requests.HTTPError("400 Bad Request")


def test_send_telegram_http_error(monkeypatch):
    """Checks that send_telegram raises HTTPError when Telegram returns 400"""
    monkeypatch.setattr(notify, "TELEGRAM_TOKEN", "fake-token")
    monkeypatch.setattr(notify, "TELEGRAM_CHAT_ID", "123")

    def fake_post(url, data=None, timeout=None):
        return FakeResponse400()

    monkeypatch.setattr(notify.requests, "post", fake_post)

    with pytest.raises(requests.HTTPError):
        notify.send_telegram("test")
