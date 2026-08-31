"""Adaptive counter: a replay-derived anti-meta route plus market safeguards.

DERIVATIVE WORK — see ATTRIBUTION.md. ``kaggriculture_adaptive_route.py`` transcribes the
winning seat of user-supplied public episode 90635995. Its 100-tile production
basin differs from the public v22 route on more than 600 turns. The base also
retains attributed weed-repair and price-impact mechanisms.

This wrapper uses market slots the base leaves empty, but only during terminal
liquidation. Earlier augmentation was measured worse because changing shed
state invalidates later open-loop assumptions. Runtime behavior never inspects
opponent names, team ids, submission ids, episode ids, or private opponent
state.
"""

import os
import sys

try:
    _ROOT = os.path.dirname(os.path.abspath(__file__))
except NameError:                      # Kaggle exec's the file without __file__
    _ROOT = os.getcwd()
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import kaggriculture_adaptive_route as adaptive_route  # noqa: E402

MAX_ORDERS = 10
TURNS_PER_DAY = 24
EPISODE_STEPS = 720
# Reward is recorded two steps before the end, and the final end-of-day shed drop
# happens after that, so trading effectively stops here.
LAST_TRADING_STEP = EPISODE_STEPS - 2

PRODUCTS = list(adaptive_route._MARKET_PARAMS)


def _shed(obs):
    private = adaptive_route._get(obs, "private", {}) or {}
    return adaptive_route._get(private, "shed", {}) or {}


def _already_selling(market, item):
    n = 0
    for order in market:
        if adaptive_route._is_sell(order) and str(order[1]) == item:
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
        price = adaptive_route._market_price(item, inv)
        total += price
        if price > adaptive_route._PRICE_FLOOR:
            inv += 1
    return total


def _augment(obs, action):
    """Append opportunistic sells into slots the route left empty."""
    market = list(action.get("market") or [])
    free = MAX_ORDERS - len(market)
    if free <= 0:
        return action

    step = int(adaptive_route._get(obs, "step", 0) or 0)
    shed = _shed(obs)
    inventory = adaptive_route._get(
        adaptive_route._get(obs, "market", {}) or {}, "inventory", {}) or {}

    endgame = step >= LAST_TRADING_STEP - TURNS_PER_DAY // 2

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
        inv = int(adaptive_route._get(inventory, item, 10000) or 0)
        qty = spare                          # unsold stock scores exactly zero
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
    action = adaptive_route.agent(obs)
    try:
        return _augment(obs, action)
    except (AttributeError, IndexError, KeyError, TypeError, ValueError, OverflowError):
        # Preserve the already-computed route action when only the optional
        # liquidation layer encounters malformed observation data.
        return action


def _kaggle_submission_entrypoint(obs):
    """Must remain the last callable defined in this module."""
    return agent(obs)
