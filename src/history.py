import csv

# the same columns in prices.csv and alerts.csv
COLUMNS = [
    "checked_at",
    "origin",
    "destination",
    "month",
    "min_stay",
    "max_stay",
    "price",
    "departure_at",
    "return_at",
    "link",
]


def find_cheapest(offers):
    """Return the cheapest offer for each route and departure month."""
    cheapest = {}
    for offer in offers:
        month = offer["departure_at"][:7]
        key = (offer["destination"], month)
        if key not in cheapest or offer["price"] < cheapest[key]["price"]:
            cheapest[key] = offer
    return list(cheapest.values())


def make_rows(offers, routes, checked_at):
    """Change offers from the API into rows for the CSV file."""
    rows = []
    for offer in offers:
        stay = routes[offer["destination"]]
        rows.append(
            {
                "checked_at": checked_at,
                "origin": offer["origin"],
                "destination": offer["destination"],
                "month": offer["departure_at"][:7],
                # saved in every row, so prices for different stays never mix
                "min_stay": stay["min_stay"],
                "max_stay": stay["max_stay"],
                "price": offer["price"],
                "departure_at": offer["departure_at"],
                "return_at": offer["return_at"],
                "link": offer["link"],
            }
        )
    return rows


def save_rows(path, rows):
    """Add rows at the end of the CSV file. Old rows stay."""
    path.parent.mkdir(exist_ok=True)
    is_new = not path.exists()

    # "a" adds to the end, "w" would delete the history
    with open(path, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS)
        if is_new:
            writer.writeheader()
        writer.writerows(rows)


def read_rows(path):
    """Return all rows from the CSV file, or an empty list if there is no file yet."""
    if not path.exists():
        return []

    rows = []
    with open(path, newline="", encoding="utf-8") as file:
        for row in csv.DictReader(file):
            # CSV keeps only text, so numbers have to be changed back
            row["price"] = int(row["price"])
            row["min_stay"] = int(row["min_stay"])
            row["max_stay"] = int(row["max_stay"])
            rows.append(row)
    return rows
