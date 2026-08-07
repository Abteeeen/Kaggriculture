"""Strategic layer: what the farm should look like, and what to buy to get there.

The core insight driving the target mix is that every premium market is shallow.
Selling 2 strawberries a day realises ~$196 each; selling 20 a day realises ~$15
each. So the winning portfolio is *broad* — saturate each premium market at its
sustainable rate, then pour every remaining tile into eggs, whose price barely
moves no matter how much you dump (log curve, above_target 0.20).
"""

import math

from .constants import (
    ANIMALS, CROPS, LAND_PRICES, MARKET_PARAMS, quadrant_of, shed_access_tiles,
)
from . import config
from .market import affordable_qty, price_at, wheat_purchase_price

# Target compositions straight out of the two-constraint optimiser in
# tools/analyze.py, which solves for the mix under both a tile cap and an action
# budget. Which constraint binds flips as the farm grows, and so does the answer:
#
#   25 tiles  -> land is scarce, labour idle. Spend every tile on the highest
#                value-per-tile assets: melons and a small premium herd.
#   50 tiles  -> strawberries become affordable in bulk.
#   100 tiles -> premium markets are saturated, so the remaining tiles go to
#                geese, whose egg price is the only one that survives volume.
#
# The counts are deliberately *not* a smooth scaling of one table — a 25-tile
# farm that plants a scaled-down version of the 100-tile mix wastes its land.
TARGET_MIX_SMALL = [        # <= 30 tiles
    ("MELON", 9), ("WHEAT", 8), ("SHEEP", 3), ("COW", 3), ("GOOSE", 2),
]
TARGET_MIX_MID = [          # <= 60 tiles
    ("MELON", 9), ("SHEEP", 5), ("COW", 4), ("STRAWBERRY", 14),
    ("WHEAT", 8), ("GOOSE", 3), ("TOMATO", 4), ("CARROT", 3),
]
TARGET_MIX_FULL = [         # all four quadrants
    ("MELON", 10), ("SHEEP", 6), ("COW", 4), ("STRAWBERRY", 22),
    ("WHEAT", 12), ("GOOSE", 26), ("TOMATO", 13), ("CARROT", 7),
]

# Order in which limited cash is committed. This is *not* the same as value per
# tile: with $3000 on day 0 what matters is return per dollar and how fast it
# comes back. A melon seed costs $80 and returns ~$1400 on day 10; a sheep costs
# $500, needs a wheat every day from the moment it is placed, and pays out over
# three weeks. Buying livestock first is how the opening starves — the flock eats
# the seed money before the first harvest lands.
ACQUISITION_ORDER = ["MELON", "WHEAT", "SHEEP", "COW", "STRAWBERRY",
                     "GOOSE", "TOMATO", "CARROT"]

ANIMAL_STRUCTURE = {name: ad["structure"] for name, ad in ANIMALS.items()}

# Land: NE $1000, SW $2000, SE $4000. A goose placed with `d` days left returns
# roughly 2 x (d - 4) eggs, so a quadrant bought late cannot repay its stocking
# cost — hence the day floors. The buffers keep enough cash to actually fill the
# new ground with livestock rather than leaving it fallow.
LAND_MIN_DAYS_LEFT = [11, 9, 7]
LAND_STOCK_BUFFER = [400, 900, 1500]


# Days before season end after which a new planting cannot mature.
CROP_LAST_PLANT_DAY = {}
for _c, _cd in CROPS.items():
    if _cd["ongoing"]:
        _span = _cd["first_yield_day"] + _cd["interval"] * (_cd["max_yield"] - 1)
    else:
        _span = _cd["max_yield_day"]
    CROP_LAST_PLANT_DAY[_c] = 29 - _span
ANIMAL_LAST_BUY_DAY = {name: 28 - ad["first_yield_day"] for name, ad in ANIMALS.items()}


def desired_mix(n_unlocked, day):
    """Target counts of each asset for the land we currently own.

    Entries whose planting window has closed are zeroed: a strawberry sown after
    day 13 never reaches its first yield, so the tile is better left for wheat or
    a goose. Existing stock is untouched — only new acquisition stops.
    """
    if n_unlocked > 60:
        table = TARGET_MIX_FULL
    elif n_unlocked > 30:
        table = TARGET_MIX_MID
    else:
        table = TARGET_MIX_SMALL

    total = sum(n for _, n in table)
    scale = min(1.0, n_unlocked / float(total)) if total else 0.0
    mix = {}
    for name, n in table:
        target = int(round(n * scale))
        if name in CROPS and day > CROP_LAST_PLANT_DAY[name]:
            target = 0
        if name in ANIMALS and day > ANIMAL_LAST_BUY_DAY[name]:
            target = 0        # existing animals stay; we just stop buying more
        mix[name] = target

    # Anything the calendar has closed off frees tiles for whatever is still
    # plantable — late in the game that means fast staples. Livestock is
    # deliberately *not* topped up here: every extra head is another wheat a day
    # for the rest of the season, and an over-sized flock starves.
    spare = n_unlocked - sum(mix.values())
    if spare > 0:
        for name in ("WHEAT", "CARROT"):
            if name not in mix or day > CROP_LAST_PLANT_DAY[name]:
                continue
            room = min(spare, 20)
            mix[name] += room
            spare -= room
            if spare <= 0:
                break
    return mix


