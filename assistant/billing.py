"""The backend's record of discounts given, kept per deal.

This is the one place that remembers how much discount a deal has had, across
every chat session. The assistant cannot reset it, so a customer cannot stack
several 10% discounts by starting new chats.

It lives in memory here. A real system would keep the same two functions on
top of the billing database.
"""

# The most a deal may get without a sales manager saying yes, in total, ever.
AUTO_LIMIT_PERCENT = 10

_given = {}  # deal_id -> total percent given so far


def discount_so_far(deal_id):
    """Total discount percent this deal has been given."""
    return _given.get(deal_id, 0.0)


def record_discount(deal_id, percent):
    """Add a discount that was given to this deal."""
    _given[deal_id] = discount_so_far(deal_id) + percent
