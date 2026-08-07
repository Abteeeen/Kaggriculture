#!/usr/bin/env python3
"""Play one game and dissect it: where the money came from and where it leaked.

    python tools/inspect_game.py --seed 7 --opp starter
"""

import argparse
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from farmbot.constants import ANIMALS, CROPS, MARKET_PARAMS, PRODUCTS  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--opp", default="starter")
    ap.add_argument("--steps", type=int, default=720)
    ap.add_argument("--seat", type=int, default=0)
    args = ap.parse_args()

    from kaggle_environments import make
    from main import agent

    env = make("kaggriculture",
               configuration={"episodeSteps": args.steps, "seed": args.seed},
               debug=True)
    line = [agent, args.opp] if args.seat == 0 else [args.opp, agent]
    env.run(line)

    me = args.seat
    steps = env.steps
    tpd = 24

    print("=" * 96)
    print(f"DAILY TRACE   (seed {args.seed}, vs {args.opp})")
    print("=" * 96)
    print(f"{'day':>4}{'money':>10}{'opp':>10}{'plants':>8}{'animals':>9}{'struct':>8}"
          f"{'empty':>7}{'weeds':>7}{'shed':>6}{'hands':>7}   market prices")
    for day in range(0, args.steps // tpd):
        idx = min(day * tpd + tpd - 1, len(steps) - 1)
        s = steps[idx][me].observation
        s0 = steps[idx][0].observation
        farms = s0.get("farms") or s.get("farms")
        farm = farms[me]
        opp = farms[1 - me]
        c = census(farm)
        priv = s.get("private") or {}
        shed = sum(int(v or 0) for v in (priv.get("shed") or {}).values())
        prices = (s0.get("market") or {}).get("prices", {})
        pstr = " ".join(f"{p[:4]}:{prices.get(p,0)}" for p in
                        ("WHEAT", "EGG", "MELON", "STRAWBERRY", "MILK", "FERTILIZER"))
        print(f"{day:>4}{farm['money']:>10,.0f}{opp['money']:>10,.0f}{c['plant']:>8}"
              f"{c['animal']:>9}{c['struct']:>8}{c['empty']:>7}{c['weed']:>7}"
              f"{shed:>6}{len(farm.get('hands', [])):>7}   {pstr}")

    # --- what did we actually sell? -------------------------------------
    sold = collections.Counter()
    revenue = collections.Counter()
    bought = collections.Counter()
    hires = 0
    lands = 0
    op_counts = collections.Counter()
    prev_prices = None
    for i, st in enumerate(steps[:-1]):
        act = steps[i + 1][me].action if i + 1 < len(steps) else None
        act = st[me].action
        if not isinstance(act, dict):
            continue
        for o in (act.get("market") or []):
            if not isinstance(o, list) or not o:
                continue
            if o[0] == "SELL" and len(o) >= 3:
                sold[o[1]] += int(o[2])
            elif o[0] in ("BUY_SEED", "BUY_ANIMAL", "BUY_PRODUCT") and len(o) >= 3:
                bought[(o[0], o[1])] += int(o[2])
            elif o[0] == "HIRE":
                hires += 1
            elif o[0] == "BUY_LAND":
                lands += 1
        for unit_act in [act.get("farmer")] + list(act.get("hands") or []):
            if isinstance(unit_act, list) and unit_act:
                op_counts[unit_act[0]] += 1

    print()
    print("=" * 96)
    print("SELL ORDERS ISSUED (requested quantity; engine may fill fewer)")
    print("=" * 96)
    for p in PRODUCTS:
        if sold[p]:
            print(f"  {p:<12} {sold[p]:>6} units   base ${MARKET_PARAMS[p]['base']}")
    print("\nPURCHASES")
    for k, v in sorted(bought.items()):
        print(f"  {k[0]:<12} {k[1]:<12} {v:>6}")
    print(f"  HIRE orders {hires}   BUY_LAND orders {lands}")

    print()
    print("=" * 96)
    print("ACTION BUDGET — where unit-turns went")
    print("=" * 96)
    total = sum(op_counts.values())
    moves = sum(op_counts[m] for m in ("NORTH", "SOUTH", "EAST", "WEST"))
    for op, n in op_counts.most_common():
        print(f"  {op:<20}{n:>7}  {100*n/total:5.1f}%")
    print(f"  {'-'*40}")
    print(f"  {'TOTAL':<20}{total:>7}")
    print(f"  movement {100*moves/total:.1f}%   PASS {100*op_counts['PASS']/total:.1f}%"
          f"   productive {100*(total-moves-op_counts['PASS'])/total:.1f}%")

    final = steps[-1]
    print()
    print(f"FINAL: me=${final[me].reward:,.0f}  opp=${final[1-me].reward:,.0f}")


def census(farm):
    c = {"empty": 0, "weed": 0, "plant": 0, "animal": 0, "struct": 0, "locked": 0}
    for row in farm["tiles"]:
        for t in row:
            if t == "LOCKED":
                c["locked"] += 1
            elif t is None:
                c["empty"] += 1
            elif t.get("kind") == "WEED":
                c["weed"] += 1
            elif t.get("kind") == "PLANT":
                c["plant"] += 1
            elif t.get("animal"):
                c["animal"] += 1
            else:
                c["struct"] += 1
    return c


if __name__ == "__main__":
    main()
