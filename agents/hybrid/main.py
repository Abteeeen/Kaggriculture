"""Hybrid agent: the v22 route with our market brain layered on top.

DERIVATIVE WORK — see ATTRIBUTION.md. `v22_route.py` is an unmodified public
notebook artifact (Kaito v21.1 Conditional Memory lineage; price-impact ordering
credited to Rayk Kretzschmar; route provenance roma / submission 55299523 /
episode 90473746). Everything in *this* file is ours.

What the base route does, and what it leaves on the table
---------------------------------------------------------
v22 is a frozen 719-step action route plus two reactive touches: identity-free
weed repair, and re-ranking the SELL orders it already emits by price impact.
Profiling it (`research/codex_findings/V22_PROFILE.md`) shows three gaps, all of
which come from the route being open-loop:

1. **It only reorders sells, never resizes them.** The quantities are frozen, so
   when the opponent has already crushed a price the route sells into the floor
   anyway, and when the town has drained a market it under-sells a good price.
2. **It leaves market-order slots empty.** The queue allows 10 orders per turn
   and the route rarely uses them all. Empty slots are free money: market orders
   cost no unit actions.
3. **It can strand stock at the buzzer.** The episode reward is recorded at
   `episodeSteps - 2` and unsold inventory scores zero.

Our layer only ever *appends* into slots the route left empty. It never removes,
resizes or reorders anything the route emitted. That matters: the route's later
steps assume the shed state its earlier steps produced, and Codex found that
rewriting its existing slots makes it play worse. Appending is strictly additive
— it converts stock the route was going to waste into cash, and nothing else.
"""

import os
import sys

try:
    _ROOT = os.path.dirname(os.path.abspath(__file__))
except NameError:                      # Kaggle exec's the file without __file__
    _ROOT = os.getcwd()
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import v22_route  # noqa: E402

MAX_ORDERS = 10
SHED_CAPACITY = 100
TURNS_PER_DAY = 24
EPISODE_STEPS = 720
# Reward is recorded two steps before the end, and the final end-of-day shed drop
# happens after that, so trading effectively stops here.
LAST_TRADING_STEP = EPISODE_STEPS - 2

PRODUCTS = list(v22_route._MARKET_PARAMS)


def _shed(obs):
    private = v22_route._get(obs, "private", {}) or {}
    return v22_route._get(private, "shed", {}) or {}


def _carried(obs):
    """Units sitting in farmer/hand inventories, which land in the shed tonight."""
    private = v22_route._get(obs, "private", {}) or {}
    total = 0
    for inv in (v22_route._get(private, "inventories", []) or []):
        for item, n in (inv or {}).items():
            if item in PRODUCTS:
                total += int(n or 0)
    return total


def _already_selling(market, item):
    n = 0
    for order in market:
        if v22_route._is_sell(order) and str(order[1]) == item:
            try:
                n += max(0, int(order[2]))
            except (TypeError, ValueError):
                pass
    return n


def _sale_value(item, qty, inventory):
    """Exact proceeds for selling `qty` now — the price curve is deterministic."""
    total = 0
    inv = int(inventory)
    for _ in range(int(qty)):
        price = v22_route._market_price(item, inv)
        total += price
        if price > v22_route._PRICE_FLOOR:
            inv += 1
    return total


def _qty_above(item, have, inventory, floor):
    """Largest n <= have where every unit still fetches at least `floor`."""
    inv, n = int(inventory), 0
    while n < have:
        price = v22_route._market_price(item, inv)
        if price < floor:
            break
        n += 1
        if price > v22_route._PRICE_FLOOR:
            inv += 1
    return n


def _augment(obs, action):
    """Append opportunistic sells into slots the route left empty."""
    market = list(action.get("market") or [])
    free = MAX_ORDERS - len(market)
    if free <= 0:
        return action

    step = int(v22_route._get(obs, "step", 0) or 0)
    shed = _shed(obs)
    inventory = v22_route._get(
        v22_route._get(obs, "market", {}) or {}, "inventory", {}) or {}

    held = sum(int(v or 0) for v in shed.values())
    endgame = step >= LAST_TRADING_STEP - TURNS_PER_DAY // 2
    # Anything harvested today joins the shed tonight; if that overflows, the
    # excess is silently discarded.
    overflow = max(0, held + _carried(obs) - int(SHED_CAPACITY * 0.9))

    # Overflow relief was tried and measured *worse* (0/16 against the base
    # route, $108k vs $113k). Selling early to protect the shed still perturbs
    # the shed state the route's later steps assume, and drags the price down
    # ahead of the route's own planned sales. Only the endgame sweep survives,
    # because by then there is no later step left to disturb.
    if not endgame:
        return action

    candidates = []
    for item in PRODUCTS:
        spare = int(shed.get(item, 0) or 0) - _already_selling(market, item)
        if spare <= 0:
            continue
        inv = int(v22_route._get(inventory, item, 10000) or 0)
        if endgame:
            qty = spare                      # unsold stock scores exactly zero
        else:
            # Only shed what we must, and shed the units that are worth least
            # to hold — never dump a premium good to relieve pressure a staple
            # can relieve just as well.
            qty = min(spare, overflow)
            qty = max(qty, 0)
        if qty <= 0:
            continue
        candidates.append((_sale_value(item, qty, inv), item, qty))

    if not candidates:
        return action

    # Highest-value orders first: the queue is processed in order and truncated.
    candidates.sort(reverse=True)
    for value, item, qty in candidates[:free]:
        market.append(["SELL", item, int(qty)])

    action = dict(action)
    action["market"] = market[:MAX_ORDERS]
    return action


def agent(obs):
    try:
        action = v22_route.agent(obs)
        return _augment(obs, action)
    except Exception:
        # Never let our layer break a route that would otherwise have played.
        try:
            return v22_route.agent(obs)
        except Exception:
            farm = v22_route._farm(obs, v22_route._seat(obs))
            return {
                "farmer": ["PASS"],
                "hands": [["PASS"] for _ in (v22_route._get(farm, "hands", []) or [])],
                "market": [],
            }


def _kaggle_submission_entrypoint(obs):
    """Must remain the last callable defined in this module."""
    return agent(obs)
