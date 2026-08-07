"""Behavioral contract for the replay-derived adaptive counter."""

import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import types

import pytest


ROOT = Path(__file__).resolve().parents[1]
AGENT_DIR = ROOT / "agents" / "adaptive_counter"
MAIN_PATH = AGENT_DIR / "main.py"
ROUTE_PATH = AGENT_DIR / "kaggriculture_adaptive_route.py"
V22_PATH = ROOT / "agents" / "hybrid" / "v22_route.py"
REPLAY_PATH = ROOT.parent / "leaderboard" / "losing.json"
BUILDER_PATH = ROOT / "tools" / "build_adaptive_submission.py"


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    old_path = list(sys.path)
    sys.path.insert(0, str(path.parent))
    try:
        spec.loader.exec_module(module)
    finally:
        sys.path[:] = old_path
    return module


def _blank_farm():
    tiles = [[None for _ in range(10)] for _ in range(10)]
    for y in range(10):
        for x in range(10):
            if x >= 5 or y >= 5:
                tiles[y][x] = "LOCKED"
    return {
        "money": 3000.0,
        "tiles": tiles,
        "farmer": [4, 4],
        "hands": [],
        "unlocked_quadrants": ["NW"],
        "hires_today": 0,
    }


def _blank_obs():
    route = _load("counter_route_for_obs", ROUTE_PATH)
    own = _blank_farm()
    return {
        "player": 0,
        "day": 0,
        "hour": 0,
        "step": 0,
        "farms": [own, _blank_farm()],
        "market": {
            "inventory": {item: 10_000 for item in route._MARKET_PARAMS},
            "prices": {
                item: values[0] for item, values in route._MARKET_PARAMS.items()
            },
        },
        "town": {"unlocked_shops": []},
        "private": {"shed": {}, "seeds": {}, "inventories": [{}]},
    }


def test_route_matches_the_supplied_seb_win_trace_exactly():
    if not REPLAY_PATH.exists():
        pytest.skip("user-supplied raw replay is intentionally not committed")
    route = _load("counter_route_trace", ROUTE_PATH)
    replay = json.loads(REPLAY_PATH.read_text(encoding="utf-8"))
    seat = replay["info"]["TeamNames"].index("Seb (allegedly)")
    recorded = [
        copy.deepcopy(replay["steps"][index][seat]["action"])
        for index in range(1, 720)
    ]

    assert route.ROUTE_PROVENANCE_EPISODE == 90635995
    assert route._ACTIONS == recorded


def test_counter_route_is_not_the_public_v22_route():
    counter = _load("counter_route_distinct", ROUTE_PATH)
    v22 = _load("public_v22_distinct", V22_PATH)

    assert len(counter._ACTIONS) == len(v22._ACTIONS) == 719
    assert counter._ACTIONS != v22._ACTIONS
    assert sum(a != b for a, b in zip(counter._ACTIONS, v22._ACTIONS)) > 600


def test_counter_route_keeps_its_canonical_action_hash():
    counter = _load("counter_route_hash", ROUTE_PATH)
    canonical = json.dumps(counter._ACTIONS, separators=(",", ":")).encode()

    assert hashlib.sha256(canonical).hexdigest() == (
        "2e561e610d5d2771396b0e6f10100d8f7b948a33592b4a82ece102fb6c3089d4"
    )


def test_runtime_does_not_read_opponent_identity_fields():
    source = MAIN_PATH.read_text(encoding="utf-8") + ROUTE_PATH.read_text(
        encoding="utf-8"
    )

    assert "TeamNames" not in source
    assert "EpisodeId" not in source
    assert "Wufang Hong" not in source
    assert "Seb (allegedly)" not in source


def test_agent_returns_a_valid_opening_action():
    main = _load("adaptive_counter_main", MAIN_PATH)
    action = main.agent(_blank_obs())

    assert set(action) == {"farmer", "hands", "market"}
    assert action["farmer"]
    assert len(action["market"]) <= 10
    assert any(order[0] in {"BUY_ANIMAL", "BUY_SEED", "HIRE"} for order in action["market"])


def test_endgame_layer_sells_stranded_stock_in_free_slots():
    main = _load("adaptive_counter_endgame", MAIN_PATH)
    obs = _blank_obs()
    obs["step"] = main.LAST_TRADING_STEP - 1
    obs["day"] = 29
    obs["hour"] = 21
    obs["private"]["shed"] = {"EGG": 7}

    action = main.agent(obs)

    assert any(order[:2] == ["SELL", "EGG"] for order in action["market"])


def test_submission_builder_places_required_files_at_archive_root(tmp_path):
    import tarfile

    builder = _load("adaptive_submission_builder", BUILDER_PATH)
    output = tmp_path / "submission.tar.gz"
    second = tmp_path / "submission-copy.tar.gz"

    assert builder.build(output) > 0
    assert builder.build(second) > 0
    assert output.read_bytes() == second.read_bytes()
    with tarfile.open(output) as archive:
        assert set(archive.getnames()) == {
            "main.py",
            "kaggriculture_adaptive_route.py",
            "ATTRIBUTION.md",
            "UPSTREAM_ATTRIBUTION.md",
        }


def test_failed_submission_build_preserves_previous_artifact(tmp_path):
    builder = _load("adaptive_submission_atomic", BUILDER_PATH)
    output = tmp_path / "submission.tar.gz"
    output.write_bytes(b"known-good")
    builder.FILES = {
        **builder.FILES,
        tmp_path / "missing.py": "missing.py",
    }

    with pytest.raises(SystemExit, match="missing submission file"):
        builder.build(output)

    assert output.read_bytes() == b"known-good"


