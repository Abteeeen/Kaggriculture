"""Harvested-route agent with a reactive shell.

The route in `route_data.py` is a season lifted out of a public replay by
`tools/harvest_route.py` — see that file for full provenance. Replaying a
recording gets you a strong farm for free, but a recording is blind: it cannot
see weeds it did not expect, a hand it did not get, or a market the opponent has
already crushed. This shell handles exactly those cases and nothing else.

Every correction here is one we measured on the live ladder (see
`strategy/LOSSES.md`), not a guess:

1. **Hand alignment.** The recorded turn assumes the hand count that game had.
   If we hired fewer, the surplus entries are dropped; if more, they PASS. A
   mismatched `hands` list silently voids actions.

2. **Weed repair.** If the unit is standing on a weed the recording did not
   anticipate, DIG instead of the recorded op — the recorded op would no-op on a
   weed tile anyway, so this is free.

3. **Premium floor guard.** All three of the base route's ladder losses came from
   dumping wool into the $1 floor (18-40 units, against opponents who dumped
   4-21) — ~$27/unit across 115 units, essentially the whole deficit. Orders for
   steep-curve goods are trimmed where the tail would price below the guard.

4. **Steep-curve goods sell first.** Wool and melon use `sq` glut curves, the
   sharpest in the game. In a mirror both sides dump the same product on the same
   turn, and the queue is processed in order — going second means the floor.

5. **Endgame liquidation.** Reward is recorded at `episodeSteps - 2`, and the
   final shed drop happens after it, so anything unsold scores zero. The base
   route stranded $260-528 of wheat in each of its three losses — more than the
   deficit in one of them.

Deliberately NOT done: resizing or reordering the route's non-premium orders, or
selling early to relieve shed pressure. That was measured at 0/16 against the
base route — the recording's later turns assume the shed its earlier turns
produced, and perturbing it mid-season is worse than the leak it fixes.
"""

import os
import sys

try:
    _ROOT = os.path.dirname(os.path.abspath(__file__))
except NameError:                      # Kaggle exec's the file without __file__
    _ROOT = os.getcwd()
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

import math                                                     # noqa: E402
from route_data import ACTIONS, PROVENANCE                       # noqa: E402,F401

MAX_ORDERS = 10
TURNS_PER_DAY = 24
LAST_TRADING_STEP = 720 - 2
PRICE_FLOOR = 1

MARKET_PARAMS = {
    "WHEAT":      {"base":  25, "I0": 10000, "T": 400, "below_func": "sqrt",   "below_target": 0.80, "above_func": "log",    "above_target": 0.20},
    "CARROT":     {"base":  35, "I0": 10000, "T": 450, "below_func": "log",    "below_target": 0.20, "above_func": "sqrt",   "above_target": 0.70},
    "TOMATO":     {"base":  60, "I0": 10000, "T": 200, "below_func": "linear", "below_target": 0.40, "above_func": "sqrt",   "above_target": 0.60},
    "STRAWBERRY": {"base": 120, "I0": 10000, "T": 100, "below_func": "sqrt",   "below_target": 0.70, "above_func": "linear", "above_target": 1.60},
    "MELON":      {"base": 250, "I0": 10000, "T": 300, "below_func": "log",    "below_target": 0.20, "above_func": "sq",     "above_target": 3.60},
    "EGG":        {"base":  50, "I0": 10000, "T": 332, "below_func": "linear", "below_target": 0.40, "above_func": "log",    "above_target": 0.20},
    "MILK":       {"base": 160, "I0": 10000, "T": 122, "below_func": "sqrt",   "below_target": 0.60, "above_func": "linear", "above_target": 1.60},
    "WOOL":       {"base": 200, "I0": 10000, "T": 105, "below_func": "log",    "below_target": 0.20, "above_func": "sq",     "above_target": 3.20},
    "FERTILIZER": {"base": 100, "I0": 10000, "T": 200, "below_func": "linear", "below_target": 0.40, "above_func": "linear", "above_target": 0.40},
}
PRODUCTS = list(MARKET_PARAMS)
GUARDED = ("WOOL", "MELON", "MILK", "STRAWBERRY")
PRICE_GUARD = 0.35
STEEPNESS = {"sq": 3, "linear": 2, "sqrt": 1, "log": 0, "log10": 0}


def _get(value, key, default=None):
    if isinstance(value, dict):
        return value.get(key, default)
    return getattr(value, key, default)


def _shape(name, x):
    x = max(0.0, x)
    if name == "linear":
        return x
    if name == "sq":
        return x * x
    if name == "sqrt":
        return math.sqrt(x)
    if name in ("log", "log10"):
        return math.log(1.0 + x) if name == "log" else math.log10(1.0 + x)
    return x


def price_at(item, inventory):
    p = MARKET_PARAMS.get(item)
    if not p:
        return 0
    base, i0, t = p["base"], p["I0"], p["T"]
    if inventory < i0:
        amp = p["below_target"] * base / _shape(p["below_func"], t)
        val = base + amp * _shape(p["below_func"], i0 - inventory)
    else:
        amp = p["above_target"] * base / _shape(p["above_func"], t)
        val = base - amp * _shape(p["above_func"], inventory - i0)
    return max(PRICE_FLOOR, int(round(val)))


