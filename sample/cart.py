def total(prices):
    return sum(prices)


def item_count(prices):
    return len(prices)


def average_price(prices):
    return sum(prices) / len(prices) if prices else 0