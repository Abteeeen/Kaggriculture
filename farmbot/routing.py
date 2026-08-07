"""Assigning jobs to units and turning them into actions.

One action per unit per turn, and moving costs an action, so travel is the main
tax on everything the farm does. We keep assignments *sticky*: a unit claims a
job and walks to it rather than re-solving from scratch every turn, which stops
units oscillating between two equally attractive tiles.
"""

from . import config
from .constants import ANIMALS, MOVES, is_shed_adjacent

# A job is worth chasing only if its value survives the walk to get there.
TRAVEL_COST = config.TRAVEL_COST


def step_towards(pos, target):
    """One move op from ``pos`` toward ``target`` (Manhattan, longest axis first)."""
    ux, uy = pos
    tx, ty = target
    dx, dy = tx - ux, ty - uy
    if dx == 0 and dy == 0:
        return None
    if abs(dx) >= abs(dy):
        return "EAST" if dx > 0 else "WEST"
    return "SOUTH" if dy > 0 else "NORTH"


def distance(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def _job_key(job):
    return (job["x"], job["y"], job["op"], tuple(job["args"]))


def assign_actions(farm, private, jobs, state, board_size=10, hour=0, turns_per_day=24):
    """Return ``(farmer_action, hands_actions)`` for this turn.

    ``state`` is the agent's persistent dict; we keep per-unit job claims in
    ``state['claims']`` keyed by unit index.
    """
    positions = [tuple(farm["farmer"])] + [tuple(p) for p in farm.get("hands", [])]
    inventories = list(private.get("inventories", []) or [{}])
    while len(inventories) < len(positions):
        inventories.append({})
    shed = dict(private.get("shed", {}) or {})

    claims = state.setdefault("claims", {})
    # Drop claims for units that no longer exist (hands reset each day).
    for idx in list(claims):
        if idx >= len(positions):
            del claims[idx]

    available = {_job_key(j): j for j in jobs}
    taken = set()
    for idx, key in list(claims.items()):
        if key in available and key not in taken:
            taken.add(key)
        else:
            del claims[idx]

    turns_left = max(1, turns_per_day - hour)
    actions = [None] * len(positions)

    # --- logistics: load up at the shed before heading out ------------------
    feed_jobs = [j for j in jobs if j["op"] == "FEED"]
    place_jobs = [j for j in jobs if j["op"] == "PLACE"]
    wheat_in_shed = int(shed.get("WHEAT", 0) or 0)
    n_units = len(positions)
    per_unit_wheat = 0
    if feed_jobs and n_units:
        per_unit_wheat = min(
            -(-len(feed_jobs) // n_units) + 1,
            max(1, wheat_in_shed // n_units) if wheat_in_shed else 0,
        )

    wheat_claimed = 0
    for idx, pos in enumerate(positions):
        if actions[idx] is not None:
            continue
        inv = inventories[idx] if idx < len(inventories) else {}
        if not is_shed_adjacent(pos, board_size):
            continue
        # Animals first — an animal in the shed earns nothing.
        if place_jobs:
            for name in ANIMALS:
                if int(shed.get(name, 0) or 0) > 0 and not inv.get(name):
                    wants = any(j["args"] and j["args"][0] == name for j in place_jobs)
                    if wants:
                        actions[idx] = ["PICKUP", name, 1]
                        shed[name] = int(shed.get(name, 0)) - 1
                        break
            if actions[idx] is not None:
                continue
        have = int(inv.get("WHEAT", 0) or 0)
        want = per_unit_wheat - have
        room = wheat_in_shed - wheat_claimed
        if want > 0 and room > 0 and hour < turns_per_day - 4:
            take = min(want, room)
            actions[idx] = ["PICKUP", "WHEAT", int(take)]
            wheat_claimed += take

    # --- job assignment ------------------------------------------------------
    for idx, pos in enumerate(positions):
        if actions[idx] is not None:
            continue
        inv = inventories[idx] if idx < len(inventories) else {}
        key = claims.get(idx)
        job = available.get(key) if key else None

        if job is None:
            job = _pick_job(pos, inv, jobs, taken, turns_left)
            if job is not None:
                key = _job_key(job)
                claims[idx] = key
                taken.add(key)

        if job is None:
            actions[idx] = ["PASS"]
            continue

        target = (job["x"], job["y"])
        if tuple(pos) == target:
            actions[idx] = [job["op"]] + list(job["args"])
            taken.discard(key)
            claims.pop(idx, None)
            available.pop(key, None)
        else:
            move = step_towards(pos, target)
            actions[idx] = [move] if move else ["PASS"]

    return actions[0], actions[1:]


def _can_do(job, inv):
    """Some jobs need something in hand."""
    if job["op"] == "FEED":
        return int(inv.get("WHEAT", 0) or 0) > 0
    if job["op"] == "PLACE":
        return int(inv.get(job["args"][0], 0) or 0) > 0
    if job["op"] == "FERTILIZE":
        return int(inv.get("FERTILIZER", 0) or 0) > 0
    return True


def _pick_job(pos, inv, jobs, taken, turns_left):
    """Best value-per-turn job this unit can still reach today."""
    best, best_score = None, 0.0
    for job in jobs:
        key = _job_key(job)
        if key in taken or not _can_do(job, inv):
            continue
        d = distance(pos, (job["x"], job["y"]))
        if d + 1 > turns_left:
            continue
        score = job["value"] - d * TRAVEL_COST
        if score <= 0:
            # Still worth doing if we have nothing better and time to spare.
            score = job["value"] / (1.0 + d) * 0.01
        score = score / (1.0 + d)
        if score > best_score:
            best, best_score = job, score
    return best