def _seat(obs):
    try:
        return int(_get(obs, "player", 0) or 0)
    except (TypeError, ValueError):
        return 0


def _farm(obs):
    farms = _get(obs, "farms", []) or []
    seat = _seat(obs)
    return farms[seat] if seat < len(farms) else {}


def _is_sell(o):
    return (isinstance(o, (list, tuple)) and len(o) >= 3
            and o[0] == "SELL" and o[1] in MARKET_PARAMS)


def _align_hands(action, farm):
    """The recording assumes the hand count that game had; ours may differ."""
    have = len(_get(farm, "hands", []) or [])
    hands = list(action.get("hands") or [])
    if len(hands) > have:
        hands = hands[:have]
    while len(hands) < have:
        hands.append(["PASS"])
    action["hands"] = hands
    return action


def _tile(farm, pos):
    try:
        return (_get(farm, "tiles", []) or [])[int(pos[1])][int(pos[0])]
    except Exception:                                            # noqa: BLE001
        return None


def _repair_weeds(action, farm):
    """A recorded op no-ops on an unexpected weed; clearing it is strictly better."""
    units = [("farmer", _get(farm, "farmer", None))]
    for i, pos in enumerate(_get(farm, "hands", []) or []):
        units.append((i, pos))
    for key, pos in units:
        if not pos:
            continue
        tile = _tile(farm, pos)
        if not (isinstance(tile, dict) and tile.get("kind") == "WEED"):
            continue
        if key == "farmer":
            op = action.get("farmer") or ["PASS"]
            if op and op[0] in ("PASS", "WATER", "HARVEST", "PLANT", "FERTILIZE"):
                action["farmer"] = ["DIG"]
        else:
            hands = action.get("hands") or []
            if key < len(hands):
                op = hands[key] or ["PASS"]
                if op and op[0] in ("PASS", "WATER", "HARVEST", "PLANT", "FERTILIZE"):
                    hands[key] = ["DIG"]
    return action


def _race_key(item):
    p = MARKET_PARAMS.get(item) or {}
    return (STEEPNESS.get(p.get("above_func"), 0),
            float(p.get("above_target", 0) or 0))


def _trade(obs, action):
    market = list(action.get("market") or [])
    inv_map = _get(_get(obs, "market", {}) or {}, "inventory", {}) or {}
    inv = {p: int(_get(inv_map, p, 10000) or 0) for p in PRODUCTS}
    step = int(_get(obs, "step", 0) or 0)
    endgame = step >= LAST_TRADING_STEP - TURNS_PER_DAY // 2

    if not endgame and os.environ.get("HARVEST_GUARD", "1") == "1":
        trimmed = []
        for o in market:
            if not _is_sell(o) or str(o[1]) not in GUARDED:
                trimmed.append(o)
                continue
            item = str(o[1])
            try:
                want = max(0, int(o[2]))
            except (TypeError, ValueError):
                trimmed.append(o)
                continue
            floor = MARKET_PARAMS[item]["base"] * PRICE_GUARD
            stock, keep = inv.get(item, 10000), 0
            while keep < want and price_at(item, stock) >= floor:
                keep += 1
                stock += 1
            if keep > 0:
                trimmed.append([o[0], item, keep])
        market = trimmed

    # Steepest glut curves first: in a mirror, going second means the floor.
    if os.environ.get("HARVEST_REORDER", "1") == "1":
      sells = sorted([o for o in market if _is_sell(o)],
                     key=lambda o: _race_key(str(o[1])), reverse=True)
      it = iter(sells)
      market = [next(it) if _is_sell(o) else o for o in market]

    if endgame:
        free = MAX_ORDERS - len(market)
        if free > 0:
            shed = _get(_get(obs, "private", {}) or {}, "shed", {}) or {}
            queued = {}
            for o in market:
                if _is_sell(o):
                    try:
                        queued[str(o[1])] = queued.get(str(o[1]), 0) + max(0, int(o[2]))
                    except (TypeError, ValueError):
                        pass
            extra = []
            for item in PRODUCTS:
                spare = int(_get(shed, item, 0) or 0) - queued.get(item, 0)
                if spare > 0:
                    extra.append((price_at(item, inv.get(item, 10000)) * spare, item, spare))
            extra.sort(reverse=True)
            market = market + [["SELL", i, int(q)] for _v, i, q in extra[:free]]

    action["market"] = market[:MAX_ORDERS]
    return action


def agent(obs):
    farm = _farm(obs)
    try:
        step = int(_get(obs, "step", 0) or 0)
        step = min(max(0, step), len(ACTIONS) - 1)
        recorded = ACTIONS[step]
        action = {"farmer": list(recorded.get("farmer") or ["PASS"]),
                  "hands": [list(h) for h in (recorded.get("hands") or [])],
                  "market": [list(m) for m in (recorded.get("market") or [])]}
        action = _align_hands(action, farm)
        if os.environ.get("HARVEST_WEEDS", "1") == "1":
            action = _repair_weeds(action, farm)
        return _trade(obs, action)
    except Exception:                                            # noqa: BLE001
        return {"farmer": ["PASS"],
                "hands": [["PASS"] for _ in (_get(farm, "hands", []) or [])],
                "market": []}


def _kaggle_submission_entrypoint(obs):
    """Must remain the last callable defined in this module."""
    return agent(obs)
