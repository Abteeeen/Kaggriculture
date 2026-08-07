"""Tests for farmbot.

The most important ones assert that our *duplicated* copy of the game constants
and the price curve still match the installed engine. The agent must run
standalone on Kaggle, so it cannot import kaggle_environments at play time — but
if the mirror drifts, every trading decision silently becomes wrong.

    python -m pytest tests/ -q
"""

import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from farmbot import constants as C          # noqa: E402
from farmbot import market                  # noqa: E402
from farmbot.agent import agent             # noqa: E402
from farmbot.jobs import enumerate_jobs, water_is_mandatory  # noqa: E402
from farmbot.planner import CROP_LAST_PLANT_DAY, census, desired_mix  # noqa: E402
from farmbot.routing import distance, step_towards            # noqa: E402

engine = pytest.importorskip("kaggle_environments.envs.kaggriculture.kaggriculture")


# --- the mirror must not drift ------------------------------------------
def test_crops_match_engine():
    assert C.CROPS == engine.CROPS


def test_animals_match_engine():
    assert C.ANIMALS == engine.ANIMALS


def test_products_and_market_params_match_engine():
    assert C.PRODUCTS == engine.PRODUCTS
    assert C.MARKET_PARAMS == engine.MARKET_PARAMS
    assert C.SHOPS == engine.SHOPS
    assert C.LAND_PRICES == engine.LAND_PRICES
    assert C.LAND_ORDER == engine.LAND_ORDER


def test_price_curve_matches_engine_exactly():
    """Our pricing is used to size every order; it has to be exact, not close."""
    for item in C.PRODUCTS:
        for delta in (-4000, -1000, -300, -50, -1, 0, 1, 50, 300, 1000, 4000, 20000):
            inv = C.MARKET_I0 + delta
            assert market.price_at(item, inv) == engine.market_price(item, inv), (
                f"{item} at inventory {inv}")


def test_fib_matches_engine_hire_cost():
    for n in range(15):
        assert C.fib(n) == engine._fib(n)
        assert C.hire_cost(n) == engine._hire_cost(n)


def test_shed_geometry_matches_engine():
    assert C.shed_access_tiles(10) == engine._shed_access_tiles(10)
    for pos in [(4, 4), (5, 5), (0, 0), (4, 5), (9, 9)]:
        assert C.is_shed_adjacent(pos, 10) == engine._is_shed_adjacent(pos, 10)


# --- market policy -------------------------------------------------------
def test_qty_above_reserve_stops_at_the_reserve_price():
    inv = C.MARKET_I0
    n = market.qty_above_reserve("MELON", 500, inv, 125)
    assert 0 < n < 500
    # the n-th unit clears the reserve and the (n+1)-th does not
    assert market.marginal_price_after("MELON", n - 1, inv) >= 125
    assert market.marginal_price_after("MELON", n, inv) < 125


def test_deep_markets_absorb_volume_and_shallow_ones_do_not():
    inv = C.MARKET_I0
    egg = market.sale_proceeds("EGG", 400, inv) / 400
    melon = market.sale_proceeds("MELON", 400, inv) / 400
    assert egg > 0.7 * C.MARKET_PARAMS["EGG"]["base"]
    assert melon < 0.4 * C.MARKET_PARAMS["MELON"]["base"]


def test_plan_sales_never_sells_reserved_feed():
    shed = {"WHEAT": 30, "EGG": 10}
    orders = market.plan_sales(shed, {p: C.MARKET_I0 for p in C.PRODUCTS},
                               day=5, days_left=20, shed_pressure=0,
                               unlocked_shops=[], keep={"WHEAT": 30})
    assert all(o[1] != "WHEAT" for o in orders)


def test_plan_sales_liquidates_everything_at_the_buzzer():
    shed = {"MELON": 40, "WOOL": 30}
    orders = market.plan_sales(shed, {p: C.MARKET_I0 for p in C.PRODUCTS},
                               day=29, days_left=0, shed_pressure=0,
                               unlocked_shops=[], keep={"MELON": 10})
    sold = {o[1]: o[2] for o in orders}
    assert sold["MELON"] == 40 and sold["WOOL"] == 30


def test_affordable_qty_shrinks_the_order_instead_of_skipping_it():
    inv = {"WHEAT": C.MARKET_I0}
    assert market.affordable_qty("WHEAT", inv, budget=100, cap=50) > 0
    assert market.affordable_qty("WHEAT", inv, budget=100, cap=50) < 50
    assert market.affordable_qty("WHEAT", inv, budget=0, cap=50) == 0


