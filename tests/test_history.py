import history

ROUTES = {
    "FNC": {"min_stay": 5, "max_stay": 10},
    "IST": {"min_stay": 3, "max_stay": 4},
}


def make_offer(destination, price, departure_at):
    return {
        "origin": "GDN",
        "destination": destination,
        "price": price,
        "departure_at": departure_at,
        "return_at": "2027-02-20T10:00:00+00:00",
        "link": "/search/test?a=1,2",
    }


def test_find_cheapest_per_route_and_month():
    january = make_offer("FNC", 700, "2027-01-10T06:00:00+01:00")
    january_cheaper = make_offer("FNC", 600, "2027-01-15T06:00:00+01:00")
    february = make_offer("FNC", 900, "2027-02-10T06:00:00+01:00")
    istanbul = make_offer("IST", 500, "2027-01-10T06:00:00+01:00")

    result = history.find_cheapest([january, january_cheaper, february, istanbul])
    assert result == [january_cheaper, february, istanbul]


def test_find_cheapest_no_offers():
    assert history.find_cheapest([]) == []


def test_make_rows_uses_stay_of_the_route():
    offer = make_offer("IST", 500, "2027-01-10T06:00:00+01:00")
    row = history.make_rows([offer], ROUTES, "2026-12-30T12:00:00+00:00")[0]
    assert row["month"] == "2027-01"
    assert row["min_stay"] == 3
    assert row["max_stay"] == 4
    assert row["checked_at"] == "2026-12-30T12:00:00+00:00"


def test_read_rows_no_file(tmp_path):
    assert history.read_rows(tmp_path / "prices.csv") == []


def test_save_and_read_gives_the_same_rows(tmp_path):
    path = tmp_path / "data" / "prices.csv"
    offer = make_offer("FNC", 700, "2027-01-10T06:00:00+01:00")
    rows = history.make_rows([offer], ROUTES, "2026-12-30T12:00:00+00:00")

    history.save_rows(path, rows)
    assert history.read_rows(path) == rows


def test_second_save_keeps_old_rows(tmp_path):
    path = tmp_path / "prices.csv"
    offer = make_offer("FNC", 700, "2027-01-10T06:00:00+01:00")
    first = history.make_rows([offer], ROUTES, "2026-12-30T12:00:00+00:00")
    second = history.make_rows([offer], ROUTES, "2026-12-30T18:00:00+00:00")

    history.save_rows(path, first)
    history.save_rows(path, second)
    assert history.read_rows(path) == first + second
