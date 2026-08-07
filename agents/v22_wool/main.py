"""v22 route with two targeted fixes for its only observed losses.

DERIVATIVE WORK — see ATTRIBUTION.md. `v22_route.py` is an unmodified public
notebook artifact. Everything in this file is ours.

Why this exists
---------------
The base route is 35W-3L-3T on the live ladder. All three losses were tiny
(-$3,270, -$2,808, -$321) and, on inspection, share one cause.

In every loss the opponent was running the *same* route: identical units sold of
every product (WHEAT 316, STRAWBERRY 197, MELON 72, MILK 78, WOOL 115,
FERTILIZER 208). In a mirror like that the farming is a wash and the game is
decided entirely at the order book. The whole deficit was **wool**:

    loss 1   our wool $96/unit   theirs $123/unit   we dumped 18 at the $1 floor, they dumped 4
    loss 2   our wool $79/unit   theirs $101/unit   we dumped 40 at the floor,   they dumped 21

115 wool x the $27 gap is $3,105, which is essentially the entire $3,270 loss.

Wool uses an `sq` glut curve with `above_target` 3.20 — the second steepest in
the game. Both clones dump wool at the same time, so **whoever's order is
processed first takes the top of the curve and leaves the other at the floor.**
The base route ranks its sell slots by its own price impact, which does not
account for that race.

Two changes, both minimal:

1. **Steep-curve goods jump the queue.** Only the *order* of the route's existing
   SELL slots changes — the same mechanic the route already uses, so quantities,
   timing and every non-sell order are untouched.
2. **Endgame liquidation.** Stock left in the shed at the buzzer scores zero. The
   route stranded wheat worth $288 / $260 / $528 in the three losses — more than
   the deficit in the $321 game.

Deliberately NOT changed: everything else. An earlier experiment that resized
the route's sell orders to relieve shed pressure measured worse (0/16), because
the route's later steps assume the shed state its earlier steps produced.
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
TURNS_PER_DAY = 24
LAST_TRADING_STEP = 720 - 2
PRODUCTS = list(v22_route._MARKET_PARAMS)

# How badly a product punishes selling second. `sq` is the steepest curve in the
# game, then `linear`, then `sqrt`; `log` barely moves at any volume.
_STEEPNESS = {"sq": 3, "linear": 2, "sqrt": 1, "log": 0, "log10": 0}


def _race_priority(item):
    """Higher = lose more by letting the opponent sell this first."""
    p = v22_route._MARKET_PARAMS.get(item) or {}
    shape = _STEEPNESS.get(p.get("above_func"), 0)
    return shape * 10_000 + float(p.get("above_target", 0) or 0) * 1_000


def _order_sells_by_race(obs, action):
    """Re-rank only the SELL slots, steepest-curve goods first.

    Same mechanism the route already applies, with a different key: it ranks by
    its own price impact, which is blind to the fact that a mirror opponent is
    about to sell the same wool into the same book on the same turn.
    """
    action = v22_route._copy_action(action)
    market = list(action.get("market") or [])
    rows = [(_race_priority(str(o[1])), v22_route._impact_score(obs, o), -i, list(o))
            for i, o in enumerate(market) if v22_route._is_sell(o)]
    if len(rows) < 2:
        return action
    rows.sort(reverse=True)
    ranked = iter(r[3] for r in rows)
    action["market"] = [next(ranked) if v22_route._is_sell(o) else o for o in market]
    return action


def _liquidate(obs, action):
    """Append sells for anything still in the shed at the buzzer, into free slots."""
    market = list(action.get("market") or [])
    free = MAX_ORDERS - len(market)
    if free <= 0:
        return action
    if int(v22_route._get(obs, "step", 0) or 0) < LAST_TRADING_STEP - TURNS_PER_DAY // 2:
        return action

    shed = v22_route._get(v22_route._get(obs, "private", {}) or {}, "shed", {}) or {}
    inv = v22_route._get(v22_route._get(obs, "market", {}) or {}, "inventory", {}) or {}
    queued = {}
    for o in market:
        if v22_route._is_sell(o):
            try:
                queued[str(o[1])] = queued.get(str(o[1]), 0) + max(0, int(o[2]))
            except (TypeError, ValueError):
                pass

    extra = []
    for item in PRODUCTS:
        spare = int(shed.get(item, 0) or 0) - queued.get(item, 0)
        if spare > 0:
            extra.append((v22_route._market_price(item, int(v22_route._get(inv, item, 10000) or 0)) * spare,
                          item, spare))
    if not extra:
        return action
    extra.sort(reverse=True)
    action = dict(action)
    action["market"] = (market + [["SELL", i, int(q)] for _v, i, q in extra[:free]])[:MAX_ORDERS]
    return action


FLOOR_GUARD = ("WOOL", "MELON")      # the two `sq` curves
MIN_PRICE = 8                        # below this a unit is barely worth the slot


def _trim_floor_sales(obs, action):
    """Stop dumping steep-curve goods into the $1 floor.

    In both large losses we sold 18 and 40 wool at the floor while the opponent
    sold 4 and 21. A unit sold at $1 is value thrown away *and* the engine does
    not even add it to market inventory, so it does not help the price recover.
    Holding it costs nothing: the town drains wool ~20/day, so the price climbs
    back, and anything still unsold is swept by `_liquidate` at the buzzer.

    Only the tail of an order below the floor is trimmed — the profitable part
    still executes on the route's own schedule, so the shed state the later
    route steps assume is preserved.
    """
    action = v22_route._copy_action(action)
    market = list(action.get("market") or [])
    inv = v22_route._get(v22_route._get(obs, "market", {}) or {}, "inventory", {}) or {}
    if int(v22_route._get(obs, "step", 0) or 0) >= LAST_TRADING_STEP - TURNS_PER_DAY // 2:
        return action                # at the buzzer, $1 still beats $0

    out = []
    for o in market:
        if not v22_route._is_sell(o) or str(o[1]) not in FLOOR_GUARD:
            out.append(o)
            continue
        item = str(o[1])
        try:
            want = max(0, int(o[2]))
        except (TypeError, ValueError):
            out.append(o)
            continue
        stock = int(v22_route._get(inv, item, 10000) or 0)
        keep = 0
        while keep < want and v22_route._market_price(item, stock) >= MIN_PRICE:
            keep += 1
            stock += 1
        if keep > 0:
            out.append([o[0], item, keep])
    action["market"] = out
    return action


def agent(obs):
    try:
        action = v22_route.agent(obs)
        action = _trim_floor_sales(obs, action)
        return _liquidate(obs, _order_sells_by_race(obs, action))
    except Exception:
        try:
            return v22_route.agent(obs)          # never break a working route
        except Exception:
            farm = v22_route._farm(obs, v22_route._seat(obs))
            return {"farmer": ["PASS"],
                    "hands": [["PASS"] for _ in (v22_route._get(farm, "hands", []) or [])],
                    "market": []}


def _kaggle_submission_entrypoint(obs):
    """Must remain the last callable defined in this module."""
    return agent(obs)
