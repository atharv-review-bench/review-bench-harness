"""Total the lines of an order. Prices are in cents."""


def order_total(lines):
    return sum(line["price"] * line["quantity"] for line in lines)
