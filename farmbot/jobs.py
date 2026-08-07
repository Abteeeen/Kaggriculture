"""Job enumeration.

Every turn each unit can do exactly one thing, so the whole game reduces to
"which 24 x N actions are worth the most today". This module turns the farm
state into a priority-ordered list of jobs; ``routing`` then packs them into
per-unit itineraries.

Priorities are rough dollar values of *doing the job today*, so the router can
trade a high-value job against the moves needed to reach it.
"""

from .constants import ANIMALS, CROPS, MARKET_PARAMS

# --- job value constants (dollars, approximate) ---------------------------
V_SAVE_ANIMAL = 2000.0   # an unfed animal escapes and is unrecoverable
V_SAVE_PLANT = 300.0     # an unwatered plant becomes a weed
V_CARE = 90.0            # banks a bonus worth ~1 extra product unit
V_FEED = 80.0            # keeps production and the care bonus alive
V_HARVEST_FULL = 120.0   # animal at max_held is wasting production
V_WATER_BONUS = 40.0     # +1 unit of yield on a one-time crop
V_HARVEST = 60.0
V_PLANT = 50.0
V_BUILD = 45.0
V_PLACE = 400.0          # an animal sitting in the shed earns nothing
V_FERT = 25.0
V_DIG = 15.0


def _is_plant(tile):
    return isinstance(tile, dict) and tile.get("kind") == "PLANT"


def _is_animal(tile):
    return isinstance(tile, dict) and tile.get("animal")


def _is_structure(tile):
    return isinstance(tile, dict) and tile.get("kind") in ("COOP", "PASTURE")


def water_is_mandatory(tile):
    """True if skipping the watering today turns the plant into a weed tonight."""
    return int(tile.get("consecutive_unwatered", 0)) >= 1


def in_bonus_window(tile, day):
    """One-time crops gain +1 yield per watered day inside their window."""
    cd = CROPS.get(tile.get("crop"))
    if not cd or cd["ongoing"]:
        return False
    age = day - int(tile.get("planted_day", day))
    start = (cd["max_yield_day"] + 1) // 2
    return start <= age <= cd["max_yield_day"] and tile.get("yield_units", 0) < cd["max_yield"]


def crop_ready(tile, day, step):
    """Harvestable now, and worth harvesting."""
    cd = CROPS.get(tile.get("crop"))
    if not cd:
        return False
    if int(tile.get("yield_units", 0)) <= 0:
        return False
    age = day - int(tile.get("planted_day", day))
    if age < cd["first_yield_day"]:
        return False
    if cd["ongoing"]:
        return True
    # One-time crop: wait for the yield to top out, but never past decay.
    mls = int(tile.get("max_lifespan_step", -1))
    if mls >= 0 and step >= mls - 1:
        return True
    return int(tile.get("yield_units", 0)) >= cd["max_yield"] or not in_bonus_window(tile, day)


def enumerate_jobs(farm, private, day, step, plan, board_size=10):
    """Return a list of job dicts: {x, y, op, args, value, tag}.

    ``plan`` supplies what we *want* on empty tiles (from farmbot.planner).
    """
    jobs = []
    tiles = farm["tiles"]
    seeds = dict(private.get("seeds", {}) or {})
    shed = dict(private.get("shed", {}) or {})
    animals_in_shed = {a: int(shed.get(a, 0) or 0) for a in ANIMALS}

    def add(x, y, op, value, tag, args=()):
        jobs.append({"x": x, "y": y, "op": op, "args": list(args),
                     "value": value, "tag": tag})

    for y in range(board_size):
        row = tiles[y]
        for x in range(board_size):
            tile = row[x]
            if tile == "LOCKED":
                continue

            if tile is None:
                want = plan.get("tile_targets", {}).get((x, y))
                if want is None:
                    continue
                if want in CROPS:
                    # Reserve the seed as the job is emitted. The engine validates
                    # PLANT atomically per crop: if more units request a crop this
                    # turn than we hold seeds for, it drops *every* one of those
                    # requests, not just the surplus. Emitting a job per target
                    # tile whenever a single seed exists therefore converts whole
                    # turns of planting into PASS.
                    if seeds.get(want, 0) > 0:
                        seeds[want] -= 1
                        add(x, y, "PLANT", V_PLANT + MARKET_PARAMS[want]["base"] * 0.3,
                            "plant", [want])
                elif want in ("COOP", "PASTURE"):
                    add(x, y, "BUILD_" + want, V_BUILD, "build")
                continue

            if tile.get("kind") == "WEED":
                # Only worth clearing if we actually want the tile back.
                if plan.get("tile_targets", {}).get((x, y)) is not None:
                    add(x, y, "DIG", V_DIG, "dig")
                continue

            if _is_plant(tile):
                if crop_ready(tile, day, step):
                    units = int(tile.get("yield_units", 0))
                    base = MARKET_PARAMS[tile["crop"]]["base"]
                    add(x, y, "HARVEST", V_HARVEST + units * base * 0.25, "harvest")
                if not tile.get("watered_today"):
                    if water_is_mandatory(tile):
                        add(x, y, "WATER", V_SAVE_PLANT, "water_critical")
                    elif in_bonus_window(tile, day):
                        add(x, y, "WATER", V_WATER_BONUS, "water_bonus")
                continue

            if _is_animal(tile):
                a = ANIMALS[tile["animal"]]
                product_base = MARKET_PARAMS[a["product"]]["base"]
                unfed = int(tile.get("consecutive_unfed", 0))
                if not tile.get("fed_today"):
                    value = V_SAVE_ANIMAL if unfed >= 1 else V_FEED
                    add(x, y, "FEED", value, "feed")
                units = int(tile.get("yield_units", 0))
                if units > 0:
                    full = units >= a["max_held"]
                    add(x, y, "HARVEST",
                        (V_HARVEST_FULL if full else V_HARVEST) + units * product_base * 0.2,
                        "harvest_animal")
                if not tile.get("cared_today"):
                    add(x, y, "CARE", V_CARE, "care")
                if tile.get("fertilizer_available"):
                    add(x, y, "COLLECT_FERTILIZER", V_FERT, "fertilizer")
                continue

            if _is_structure(tile):
                # Empty coop/pasture — put an animal in it.
                for name, ad in ANIMALS.items():
                    if ad["structure"] == tile.get("kind") and animals_in_shed.get(name, 0) > 0:
                        animals_in_shed[name] -= 1
                        add(x, y, "PLACE", V_PLACE, "place", [name])
                        break

    jobs.sort(key=lambda j: -j["value"])
    return jobs


def wheat_needed(farm, board_size=10):
    """How many animals will need feeding today."""
    n = 0
    for y in range(board_size):
        for x in range(board_size):
            tile = farm["tiles"][y][x]
            if _is_animal(tile) and not tile.get("fed_today"):
                n += 1
    return n


def count_tiles(farm, board_size=10):
    """Census of the farm: {'empty', 'weed', 'plant', 'animal', 'structure', 'locked'}."""
    c = {"empty": 0, "weed": 0, "plant": 0, "animal": 0, "structure": 0, "locked": 0}
    for y in range(board_size):
        for x in range(board_size):
            tile = farm["tiles"][y][x]
            if tile == "LOCKED":
                c["locked"] += 1
            elif tile is None:
                c["empty"] += 1
            elif tile.get("kind") == "WEED":
                c["weed"] += 1
            elif _is_plant(tile):
                c["plant"] += 1
            elif _is_animal(tile):
                c["animal"] += 1
            else:
                c["structure"] += 1
    return c