def test_submission_archive_runs_through_loader_from_both_seats(tmp_path):
    builder = _load("adaptive_submission_loader", BUILDER_PATH)
    output = tmp_path / "submission.tar.gz"
    builder.build(output)

    for seat in (0, 1):
        ours, opponent = builder.verify(output, seed=23 + seat, seat=seat)
        assert ours > 3000
        assert opponent >= 0


def test_unique_route_import_ignores_a_conflicting_generic_module():
    previous = sys.modules.get("counter_route")
    sys.modules["counter_route"] = types.SimpleNamespace(_MARKET_PARAMS={})
    try:
        main = _load("adaptive_counter_collision", MAIN_PATH)
    finally:
        if previous is None:
            sys.modules.pop("counter_route", None)
        else:
            sys.modules["counter_route"] = previous

    assert Path(main.adaptive_route.__file__).resolve() == ROUTE_PATH.resolve()
    assert main.agent(_blank_obs())["farmer"]


def test_price_impact_and_inventory_helpers_cover_runtime_edges():
    route = _load("counter_route_helpers", ROUTE_PATH)
    main = _load("adaptive_counter_helpers", MAIN_PATH)
    obs = _blank_obs()
    obs["private"]["shed"] = {"MELON": 8}
    obs["private"]["inventories"] = [
        {"WHEAT": 2},
        {"MELON": 1, "UNKNOWN": 99},
    ]

    assert route._shape("linear", 3) == 3
    assert route._shape("sq", 3) == 9
    assert route._shape("sqrt", 9) == 3
    assert route._shape("log", 0) == 0
    assert route._shape("log10", 0) == 0
    with pytest.raises(ValueError):
        route._shape("bad", 1)
    assert route._market_price("MELON", 10_000) == 250
    assert route._is_sell(["SELL", "MELON", 2])
    assert not route._is_sell(["BUY_SEED", "MELON", 2])

    ranked = route._impact_slots(
        obs,
        {
            "farmer": ["PASS"],
            "hands": [],
            "market": [["SELL", "WHEAT", 2], ["SELL", "MELON", 8]],
        },
    )
    assert [order[1] for order in ranked["market"]] == ["MELON", "WHEAT"]

    assert main._shed(obs) == {"MELON": 8}
    assert main._already_selling([["SELL", "MELON", 3]], "MELON") == 3
    assert main._sale_value("MELON", 2, 10_000) > 0

    ordinary = {"farmer": ["PASS"], "hands": [], "market": []}
    assert main._augment(obs, ordinary) == ordinary
    full = dict(ordinary, market=[["HIRE"] for _ in range(main.MAX_ORDERS)])
    assert main._augment(obs, full) == full


def test_route_helpers_recover_from_missing_and_malformed_state():
    route = _load("counter_route_recovery", ROUTE_PATH)
    obs = _blank_obs()
    obs["farms"][0]["hands"] = [[0, 0], [1, 0]]

    aligned = route._align_hands(
        {"farmer": None, "hands": [["PASS"]], "market": None}, obs
    )
    assert aligned == {
        "farmer": ["PASS"],
        "hands": [["PASS"], ["PASS"]],
        "market": [],
    }
    assert route._tile_at(obs["farms"][0], [99, 99]) == "LOCKED"
    assert route._trace_actor_action(route._ACTIONS, 0, 999) == ["PASS"]
    assert route._impact_score(obs, ["SELL", "MELON", "bad"]) == 0
    assert route._impact_score(obs, ["PASS"]) == float("-inf")
    assert route._impact_slots(
        obs, {"farmer": ["PASS"], "hands": [], "market": [["SELL", "MELON", 1]]}
    )["market"] == [["SELL", "MELON", 1]]

    fallback = route.agent({"player": 0, "step": object(), "farms": []})
    assert fallback == {"farmer": ["PASS"], "hands": [], "market": []}


def test_weed_repair_digs_retries_replays_and_resets_by_seat():
    route = _load("adaptive_route_weed_sequence", ROUTE_PATH)
    obs = _blank_obs()
    obs["farms"][0]["farmer"] = [0, 0]
    obs["farms"][0]["tiles"][0][0] = {"kind": "WEED"}
    actions = [
        {"farmer": ["PLANT", "MELON"], "hands": [], "market": []},
        {"farmer": ["MOVE", "E"], "hands": [], "market": []},
        {"farmer": ["PASS"], "hands": [], "market": []},
    ]

    first = route._weed_repair_action(obs, actions[0], actions, 0)
    retry = route._weed_repair_action(obs, actions[1], actions, 1)
    replay = route._weed_repair_action(obs, actions[2], actions, 2)
    reset = route._weed_repair_action(obs, actions[0], actions, 0)

    assert first["farmer"] == ["DIG"]
    assert retry["farmer"] == ["PLANT", "MELON"]
    assert replay["farmer"] == ["MOVE", "E"]
    assert reset["farmer"] == ["DIG"]

    other = _blank_obs()
    other["player"] = 1
    other["farms"][1]["farmer"] = [0, 0]
    other["farms"][1]["tiles"][0][0] = {"kind": "WEED"}
    assert route._weed_repair_action(other, actions[0], actions, 0)["farmer"] == [
        "DIG"
    ]
    assert route._WEED_STATE[0] is not route._WEED_STATE[1]


def test_augmentation_failure_preserves_the_computed_route_action(monkeypatch):
    main = _load("adaptive_counter_preserve_base", MAIN_PATH)
    expected = {"farmer": ["PASS"], "hands": [], "market": [["HIRE"]]}
    monkeypatch.setattr(main.adaptive_route, "agent", lambda obs: expected)

    assert main.agent({"step": object()}) is expected
