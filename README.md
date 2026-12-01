# flight-price-alert

![tests](https://github.com/macieksochacki/flight-price-alert/actions/workflows/tests.yml/badge.svg)

Checks round-trip prices from Gdańsk to 4 destinations every 6 hours and sends a Telegram message when a route hits a new lowest price.

![Telegram alert](docs/telegram-alert.png)

## How it works

1. `fetch_prices.py` gets offers from the Aviasales API for each route.
2. Every check is saved in DuckDB, so there is a full price history.
3. `find_alerts` compares the cheapest offer on each route with the lowest price saved before. An alert only goes out when the price is lower. A route with no history always gets one.
4. All alerts from one check go out as one Telegram message.

GitHub Actions runs the check every 6 hours. The database is kept between runs in the Actions cache.

The first version sent the same alerts again on every run, because it had no history. This version only alerts on a new low price.

## Tests

16 pytest tests run on every push. They cover the alert logic, API errors and the Telegram message.

## Run locally

```
pip install -r requirements.txt
python src/fetch_prices.py
```

Needs a `.env` file with `TRAVELPAYOUTS_TOKEN`. Add `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` to send messages. Without them the message is only printed.

## Limitations

- Aviasales returns cached prices, sometimes a week old, so the price on the site can be different.
- Only one departure month is checked at a time, and the history doesn't separate months.
- The Actions cache is deleted after 7 days without a run.