# --- planning ------------------------------------------------------------
def test_planting_deadlines_are_derived_correctly():
    assert CROP_LAST_PLANT_DAY["STRAWBERRY"] == 13
    assert CROP_LAST_PLANT_DAY["MELON"] == 17
    assert CROP_LAST_PLANT_DAY["WHEAT"] == 25


def test_mix_stops_planting_crops_past_their_deadline():
    late = desired_mix(100, day=20)
    assert late["STRAWBERRY"] == 0
    assert late["WHEAT"] > 0


def test_mix_fits_the_land_we_own():
    for tiles in (25, 50, 100):
        mix = desired_mix(tiles, day=0)
        assert sum(mix.values()) <= tiles, mix


# --- jobs ----------------------------------------------------------------
def test_watering_is_mandatory_only_when_the_plant_would_die():
    assert water_is_mandatory({"consecutive_unwatered": 1})
    assert not water_is_mandatory({"consecutive_unwatered": 0})


def test_fresh_planting_must_be_watered_the_same_day():
    """The engine starts new plants at consecutive_unwatered = 1."""
    plant = engine._new_plant("WHEAT", day=0, turns_per_day=24)
    assert water_is_mandatory(plant)


def test_feeding_a_starving_animal_outranks_everything_else():
    farm = _blank_farm()
    farm["tiles"][0][0] = dict(engine._new_animal("GOOSE", 0), consecutive_unfed=1)
    farm["tiles"][1][1] = {"kind": "PLANT", "crop": "WHEAT", "planted_day": 0,
                           "watered_today": False, "consecutive_unwatered": 0,
                           "yield_units": 1, "max_lifespan_step": 120,
                           "fertilized_until_day": -1}
    jobs = enumerate_jobs(farm, {"seeds": {}, "shed": {}}, day=1, step=24, plan={})
    assert jobs[0]["op"] == "FEED"


# --- routing -------------------------------------------------------------
def test_step_towards_closes_the_gap():
    pos = (0, 0)
    for _ in range(20):
        if tuple(pos) == (3, 5):
            break
        op = step_towards(pos, (3, 5))
        dx, dy = C.MOVES[op]
        pos = (pos[0] + dx, pos[1] + dy)
    assert tuple(pos) == (3, 5)
    assert step_towards((2, 2), (2, 2)) is None


def test_distance_is_manhattan():
    assert distance((0, 0), (3, 4)) == 7


# --- agent contract ------------------------------------------------------
def _blank_farm():
    return {
        "money": 3000.0,
        "tiles": [[None] * 10 for _ in range(10)],
        "farmer": [4, 4],
        "hands": [],
        "unlocked_quadrants": ["NW"],
        "hires_today": 0,
    }


def _blank_obs():
    farm = _blank_farm()
    for y in range(10):
        for x in range(10):
            if C.quadrant_of(x, y, 10) != "NW":
                farm["tiles"][y][x] = "LOCKED"
    return {
        "player": 0, "day": 0, "hour": 0, "step": 0,
        "farms": [farm, _blank_farm()],
        "market": {"inventory": {p: C.MARKET_I0 for p in C.PRODUCTS},
                   "prices": {p: C.MARKET_PARAMS[p]["base"] for p in C.PRODUCTS}},
        "town": {"unlocked_shops": []},
        "private": {"shed": {}, "seeds": {}, "inventories": [{}]},
    }


def test_agent_returns_a_wellformed_action():
    out = agent(_blank_obs(), {"episodeSteps": 720})
    assert set(out) == {"farmer", "hands", "market"}
    assert isinstance(out["farmer"], list) and out["farmer"]
    assert isinstance(out["hands"], list)
    assert len(out["market"]) <= 10


def test_agent_action_lists_match_hand_count():
    obs = _blank_obs()
    obs["farms"][0]["hands"] = [[4, 4], [5, 4], [4, 5]]
    obs["private"]["inventories"] = [{}, {}, {}, {}]
    out = agent(obs, {"episodeSteps": 720})
    assert len(out["hands"]) == 3


def test_agent_survives_a_degenerate_observation():
    assert agent({"player": 0}, None)["farmer"] == ["PASS"]


def test_agent_buys_something_on_the_opening_turn():
    """A do-nothing opening is the classic silent failure: it scores $3000."""
    out = agent(_blank_obs(), {"episodeSteps": 720})
    assert any(o[0].startswith("BUY") or o[0] == "HIRE" for o in out["market"])