TARGET_MIX_FULL_MAP = dict(TARGET_MIX_FULL)


def census(farm, board_size=10):
    """What we currently have, counted as mix entries."""
    have = {k: 0 for k in list(CROPS) + list(ANIMALS)}
    structures = {"COOP": 0, "PASTURE": 0}
    empty, weeds, locked = [], [], 0
    for y in range(board_size):
        for x in range(board_size):
            tile = farm["tiles"][y][x]
            if tile == "LOCKED":
                locked += 1
            elif tile is None:
                empty.append((x, y))
            elif tile.get("kind") == "WEED":
                weeds.append((x, y))
            elif tile.get("kind") == "PLANT":
                have[tile["crop"]] = have.get(tile["crop"], 0) + 1
            elif tile.get("animal"):
                have[tile["animal"]] = have.get(tile["animal"], 0) + 1
            elif tile.get("kind") in structures:
                structures[tile["kind"]] += 1
    return have, structures, empty, weeds, locked


def _tile_sort_key(pos, board_size):
    """Animals want to be near the shed (daily wheat runs); crops can sit out wide."""
    half = board_size / 2.0
    return abs(pos[0] - half + 0.5) + abs(pos[1] - half + 0.5)


def assign_tile_targets(farm, mix, private, board_size=10):
    """Decide what each empty tile should become. Returns {(x, y): target}."""
    have, structures, empty, weeds, _ = census(farm, board_size)
    shed = dict(private.get("shed", {}) or {})

    # Structures already built but empty count toward their animal's target only
    # once an animal is on the way; treat them as capacity, not as fulfilment.
    deficits = []
    for name, target in mix.items():
        gap = target - have.get(name, 0)
        if gap <= 0:
            continue
        if name in ANIMALS:
            # Only build what we can plausibly fill.
            built = structures.get(ANIMAL_STRUCTURE[name], 0)
            gap = max(0, gap - built)
        deficits.append((name, gap))

    # Animals first and nearest the shed, then premium crops, then staples.
    order = {name: i for i, name in enumerate(ACQUISITION_ORDER)}
    deficits.sort(key=lambda kv: order.get(kv[0], 99))

    candidates = sorted(empty, key=lambda p: _tile_sort_key(p, board_size))
    targets = {}
    ci = 0
    for name, gap in deficits:
        want = ANIMAL_STRUCTURE[name] if name in ANIMALS else name
        for _ in range(gap):
            if ci >= len(candidates):
                break
            targets[candidates[ci]] = want
            ci += 1

    # Weeds sitting on land we want back are worth clearing.
    for pos in weeds:
        targets.setdefault(pos, "CLEAR")
    return targets


HIRES_PER_TURN = 4          # each HIRE consumes one of the 10 market-order slots


def plan_hires(farm, jobs, hour, turns_per_day=24, max_hands=None, budget_frac=None):
    """How many hands to hire right now.

    Hiring is astonishingly cheap (fib: 1, 1, 2, 3, 5, 8, 13, ...) — 10 hands
    cost $143 for the day, which buys 240 extra actions. The binding constraint
    is work available, not money, until roughly the 14th hand.

    Each HIRE is a separate market order, so a big hiring day has to be spread
    over the first few turns or it crowds the queue out.
    """
    max_hands = config.MAX_HANDS if max_hands is None else max_hands
    budget_frac = config.HIRE_BUDGET_FRAC if budget_frac is None else budget_frac
    if hour > 3:
        return 0
    have = len(farm.get("hands", []))
    turns_left = max(1, turns_per_day - hour)
    work = sum(1 for _ in jobs)
    # Each job costs roughly one action plus one move to reach it.
    want_units = int(math.ceil(work * config.JOB_ACTION_COST / turns_left))
    want_hands = max(0, min(max_hands, want_units - 1) - have)
    want_hands = min(want_hands, HIRES_PER_TURN)

    # Ten hands cost $143 for the whole day and buy 240 extra actions, so the
    # spend cap only ever binds in the opening turns when the bank is small.
    budget = max(config.HIRE_BUDGET_FLOOR, farm["money"] * budget_frac)
    n, spent = 0, 0
    from .constants import hire_cost
    while n < want_hands:
        c = hire_cost(farm.get("hires_today", 0) + have + n)
        if spent + c > budget:
            break
        spent += c
        n += 1
    return n


