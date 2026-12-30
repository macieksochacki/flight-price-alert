import os
import requests
from dotenv import load_dotenv
from datetime import datetime, timezone
from pathlib import Path

from history import find_cheapest, make_rows, save_rows

load_dotenv()
api_key = os.getenv("TRAVELPAYOUTS_TOKEN")
ORIGIN = "GDN"
# nights between departure and return
ROUTES = {
    "FNC": {"min_stay": 5, "max_stay": 10},
    "TBS": {"min_stay": 5, "max_stay": 10},
    "KUT": {"min_stay": 5, "max_stay": 10},
    "IST": {"min_stay": 5, "max_stay": 10},
}
MONTHS_AHEAD = 6  # current month + 6 next ones = 7 months
CURRENCY = "pln"  # API default is in rubles
PRICES_PATH = Path("data/prices.csv")


def get_months(today):
    """Return the current month and the next MONTHS_AHEAD months, like "2026-12"."""
    year = today.year
    month = today.month
    months = []
    for _ in range(MONTHS_AHEAD + 1):
        months.append(f"{year}-{month:02d}")
        month = month + 1
        if month > 12:
            month = 1
            year = year + 1
    return months


def fetch_flights(origin, destination, month, min_stay, max_stay):
    """Return a list with the cheapest round trip for each departure day in the month."""
    url = "https://api.travelpayouts.com/aviasales/v3/grouped_prices"
    headers = {"X-Access-Token": api_key}
    params = {
        "origin": origin,
        "destination": destination,
        "departure_at": month,
        "group_by": "departure_at",
        "min_trip_duration": min_stay,
        "max_trip_duration": max_stay,
        "currency": CURRENCY,
    }
    response = requests.get(url, params=params, headers=headers, timeout=10)

    response.raise_for_status()

    payload = response.json()

    # the API can return HTTP 200 and still have success: false
    if not payload["success"]:
        raise RuntimeError(f"API error: {payload['error']}")

    # no offers in this month
    if not payload["data"]:
        return []

    # data is a dictionary {departure day: offer}, only the offers are needed
    return list(payload["data"].values())


def fetch_all(months):
    """Return offers for every route and month. One failed request doesn't stop the rest."""
    all_offers = []
    requests_count = 0
    errors_count = 0

    for destination in ROUTES:
        stay = ROUTES[destination]
        for month in months:
            requests_count = requests_count + 1
            try:
                offers = fetch_flights(
                    ORIGIN, destination, month, stay["min_stay"], stay["max_stay"]
                )
            except (requests.RequestException, RuntimeError) as error:
                errors_count = errors_count + 1
                print(f"{destination} {month}: failed, {error}")
                continue

            print(f"{destination} {month}: {len(offers)} offers")
            all_offers.extend(offers)

    # e.g. a wrong token; without this the check would look successful
    if errors_count == requests_count:
        raise RuntimeError("All API requests failed")

    return all_offers


def main():
    now = datetime.now(timezone.utc)
    offers = fetch_all(get_months(now))

    cheapest = find_cheapest(offers)
    rows = make_rows(cheapest, ROUTES, now.isoformat(timespec="seconds"))
    save_rows(PRICES_PATH, rows)
    print(f"Total: {len(offers)} offers, saved {len(rows)} lowest prices")


if __name__ == "__main__":
    main()
