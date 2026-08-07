"""A plausible naive opponent: farms competently, sells everything immediately.

This is the agent most competitors will write first, and it is a far more useful
sparring partner than `starter` — it exercises the market-depth question that
decides the game. It uses the same job/routing machinery as farmbot so the only
difference under test is the *trading* policy.

    python tools/arena.py farmbot baselines/dumper.py --games 10
"""

import os
import sys

try:
    _ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
except NameError:
    _ROOT = os.getcwd()
for _p in (_ROOT, os.path.join(_ROOT, "..")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from farmbot.constants import PRODUCTS                       # noqa: E402
from farmbot.jobs import enumerate_jobs                      # noqa: E402
from farmbot.planner import (                                # noqa: E402
    assign_tile_targets, desired_mix, plan_hires, plan_purchases,
)
from farmbot.routing import assign_actions                   # noqa: E402

_STATE = {}


def dumper_agent(obs, config=None):
    player = int(obs.get("player", 0))
    state = _STATE.setdefault(player, {"claims": {}, "day": -1})

    farms = obs.get("farms") or []
    if not farms or player >= len(farms):
        return {"farmer": ["PASS"], "hands": [], "market": []}

    farm = farms[player]
    private = obs.get("private") or {}
    day = int(obs.get("day", 0))
    hour = int(obs.get("hour", 0))
    step = int(obs.get("step", day * 24 + hour))

    if state["day"] != day:
        state["day"] = day
        state["claims"] = {}

    n_locked = sum(1 for row in farm["tiles"] for t in row if t == "LOCKED")
    mix = desired_mix(100 - n_locked, day)
    plan = {"tile_targets": assign_tile_targets(farm, mix, private)}
    jobs = enumerate_jobs(farm, private, day, step, plan)

    # The whole point: no reserve price, no metering, no feed reserve.
    shed = dict(private.get("shed", {}) or {})
    orders = [["SELL", item, int(shed[item])]
              for item in PRODUCTS if int(shed.get(item, 0) or 0) > 0]
    orders = orders[:4]
    orders.extend(plan_purchases(obs, farm, private, mix, jobs))
    orders.extend([["HIRE"]] * plan_hires(farm, jobs, hour))
    orders = orders[:10]

    farmer_action, hand_actions = assign_actions(farm, private, jobs, state,
                                                 hour=hour)
    return {"farmer": farmer_action, "hands": hand_actions, "market": orders}


def agent(obs, config=None):
    """Entry point — must stay the last callable in this module."""
    return dumper_agent(obs, config)
