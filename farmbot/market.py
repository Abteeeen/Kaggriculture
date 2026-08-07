"""Market model and trading policy.

The price curve is fully deterministic and every input to it (market inventory)
is public in the observation, so we can price any hypothetical order *exactly*
before committing to it. That is the single biggest edge available in this game:
most agents dump their whole shed every morning and collect $1/unit on the
premium goods.
"""

import math

from . import config
from .constants import (
    MARKET_PARAMS, PRICE_FLOOR, PRODUCTS, SHOPS, TOWN_CENTER_PRODUCTS,
)


def _shape(func, x):
    x = max(0.0, x)
    if func == "linear":
        return x
    if func == "sq":
        return x * x
    if func == "sqrt":
        return math.sqrt(x)
    if func == "log":
        return math.log(1.0 + x)
    if func == "log10":
        return math.log10(1.0 + x)
    return x


def price_at(item, inventory):
    """Exact replica of the engine's ``market_price``."""
    p = MARKET_PARAMS[item]
    base, i0, t = p["base"], p["I0"], p["T"]
    if inventory < i0:
        f = p["below_func"]
        amp = p["below_target"] * base / _shape(f, t)
        val = base + amp * _shape(f, i0 - inventory)
    else:
        f = p["above_func"]
        amp = p["above_target"] * base / _shape(f, t)
        val = base - amp * _shape(f, inventory - i0)
    return max(PRICE_FLOOR, int(round(val)))


def sale_proceeds(item, qty, inventory, rival_qty=0):
    """Revenue from selling ``qty`` units into ``inventory`` right now.

    ``rival_qty`` models the opponent selling alongside us in the same lockstep
    loop, which degrades the price we see for our own later units.
    """
    total = 0
    inv = inventory
    rival_left = rival_qty
    for _ in range(int(qty)):
        p = price_at(item, inv)
        total += p
        if p > PRICE_FLOOR:
            inv += 1
            if rival_left > 0:
                inv += 1
                rival_left -= 1
    return total


def marginal_price_after(item, qty, inventory):
    """Price the (qty+1)-th unit would fetch."""
    inv = inventory
    for _ in range(int(qty)):
        if price_at(item, inv) > PRICE_FLOOR:
            inv += 1
    return price_at(item, inv)


def qty_above_reserve(item, have, inventory, reserve):
    """Largest n <= have such that every unit sold fetches >= ``reserve``."""
    if have <= 0:
        return 0
    inv = inventory
    n = 0
    while n < have:
        p = price_at(item, inv)
        if p < reserve:
            break
        n += 1
        if p > PRICE_FLOOR:
            inv += 1
    return n


def daily_town_drain(day, unlocked_shops):
    """Units/day the town removes from each product — free price support."""
    drain = {p: 0.0 for p in PRODUCTS}
    for shop in unlocked_shops or ():
        prods = SHOPS.get(shop)
        if not prods:
            continue
        mult = 2 if len(prods) == 1 else 1
        for pr in prods:
            drain[pr] += mult * 6.0          # shops tick every 4 turns -> 6x/day
    center = 4 if day >= 20 else (2 if day >= 10 else 1)
    for p in TOWN_CENTER_PRODUCTS:
        drain[p] += 2.0 * center             # centre ticks every 12 turns -> 2x/day
    return drain


# Fraction of base price below which we would rather hold a unit than sell it.
# Deep markets (wheat/egg) barely move, so their reserve is irrelevant; the
# premium goods are where discipline pays.
PREMIUM = ("STRAWBERRY", "MELON", "MILK", "WOOL", "FERTILIZER")


def reserve_fraction(item):
    return config.RESERVE_PREMIUM if item in PREMIUM else config.RESERVE_STAPLE


def plan_sales(shed, market_inventory, day, days_left, shed_pressure, unlocked_shops,
               keep=None):
    """Decide what to sell this turn.

    Returns a list of ``["SELL", item, n]`` orders, best-value first.

    Policy, in order of importance:
      1. Never sell stock we need for our own operations (``keep``) — wheat is
         animal feed, and a starved animal is worth far more than $25.
      2. Never sell a unit below its reserve price while there is still season
         left to sell it in — the town drains inventory every day, so holding a
         premium good genuinely recovers its price.
      3. Meter premium goods out across the remaining days rather than dumping a
         lumpy harvest in one turn.
      4. Override 2 and 3 when the shed is close to its 100-item cap, because
         end-of-day overflow is silently discarded.
      5. Liquidate everything at the end of the season — unsold stock scores zero.
    """
    orders = []
    endgame = days_left <= 1
    drain = daily_town_drain(day, unlocked_shops)
    keep = keep or {}

    scored = []
    for item in PRODUCTS:
        have = int(shed.get(item, 0) or 0)
        if not endgame:
            have -= int(keep.get(item, 0) or 0)
        if have <= 0:
            continue
        inv = int(market_inventory.get(item, MARKET_PARAMS[item]["I0"]))
        base = MARKET_PARAMS[item]["base"]

        if endgame:
            qty = have
        else:
            reserve = base * reserve_fraction(item)
            qty = qty_above_reserve(item, have, inv, reserve)
            # The reserve price already caps volume exactly where the curve turns
            # unprofitable, so no extra rate limit is needed — and adding one is
            # actively harmful: the town drains melon and wool faster than we can
            # produce them, so their price *rises* all season and any throttle
            # just leaves stock rotting in a 100-item shed.
            if shed_pressure > 0:
                # Shed is filling up; force out the least valuable stock first.
                qty = max(qty, min(have, shed_pressure))

        if qty > 0:
            scored.append((sale_proceeds(item, qty, inv), item, qty))

    # Highest-value orders first: market orders are processed in list order and
    # the queue is capped, so the expensive goods must not be crowded out.
    scored.sort(reverse=True)
    for _value, item, qty in scored:
        orders.append(["SELL", item, int(qty)])
    return orders


def wheat_purchase_price(market_inventory, qty):
    """Cost of buying ``qty`` wheat (buys quote at post-buy inventory)."""
    inv = int(market_inventory.get("WHEAT", MARKET_PARAMS["WHEAT"]["I0"]))
    total = 0
    for _ in range(int(qty)):
        total += price_at("WHEAT", inv - 1)
        inv -= 1
    return total


def affordable_qty(item, market_inventory, budget, cap):
    """Most units of ``item`` buyable for ``budget``, up to ``cap``.

    Buying is all-or-nothing per unit but not per order, so when cash is tight
    the right move is to shrink the order — not to skip it. Skipping a feed
    purchase because the full buffer is unaffordable starves the herd.
    """
    inv = int(market_inventory.get(item, MARKET_PARAMS[item]["I0"]))
    spent, n = 0, 0
    while n < cap:
        p = price_at(item, inv - 1)
        if spent + p > budget:
            break
        spent += p
        inv -= 1
        n += 1
    return n
