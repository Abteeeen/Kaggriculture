#!/usr/bin/env python3
"""Economic analysis of Kaggriculture.

Two constraints bind, and confusing them is the classic way to lose this game:

  * **Tiles** — 25 at the start, 100 if you buy all three quadrants for $7000.
  * **Actions** — one per unit per turn. ~10 units x 24 turns x 30 days = 7200,
    and roughly 40% of those go on walking between tiles.

Land is cheap and labour is not, so the quantity to maximise is *dollars per
action*, not dollars per tile. Every premium market is also shallow enough to
saturate inside one season, so the marginal value of each activity collapses as
you scale it — which is what makes this an allocation problem rather than a
"find the best crop" problem.

    python tools/analyze.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from farmbot.constants import ANIMALS, CROPS, MARKET_PARAMS, PRODUCTS, SHOPS, fib  # noqa: E402
from farmbot.market import daily_town_drain, price_at  # noqa: E402

SEASON = 30
MOVE_OVERHEAD = 1.6      # actions per productive action, incl. walking


def sell_revenue(product, per_day, rival_mult=2.0, start_day=0):
    """Revenue from selling `per_day` units/day, with the town draining supply."""
    inv = MARKET_PARAMS[product]["I0"]
    total = 0.0
    for day in range(SEASON):
        shops = [s for s in list(SHOPS)[:min(8, day // 3)]]
        inv -= daily_town_drain(day, shops)[product]
        if day < start_day:
            continue
        whole = int(per_day)
        frac = per_day - whole
        for _ in range(whole):
            p = price_at(product, inv)
            total += p
            if p > 1:
                inv += rival_mult
        if frac:
            p = price_at(product, inv)
            total += p * frac
            if p > 1:
                inv += rival_mult * frac
    return total


def total_revenue(product, units, rival_mult=2.0, start_day=0):
    if units <= 0:
        return 0.0
    days = max(1, SEASON - start_day)
    return sell_revenue(product, units / days, rival_mult, start_day)


# --- per-tile season profiles ------------------------------------------------
def crop_profile(crop):
    """(units, actions, seed_cost, first_sale_day) for a tile replanted all season."""
    cd = CROPS[crop]
    day, units, acts, seed = 1, 0, 0, 0
    first = None
    while True:
        if cd["ongoing"]:
            span = cd["first_yield_day"] + cd["interval"] * (cd["max_yield"] - 1)
            u = cd["max_yield"]
            waters = set(range(0, span + 1, 2)) | set(
                range(cd["first_yield_day"], span + 1, cd["interval"]))
            a = 1 + len(waters) + cd["max_yield"]
        else:
            w_start = (cd["max_yield_day"] + 1) // 2
            harvest = cd["max_yield_day"]
            for d in range(w_start, cd["max_yield_day"] + 1):
                if 1 + (d - w_start + 1) >= cd["max_yield"]:
                    harvest = d
                    break
            u = min(cd["max_yield"], 1 + (harvest - w_start + 1))
            span = harvest
            waters = {0} | set(range(w_start, harvest + 1)) | set(range(0, harvest + 1, 2))
            a = 1 + len(waters) + 1
        if day + span > SEASON - 1:
            break
        if first is None:
            first = day + span
        units += u
        acts += a
        seed += cd["seed"]
        day += span + 1
    return units, acts, seed, (first if first is not None else SEASON)


def animal_profile(animal, place_day=2):
    """(product_units, fertilizer, actions, cost, wheat_eaten, first_sale_day)."""
    ad = ANIMALS[animal]
    live = SEASON - place_day
    prod_days = live - ad["first_yield_day"]
    if prod_days <= 0:
        return 0, 0, 0, ad["cost"], 0, SEASON
    ticks = prod_days // ad["interval"]
    per_tick = min(ad["max_held"], 1 + ad["interval"])   # CARE banks `interval` bonuses
    units = ticks * per_tick
    fert = live
    # build/place + feed + care each day, harvest per tick, collect fertilizer daily
    acts = 2 + live * 2 + ticks + fert
    return units, fert, acts, ad["cost"], live, place_day + ad["first_yield_day"]


ACTIVITIES = []
for c in CROPS:
    u, a, s, first = crop_profile(c)
    ACTIVITIES.append({"name": c, "product": c, "units": u, "fert": 0,
                       "acts": a, "cost": s, "wheat": 0, "first": first})
for an in ANIMALS:
    u, f, a, cost, wheat, first = animal_profile(an)
    ACTIVITIES.append({"name": an, "product": ANIMALS[an]["product"], "units": u,
                       "fert": f, "acts": a, "cost": cost, "wheat": wheat, "first": first})


def report():
    print("=" * 100)
    print("1) REALISED PRICE vs SELL RATE — every premium market is shallow")
    print("=" * 100)
    print(f"{'product':<12}{'base':>6}" + "".join(f"{str(r)+'/day':>9}" for r in (1, 2, 5, 10, 20, 40, 80)))
    for p in PRODUCTS:
        row = [sell_revenue(p, r) / (r * SEASON) for r in (1, 2, 5, 10, 20, 40, 80)]
        print(f"{p:<12}{MARKET_PARAMS[p]['base']:>6}" + "".join(f"{v:>9.0f}" for v in row))
    print("  Wheat and egg use a log glut curve (above_target 0.20): they hold ~75% of base")
    print("  at ANY volume. Everything else collapses. That asymmetry is the whole game.")

    print()
    print("=" * 100)
    print("2) DOLLARS PER ACTION — the real ranking (first tile of each type)")
    print("=" * 100)
    print(f"{'activity':<12}{'product':>11}{'units':>7}{'acts':>6}{'+move':>7}"
          f"{'cost':>7}{'gross':>9}{'net':>9}{'$/action':>10}")
    rows = []
    for a in ACTIVITIES:
        gross = total_revenue(a["product"], a["units"], start_day=a["first"])
        gross += total_revenue("FERTILIZER", a["fert"], start_day=a["first"])
        wheat_cost = a["wheat"] * 35
        net = gross - a["cost"] - wheat_cost
        acts = a["acts"] * MOVE_OVERHEAD
        rows.append((net / acts, a["name"], a["product"], a["units"], a["acts"],
                     acts, a["cost"] + wheat_cost, gross, net))
    for r in sorted(rows, reverse=True):
        print(f"{r[1]:<12}{r[2]:>11}{r[3]:>7}{r[4]:>6}{r[5]:>7.0f}"
              f"{r[6]:>7.0f}{r[7]:>9,.0f}{r[8]:>9,.0f}{r[0]:>10.1f}")
    print("  Melon dominates per action but saturates its market after ~9 tiles.")
    print("  Animals look weak per action until you count the fertilizer they drop.")

    print()
    print("=" * 100)
    print("3) LABOUR COST — hiring is nearly free until the 12th hand")
    print("=" * 100)
    print(f"{'hands':>6}{'marginal':>10}{'$/day':>8}{'$/season':>10}{'units':>7}"
          f"{'actions/day':>13}{'productive':>12}")
    cum = 0
    for n in range(0, 17):
        if n:
            cum += fib(n - 1)
        if n in (0, 4, 6, 8, 10, 11, 12, 13, 14, 16):
            acts = (n + 1) * 24
            print(f"{n:>6}{(fib(n-1) if n else 0):>10}{cum:>8}{cum*SEASON:>10,}"
                  f"{n+1:>7}{acts:>13}{acts/MOVE_OVERHEAD:>12.0f}")

    print()
    print("=" * 100)
    print("4) ALLOCATION — greedy under BOTH a tile cap and an action budget")
    print("=" * 100)
    for tiles, hands, label in ((25, 6, "NW only, 6 hands"),
                                (50, 8, "2 quadrants, 8 hands"),
                                (100, 11, "all land, 11 hands"),
                                (100, 14, "all land, 14 hands")):
        budget = (hands + 1) * 24 * SEASON / MOVE_OVERHEAD
        allocate(tiles, budget, hands, label)


def _greedy(n_tiles, action_budget, lam):
    """Greedy fill maximising gain per unit of a blended tile+action price.

    Two constraints bind at different farm sizes: on 25 tiles land is scarce and
    labour is idle, on 100 tiles it flips. Ranking by gain/action gets the small
    farm right and the big farm badly wrong (it fills the board with wheat).
    ``lam`` is the shadow price of an action; sweeping it and keeping the best
    outcome approximates the LP dual of the two-constraint knapsack.
    """
    counts = {a["name"]: 0 for a in ACTIVITIES}
    sold = {p: 0.0 for p in PRODUCTS}
    used = 0.0
    cur = 0.0

    def revenue_of(totals):
        return sum(total_revenue(p, totals[p]) for p in PRODUCTS if totals[p] > 0)

    for _ in range(n_tiles):
        best, best_rate, best_gain = None, 0.0, 0.0
        for a in ACTIVITIES:
            if a["units"] <= 0 or used + a["acts"] > action_budget:
                continue
            trial = dict(sold)
            trial[a["product"]] += a["units"]
            trial["FERTILIZER"] += a["fert"]
            gain = revenue_of(trial) - cur - a["cost"] - a["wheat"] * 35
            rate = gain / (1.0 + lam * a["acts"])
            if rate > best_rate:
                best, best_rate, best_gain = a, rate, gain
        if best is None or best_gain <= 0:
            break
        counts[best["name"]] += 1
        sold[best["product"]] += best["units"]
        sold["FERTILIZER"] += best["fert"]
        used += best["acts"]
        cur = revenue_of(sold)
    return counts, sold, used, cur


def allocate(n_tiles, action_budget, hands, label):
    labour = sum(fib(i) for i in range(hands)) * SEASON
    best = None
    for lam in (0.0, 0.002, 0.005, 0.01, 0.02, 0.04, 0.08, 0.15, 0.3, 1.0):
        counts, sold, used, cur = _greedy(n_tiles, action_budget, lam)
        cost = sum(counts[a["name"]] * (a["cost"] + a["wheat"] * 35) for a in ACTIVITIES)
        net = cur - cost - labour
        if best is None or net > best[0]:
            best = (net, counts, sold, used, cur, cost, lam)
    net, counts, sold, used, cur, cost, lam = best
    print(f"\n  --- {label} ---")
    print("    " + "  ".join(f"{a['name']}x{counts[a['name']]}"
                             for a in ACTIVITIES if counts[a["name"]]))
    print(f"    tiles {sum(counts.values())}/{n_tiles}   actions {used:,.0f}/{action_budget:,.0f}"
          f"   (action shadow price {lam})")
    print(f"    gross ${cur:,.0f}  - inputs ${cost:,.0f}  - labour ${labour:,.0f}"
          f"  = NET ${net:,.0f}")
    return counts


if __name__ == "__main__":
    report()