def plan_purchases(obs, farm, private, mix, jobs, board_size=10):
    """Market orders for buying: wheat feed, seeds, animals, land."""
    orders = []
    money = float(farm["money"])
    day = int(obs.get("day", 0))
    market_inv = dict(obs["market"]["inventory"])
    shed = dict(private.get("shed", {}) or {})
    seeds = dict(private.get("seeds", {}) or {})
    have, structures, empty, _weeds, locked = census(farm, board_size)
    shed_used = sum(int(v or 0) for v in shed.values())

    n_animals = sum(have.get(a, 0) for a in ANIMALS)
    # Livestock waiting in the shed will need feeding as soon as it is placed.
    n_pending = sum(int(shed.get(a, 0) or 0) for a in ANIMALS)
    n_mouths = n_animals + n_pending
    days_left = 30 - day

    # 1) Wheat to feed the animals. Running out kills them, which is catastrophic,
    #    so keep a couple of days of buffer in the shed. Buying also *drains* the
    #    market, pushing wheat's price up against us, so top up in small bites and
    #    lean on our own wheat tiles for the bulk of it.
    if n_mouths:
        want_buffer = min(int(n_mouths * config.FEED_BUFFER_DAYS) + 4, 55)
        short = want_buffer - int(shed.get("WHEAT", 0) or 0)
        short = min(short, max(0, 92 - shed_used), 24)
        if short > 0:
            n = affordable_qty("WHEAT", market_inv, money * 0.6, short)
            if n > 0:
                cost = wheat_purchase_price(market_inv, n)
                orders.append(["BUY_PRODUCT", "WHEAT", int(n)])
                money -= cost
                shed_used += n

    # 2) Seeds for the tiles we intend to plant.
    for crop in [c for c in ACQUISITION_ORDER if c in CROPS]:
        if day > CROP_LAST_PLANT_DAY[crop]:
            continue
        want = mix.get(crop, 0) - have.get(crop, 0) - int(seeds.get(crop, 0) or 0)
        want = min(want, len(empty))
        if want <= 0:
            continue
        unit = CROPS[crop]["seed"]
        afford = int(min(want, money // unit)) if unit else 0
        if afford > 0:
            orders.append(["BUY_SEED", crop, afford])
            money -= afford * unit

    # 3) Animals — buy only against a coop/pasture that exists or is planned,
    #    and never more mouths than our wheat can feed. Bought wheat starts at
    #    $25 and climbs past $50 as our own buying drains the market, so a herd
    #    sized beyond home-grown supply quietly converts the whole bank into feed.
    #    Each wheat tile yields ~0.8 units/day; the constant is the slack we are
    #    willing to cover by buying.
    # A rich farm can afford to buy feed on the open market, so the cap relaxes
    # with the bank rather than being a hard function of acreage.
    max_herd = int(have.get("WHEAT", 0) * 0.8) + config.HERD_SLACK
    for name in [a for a in ACQUISITION_ORDER if a in ANIMALS]:
        if day > ANIMAL_LAST_BUY_DAY[name]:
            continue
        gap = mix.get(name, 0) - have.get(name, 0) - int(shed.get(name, 0) or 0)
        if gap <= 0:
            continue
        # A coop is one action to build, so buy ahead of construction — but not
        # so far ahead that livestock clogs the 100-item shed.
        free_struct = structures.get(ANIMAL_STRUCTURE[name], 0)
        buyable = min(gap, free_struct + min(len(empty), 8))
        cost = ANIMALS[name]["cost"]
        # Keep a cash reserve so we never fail to buy feed. An animal that misses
        # two feeds escapes permanently, so buying one we cannot feed is strictly
        # worse than not buying it at all. The reserve has to cover the animals
        # we are about to buy as well as the ones we already have, otherwise a
        # big opening order leaves the whole flock to starve:
        #     money - n*cost >= FEED_RESERVE_BASE + (n_mouths + n) * FEED_PER_HEAD
        afford = int(max(0.0, money - config.FEED_RESERVE_BASE
                     - n_mouths * config.FEED_PER_HEAD)
                     // (cost + config.FEED_PER_HEAD))
        n = min(buyable, afford, max(0, 92 - shed_used),
                max(0, max_herd - n_mouths))
        if n > 0:
            n_mouths += n
            orders.append(["BUY_ANIMAL", name, n])
            money -= n * cost
            shed_used += n

    # 4) Land — the single highest-leverage purchase in the game. Going from one
    #    quadrant to four quadruples the tiles that can hold a laying goose, and
    #    all three cost $7000 combined against a six-figure ceiling. The only
    #    real constraints are having enough season left to farm the new ground
    #    and enough cash left over to stock it.
    n_extra = len([q for q in farm.get("unlocked_quadrants", []) if q != "NW"])
    if n_extra < len(LAND_PRICES) and locked > 0:
        cost = LAND_PRICES[n_extra]
        min_days_left = LAND_MIN_DAYS_LEFT[n_extra]
        stock_buffer = LAND_STOCK_BUFFER[n_extra]
        # Land only pays if we can actually work it. Idle tiles grow weeds,
        # which then cost an action each to clear — buying a quadrant we have
        # no labour for is worse than not buying it.
        worked = (len(empty) <= config.LAND_MAX_EMPTY
                  and len(_weeds) <= config.LAND_MAX_WEEDS)
        if (days_left >= min_days_left
                and worked
                and money >= cost + stock_buffer):
            orders.append(["BUY_LAND"])
            money -= cost

    return orders
