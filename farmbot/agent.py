"""Top-level agent: glue between planning, jobs, routing and the market."""

from . import config as tuning
from .constants import PRODUCTS, is_shed_adjacent, shed_access_tiles
from .jobs import enumerate_jobs
from .market import plan_sales
from .planner import assign_tile_targets, desired_mix, plan_hires, plan_purchases
from .routing import assign_actions, distance, step_towards

MAX_MARKET_ORDERS = 10
SHED_CAPACITY = 100

# Per-player persistent state; the agent function is called once per turn in the
# same process, so anything we cache here survives between turns.
_STATE = {}


def _fresh_state():
    return {"claims": {}, "day": -1}


def _liquidation_actions(farm, private, board_size, hour, turns_per_day):
    """Final-day cleanup: goods still in a unit's hands at the buzzer score zero.

    End-of-day auto-drop happens *after* the episode's reward is recorded, so on
    the last day anything not deposited in the shed (and sold) is thrown away.
    """
    positions = [tuple(farm["farmer"])] + [tuple(p) for p in farm.get("hands", [])]
    inventories = list(private.get("inventories", []) or [{}])
    while len(inventories) < len(positions):
        inventories.append({})

    actions = []
    for idx, pos in enumerate(positions):
        inv = inventories[idx] if idx < len(inventories) else {}
        carrying = sum(int(v or 0) for k, v in inv.items() if k in PRODUCTS)
        if carrying <= 0:
            actions.append(["PASS"])
            continue
        if is_shed_adjacent(pos, board_size):
            actions.append(["DROP"])
            continue
        target = min(shed_access_tiles(board_size), key=lambda t: distance(pos, t))
        move = step_towards(pos, target)
        actions.append([move] if move else ["DROP"])
    return actions[0], actions[1:]


def _liquidation_deadline(farm, private, board_size, turns_per_day):
    """Hour by which units must start walking back so their haul can be sold."""
    positions = [tuple(farm["farmer"])] + [tuple(p) for p in farm.get("hands", [])]
    if not positions:
        return turns_per_day
    worst = max(min(distance(p, t) for t in shed_access_tiles(board_size))
                for p in positions)
    return max(0, turns_per_day - worst - 3)


def agent(obs, config=None):
    player = int(obs.get("player", 0))
    state = _STATE.setdefault(player, _fresh_state())

    farms = obs.get("farms") or []
    if not farms or player >= len(farms):
        return {"farmer": ["PASS"], "hands": [], "market": []}

    farm = farms[player]
    private = obs.get("private") or {}
    day = int(obs.get("day", 0))
    hour = int(obs.get("hour", 0))
    step = int(obs.get("step", day * 24 + hour))

    cfg = config or {}
    board_size = int(_cfg(cfg, "boardSize", 10))
    turns_per_day = int(_cfg(cfg, "turnsPerDay", 24))
    episode_steps = int(_cfg(cfg, "episodeSteps", 720))
    shed_capacity = int(_cfg(cfg, "shedCapacity", SHED_CAPACITY))
    max_orders = int(_cfg(cfg, "maxMarketOrdersPerTurn", MAX_MARKET_ORDERS))

    total_days = max(1, episode_steps // turns_per_day)
    days_left = total_days - day
    # Reward is recorded two steps before episodeSteps, so trading stops early.
    last_trading_step = episode_steps - 2
    final_day = days_left <= 1

    shed = dict(private.get("shed", {}) or {})
    shed_used = sum(int(v or 0) for v in shed.values())
    incoming = 0
    for inv in (private.get("inventories") or []):
        incoming += sum(int(v or 0) for v in (inv or {}).values())
    shed_pressure = max(0, shed_used + incoming
                       - int(shed_capacity * tuning.SHED_PRESSURE_FRAC))

    # ---- planning -------------------------------------------------------
    n_unlocked = board_size * board_size - _count_locked(farm, board_size)
    mix = desired_mix(n_unlocked, day)
    if state.get("day") != day:
        state["day"] = day
        state["claims"] = {}
    tile_targets = assign_tile_targets(farm, mix, private, board_size)
    plan = {"tile_targets": tile_targets}

    jobs = enumerate_jobs(farm, private, day, step, plan, board_size)

    # ---- market ---------------------------------------------------------
    market_inv = dict(obs["market"]["inventory"])
    liquidate_now = final_day and step >= last_trading_step - turns_per_day // 2
    # Wheat in the shed is animal feed first and a commodity second: an animal
    # that misses two feeds escapes permanently, which costs far more than the
    # $25 the wheat would have fetched.
    # The keep level is deliberately well above the level plan_purchases tops
    # up to. If the two are close the agent oscillates: harvest pushes the shed
    # over the sell line, the sale drops it under the buy line, and the farm
    # spends the season buying its own wheat back at a rising price.
    n_animals = _count_animals(farm, board_size)
    keep = {"WHEAT": int(n_animals * tuning.FEED_KEEP_DAYS) + 10} if n_animals else {}
    orders = plan_sales(
        shed, market_inv, day,
        0 if liquidate_now else days_left,
        shed_pressure, (obs.get("town") or {}).get("unlocked_shops", []),
        keep=keep,
    )

    if final_day:
        orders = orders[:max_orders]
    else:
        buys = plan_purchases(obs, farm, private, mix, jobs, board_size)
        n_hire = plan_hires(farm, jobs, hour, turns_per_day)
        hires = [["HIRE"]] * n_hire
        # Order matters: the engine processes the queue by index and silently
        # drops everything past `maxMarketOrdersPerTurn`. Sell first to fund the
        # turn, then feed, then labour — a hand costs single-digit dollars and
        # buys 24 actions, so it must never be the thing that gets truncated.
        feed, rest = (buys[:1], buys[1:]) if buys and buys[0][0] == "BUY_PRODUCT" else ([], buys)
        orders = orders[:3] + feed + hires + rest + orders[3:]
        orders = orders[:max_orders]

    # ---- unit actions ---------------------------------------------------
    if final_day and hour >= _liquidation_deadline(farm, private, board_size, turns_per_day):
        farmer_action, hand_actions = _liquidation_actions(
            farm, private, board_size, hour, turns_per_day)
    else:
        farmer_action, hand_actions = assign_actions(
            farm, private, jobs, state, board_size, hour, turns_per_day)

    return {"farmer": farmer_action, "hands": hand_actions, "market": orders}


def _cfg(cfg, key, default):
    if isinstance(cfg, dict):
        return cfg.get(key, default)
    return getattr(cfg, key, default)


def _count_locked(farm, board_size):
    n = 0
    for y in range(board_size):
        for x in range(board_size):
            if farm["tiles"][y][x] == "LOCKED":
                n += 1
    return n


def _count_animals(farm, board_size):
    n = 0
    for y in range(board_size):
        for x in range(board_size):
            tile = farm["tiles"][y][x]
            if isinstance(tile, dict) and tile.get("animal"):
                n += 1
    return n
