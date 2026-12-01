def should_alert(price, previous_prices):
    return len(previous_prices) == 0 or price < min(previous_prices)


def find_alerts(cheapest_now, previous_min):
    """Return offers that beat the lowest price seen so far for their route."""
    result = []
    for offer in cheapest_now:
        destination = offer["destination"]
        # A route with no history gets an empty list, so it always triggers an alert.
        if destination in previous_min:
            previous_prices = [previous_min[destination]]
        else:
            previous_prices = []
        if should_alert(offer["price"], previous_prices):
            result.append(offer)
    return result
