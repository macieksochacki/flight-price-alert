from alert import should_alert, find_alerts


def test_empty_history():
    assert should_alert(700, []) == True


def test_min_historic():
    assert should_alert(700, [800, 750]) == True


def test_min_equal():
    assert should_alert(700, [800, 700]) == False


def test_higher():
    assert should_alert(700, [800, 600]) == False


def test_find_alerts_new_low_price():
    cheapest_now = [{"destination": "FNC", "price": 650}]
    previous_min = {"FNC": 700}
    assert find_alerts(cheapest_now, previous_min) == cheapest_now


def test_find_alerts_price_not_lower():
    # equal to the old record is not a new low
    cheapest_now = [{"destination": "TBS", "price": 800}]
    previous_min = {"TBS": 800}
    assert find_alerts(cheapest_now, previous_min) == []


def test_find_alerts_new_route():
    cheapest_now = [{"destination": "KUT", "price": 400}]
    previous_min = {"FNC": 700}
    assert find_alerts(cheapest_now, previous_min) == cheapest_now


def test_find_alerts_no_offers():
    assert find_alerts([], {"FNC": 700}) == []
