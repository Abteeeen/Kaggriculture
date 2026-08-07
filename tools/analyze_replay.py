#!/usr/bin/env python3
"""Dissect a downloaded leaderboard replay.

Answers the questions that decide the game, for *both* players, so you can hold a
top agent's season next to your own:

  * what did they build, and when
  * how much labour did they hire, and how much of it went on walking
  * what did they sell, at what price, on which day
  * when did they buy land

    kaggle competitions episodes <SUBMISSION_ID>
    kaggle competitions replay <EPISODE_ID> -p ./replays
    python tools/analyze_replay.py replays/episode-90666168-replay.json
"""

import argparse
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from farmbot.constants import ANIMALS, CROPS, PRODUCTS  # noqa: E402

MOVES = ("NORTH", "SOUTH", "EAST", "WEST")


def census(farm):
    c = collections.Counter()
    for row in farm["tiles"]:
        for t in row:
            if t == "LOCKED":
                c["locked"] += 1
            elif t is None:
                c["empty"] += 1
            elif not isinstance(t, dict):
                continue
            elif t.get("kind") == "WEED":
                c["weed"] += 1
            elif t.get("kind") == "PLANT":
                c[t["crop"]] += 1
            elif t.get("animal"):
                c[t["animal"]] += 1
            else:
                c["structure"] += 1
    return c


def load(path):
    with open(path) as f:
        return json.load(f)


def analyse(replay, tpd=24):
    steps = replay["steps"]
    n_players = len(steps[0])
    out = []
    for p in range(n_players):
        ops = collections.Counter()
        sold = collections.Counter()
        sold_value = collections.Counter()
        bought = collections.Counter()
        hires = collections.Counter()      # by day
        land_days = []
        daily = []

        for i, step in enumerate(steps):
            obs = steps[i][0]["observation"]
            farms = obs.get("farms")
            if not farms:
                continue
            day = i // tpd
            prices = (obs.get("market") or {}).get("prices", {})

            act = step[p].get("action")
            if isinstance(act, dict):
                for u in [act.get("farmer")] + list(act.get("hands") or []):
                    if isinstance(u, list) and u:
                        ops[u[0]] += 1
                for o in (act.get("market") or []):
                    if not isinstance(o, list) or not o:
                        continue
                    if o[0] == "SELL" and len(o) >= 3:
                        # requested qty; the engine may fill fewer
                        sold[o[1]] += int(o[2])
                        sold_value[o[1]] += int(o[2]) * prices.get(o[1], 0)
                    elif o[0] in ("BUY_SEED", "BUY_ANIMAL", "BUY_PRODUCT") and len(o) >= 3:
                        bought[(o[0], o[1])] += int(o[2])
                    elif o[0] == "HIRE":
                        hires[day] += 1
                    elif o[0] == "BUY_LAND":
                        land_days.append(day)

            if i % tpd == tpd - 1:
                farm = farms[p]
                c = census(farm)
                daily.append((day, farm["money"], c, len(farm.get("hands", []))))

        total_ops = sum(ops.values()) or 1
        moves = sum(ops[m] for m in MOVES)
        out.append({
            "ops": ops, "sold": sold, "sold_value": sold_value, "bought": bought,
            "hires": hires, "land_days": land_days, "daily": daily,
            "move_pct": 100.0 * moves / total_ops,
            "pass_pct": 100.0 * ops["PASS"] / total_ops,
            "total_ops": total_ops,
            "final": steps[-1][p].get("reward"),
        })
    return out


def report(path, focus=None):
    replay = load(path)
    tpd = int((replay.get("configuration") or {}).get("turnsPerDay", 24) or 24)
    res = analyse(replay, tpd)
    names = [(replay.get("info", {}).get("TeamNames") or [None, None])[i]
             if replay.get("info") else None for i in range(len(res))]

    print("=" * 100)
    print(f"REPLAY {os.path.basename(path)}")
    for i, r in enumerate(res):
        print(f"  player {i}: {names[i] or '?':<28} final ${r['final'] or 0:>12,.0f}")
    print("=" * 100)

    for p, r in enumerate(res):
        if focus is not None and p != focus:
            continue
        print(f"\n{'='*100}\nPLAYER {p}  ({names[p] or '?'})   final ${r['final'] or 0:,.0f}")
        print("=" * 100)

        print(f"\n  ACTION BUDGET   {r['total_ops']:,} unit-actions   "
              f"movement {r['move_pct']:.1f}%   PASS {r['pass_pct']:.1f}%")
        for op, n in r["ops"].most_common(14):
            print(f"    {op:<20}{n:>7}  {100*n/r['total_ops']:5.1f}%")

        print(f"\n  LAND bought on days: {r['land_days'] or 'never'}")
        total_hires = sum(r["hires"].values())
        peak = max(r["hires"].values()) if r["hires"] else 0
        print(f"  HIRES {total_hires} total, peak {peak}/day")

        print("\n  FARM BY DAY")
        print(f"    {'day':>4}{'money':>11}{'hands':>7}  composition")
        for day, money, c, hands in r["daily"]:
            if day % 3 and day != len(r["daily"]) - 1:
                continue
            comp = " ".join(f"{k}:{v}" for k, v in c.most_common()
                            if k not in ("locked",) and v)
            print(f"    {day:>4}{money:>11,.0f}{hands:>7}  {comp}")

        print("\n  SOLD (requested units, and $ at quoted price)")
        for item in PRODUCTS:
            if r["sold"][item]:
                print(f"    {item:<12}{r['sold'][item]:>7} units   "
                      f"~${r['sold_value'][item]:>12,.0f}")
        print("\n  BOUGHT")
        for k, v in sorted(r["bought"].items()):
            print(f"    {k[0]:<14}{k[1]:<12}{v:>7}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("replay")
    ap.add_argument("--player", type=int, default=None,
                    help="only report this player index")
    args = ap.parse_args()
    report(args.replay, args.player)


if __name__ == "__main__":
    main()
