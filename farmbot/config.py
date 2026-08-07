"""Tunable parameters.

Every number here is a strategy choice rather than a game rule, and most of them
interact (a bigger herd needs more wheat tiles, which needs more hands, which
costs money that would otherwise buy melon seed). They are read from the
environment so ``tools/sweep.py`` can search them without editing code:

    FARMBOT_HERD_SLACK=8 python tools/arena.py farmbot starter --games 10
"""

import os


def _f(name, default):
    try:
        return float(os.environ.get("FARMBOT_" + name, default))
    except (TypeError, ValueError):
        return float(default)


def _i(name, default):
    return int(_f(name, default))


# --- livestock ------------------------------------------------------------
# Heads we are willing to feed beyond what our own wheat tiles produce
# (~0.8 units/tile/day). Bought wheat climbs from $25 past $50 as our own
# purchases drain the market, so an over-sized herd converts the bank into feed.
HERD_SLACK = _i("HERD_SLACK", 10)
# Cash held back per head so the herd never misses a feed; two missed feeds and
# the animal escapes permanently.
FEED_RESERVE_BASE = _f("FEED_RESERVE_BASE", 150)
FEED_PER_HEAD = _f("FEED_PER_HEAD", 90)
# Days of feed kept in the shed before we will sell wheat. Measured: hoarding
# feed is expensive. Holding 1.5 days' worth costs ~$6k of mean score versus
# holding none, because cash tied up in wheat is cash not compounding into
# melon seed. The flat +10 floor in agent.py is enough to stop starvation, and
# plan_purchases still tops the buffer up every turn.
FEED_BUFFER_DAYS = _f("FEED_BUFFER_DAYS", 2.0)
FEED_KEEP_DAYS = _f("FEED_KEEP_DAYS", 0.0)

# --- labour ---------------------------------------------------------------
MAX_HANDS = _i("MAX_HANDS", 14)
# Actions a job costs including the walk to reach it; drives how many hands the
# day's work justifies.
JOB_ACTION_COST = _f("JOB_ACTION_COST", 1.9)
HIRE_BUDGET_FRAC = _f("HIRE_BUDGET_FRAC", 0.06)
HIRE_BUDGET_FLOOR = _f("HIRE_BUDGET_FLOOR", 120)

# --- land -----------------------------------------------------------------
# Idle tiles grow weeds that then cost an action each to clear, so a quadrant is
# only worth buying when the farm we already own is fully worked.
LAND_MAX_EMPTY = _i("LAND_MAX_EMPTY", 8)
LAND_MAX_WEEDS = _i("LAND_MAX_WEEDS", 6)

# --- market ---------------------------------------------------------------
# Fraction of base price below which we would rather hold a unit than sell it.
RESERVE_PREMIUM = _f("RESERVE_PREMIUM", 0.45)   # strawberry, melon, milk, wool
RESERVE_STAPLE = _f("RESERVE_STAPLE", 0.55)     # wheat, carrot, tomato, egg

# Fraction of the 100-item shed at which we start force-selling. Harvest only
# reaches the shed at end of day and overflow is silently discarded, so holding
# stock for a better price costs real produce once the shed is near full.
SHED_PRESSURE_FRAC = _f("SHED_PRESSURE_FRAC", 0.88)

# --- routing --------------------------------------------------------------
# Dollars of job value a unit will give up per tile walked.
TRAVEL_COST = _f("TRAVEL_COST", 55)
