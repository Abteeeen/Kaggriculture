#!/usr/bin/env python3
"""Build and maintain opponent dossiers from downloaded replays.

Fingerprints every player in every replay, buckets them into archetypes, and
writes one dossier per archetype under `strategy/opponents/`. Re-running is safe
and idempotent: a repeat sighting of the same archetype updates the existing
file rather than creating a new one, and games are deduplicated by episode id.

Each dossier has two halves:

    everything above the NOTES marker is regenerated from replay data
    everything below it is hand-written and preserved across runs

so the counter-strategy you work out by hand is never clobbered by a refresh.

    python tools/scout.py replays/*.json
    python tools/scout.py --dir replays --me "Abhiram Anil"
"""

import argparse
import collections
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from farmbot.constants import ANIMALS, CROPS, PRODUCTS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "strategy", "opponents")
INDEX = os.path.join(ROOT, "strategy", "INDEX.md")
NOTES_MARKER = "<!-- NOTES: hand-written below this line, preserved across runs -->"
MOVES = ("NORTH", "SOUTH", "EAST", "WEST")


# --------------------------------------------------------------------------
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


def profile(replay, p, tpd=24):
    """Extract one player's season into a comparable summary."""
    steps = replay["steps"]
    ops = collections.Counter()
    sold = collections.Counter()
    sold_value = collections.Counter()
    hires = 0
    land_days = []
    peak = collections.Counter()
    peak_hands = 0
    day0 = None

    prev_shed = None
    for i, step in enumerate(steps):
        obs = steps[i][0]["observation"]
        farms = obs.get("farms")
        if not farms:
            continue
        prices = (obs.get("market") or {}).get("prices", {})
        act = step[p].get("action")
        pickups = collections.Counter()
        if isinstance(act, dict):
            for u in [act.get("farmer")] + list(act.get("hands") or []):
                if isinstance(u, list) and u:
                    ops[u[0]] += 1
                    if u[0] == "PICKUP" and len(u) >= 2:
                        pickups[u[1]] += int(u[2]) if len(u) >= 3 else 1
            for o in (act.get("market") or []):
                if not isinstance(o, list) or not o:
                    continue
                if o[0] == "HIRE":
                    hires += 1
                elif o[0] == "BUY_LAND":
                    land_days.append(i // tpd)

        # Sales are measured from the shed *emptying*, not from the SELL orders
        # issued. An order is a request: the engine fills only what is in the
        # shed and affordable, and several agents re-issue an oversized order
        # every single turn. Counting requests reported one opponent as selling
        # 8,700 strawberries in a season where ~300 is the realistic maximum.
        shed = ((steps[i][p].get("observation") or {}).get("private") or {}).get("shed")
        if shed is not None:
            if prev_shed is not None:
                for item in PRODUCTS:
                    drop = int(prev_shed.get(item, 0) or 0) - int(shed.get(item, 0) or 0)
                    drop -= pickups[item]          # picked up to carry, not sold
                    if drop > 0:
                        sold[item] += drop
                        sold_value[item] += drop * prices.get(item, 0)
            prev_shed = dict(shed)
        if i % tpd == tpd - 1:
            c = census(farms[p])
            for k, v in c.items():
                peak[k] = max(peak[k], v)
            peak_hands = max(peak_hands, len(farms[p].get("hands", [])))
            if i // tpd == 0:
                day0 = c

    total = sum(ops.values()) or 1
    return {
        "name": _team_name(replay, p),
        "final": float(steps[-1][p].get("reward") or 0),
        "ops": ops, "sold": sold, "sold_value": sold_value,
        "hires": hires, "land_days": land_days, "peak": peak,
        "peak_hands": peak_hands, "day0": day0 or collections.Counter(),
        "move_pct": 100.0 * sum(ops[m] for m in MOVES) / total,
        "pass_pct": 100.0 * ops["PASS"] / total,
        "total_ops": total,
    }


def _team_name(replay, p):
    info = replay.get("info") or {}
    names = info.get("TeamNames") or []
    if p < len(names) and names[p]:
        return str(names[p])
    return f"player{p}"


# --------------------------------------------------------------------------
def classify(pr):
    """Bucket a profile into an archetype. Repeat sightings must land here again."""
    crops = {c: pr["peak"][c] for c in CROPS if pr["peak"][c]}
    herd = sum(pr["peak"][a] for a in ANIMALS)
    top_crop = max(crops, key=crops.get) if crops else "NONE"
    n_land = len(pr["land_days"])

    if crops.get("STRAWBERRY", 0) >= 25 and herd >= 10:
        return "strawberry-herd-meta", (
            "The solved top-ladder build: ~42 strawberry tiles plus 8 cows and 6 sheep "
            "on 75 tiles, melons for the early bankroll, wheat late. Scores $120k+.")
    if crops.get("MELON", 0) >= 14 and herd <= 4:
        return "melon-monoculture", (
            "Nearly all tiles in melon, almost no livestock, often never buys land. "
            "Rides the melon price and converts to wheat once melons expire.")
    if herd >= 10 and crops.get("STRAWBERRY", 0) < 25:
        return "livestock-heavy", (
            "Large herd without the strawberry engine — leans on milk, wool and "
            "fertilizer income.")
    if n_land == 0 and sum(crops.values()) <= 25:
        return "smallholder", (
            "Never expands past the starting quadrant. Low ceiling; usually a "
            "half-finished or rule-based agent.")
    return "mixed-generalist", (
        "A spread of crops with a modest herd and no single dominant engine.")


# --------------------------------------------------------------------------
def render(archetype, blurb, sightings, games):
    L = []
    L.append(f"# Opponent archetype: `{archetype}`\n")
    L.append(f"{blurb}\n")
    L.append(f"**Sightings:** {len(sightings)} — "
             + ", ".join(sorted({s['name'] for s in sightings})) + "\n")

    scores = sorted((s["final"] for s in sightings), reverse=True)
    L.append(f"**Scores seen:** ${scores[0]:,.0f} high / ${scores[-1]:,.0f} low "
             f"/ ${sum(scores)/len(scores):,.0f} mean\n")

    ours = [g for g in games if g["us"] is not None]
    if ours:
        w = sum(1 for g in ours if g["us"] > g["them"])
        L.append(f"**Our record vs this archetype: {w}W-{len(ours)-w}L**\n")

    L.append("\n## What they build\n")
    L.append("| metric | value (median across sightings) |")
    L.append("|---|---|")
    med = _median_of
    L.append(f"| peak hands | {med(sightings, lambda s: s['peak_hands']):.0f} |")
    L.append(f"| total hires | {med(sightings, lambda s: s['hires']):.0f} |")
    L.append(f"| land purchases | {med(sightings, lambda s: len(s['land_days'])):.0f} "
             f"(days {sorted({d for s in sightings for d in s['land_days']})}) |")
    L.append(f"| movement % of actions | {med(sightings, lambda s: s['move_pct']):.1f}% |")
    L.append(f"| PASS % of actions | {med(sightings, lambda s: s['pass_pct']):.1f}% |")

    L.append("\n**Peak tile composition (median):**\n")
    keys = [k for k in list(CROPS) + list(ANIMALS)]
    L.append("| asset | tiles |")
    L.append("|---|---:|")
    for k in keys:
        v = med(sightings, lambda s, k=k: s["peak"][k])
        if v:
            L.append(f"| {k} | {v:.0f} |")

    L.append("\n**Day-0 opening (median):** "
             + ", ".join(f"{k} {med(sightings, lambda s, k=k: s['day0'][k]):.0f}"
                         for k in keys
                         if med(sightings, lambda s, k=k: s['day0'][k]) >= 1) + "\n")

    L.append("\n## What they sell\n")
    L.append("| product | units | ~revenue |")
    L.append("|---|---:|---:|")
    for p in PRODUCTS:
        u = med(sightings, lambda s, p=p: s["sold"][p])
        v = med(sightings, lambda s, p=p: s["sold_value"][p])
        if u:
            L.append(f"| {p} | {u:.0f} | ${v:,.0f} |")

    L.append("\n## Games\n")
    L.append("| episode | their score | our score | result |")
    L.append("|---|---:|---:|---|")
    for g in sorted(games, key=lambda g: g["episode"]):
        if g["us"] is None:
            L.append(f"| {g['episode']} | ${g['them']:,.0f} | — | (not our game) |")
        else:
            L.append(f"| {g['episode']} | ${g['them']:,.0f} | ${g['us']:,.0f} | "
                     f"{'**WIN**' if g['us'] > g['them'] else 'LOSS'} |")

    L.append(f"\n{NOTES_MARKER}\n")
    return "\n".join(L)


def _median_of(items, key):
    vals = sorted(key(i) for i in items)
    if not vals:
        return 0
    n = len(vals)
    return vals[n // 2] if n % 2 else (vals[n // 2 - 1] + vals[n // 2]) / 2.0


def preserve_notes(path, default):
    """Keep hand-written analysis below the marker."""
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        old = f.read()
    if NOTES_MARKER in old:
        return old.split(NOTES_MARKER, 1)[1].lstrip("\n")
    return default


DEFAULT_NOTES = """
## How to beat it

_Not yet worked out. Fill this in — it is preserved across `scout.py` runs._

## Why we lost / won

_Add a post-mortem here after each game against this archetype._
"""


# --------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("replays", nargs="*", help="replay json files")
    ap.add_argument("--dir", help="directory of replay json files")
    ap.add_argument("--me", default="Abhiram Anil",
                    help="our team name, to split us from the opponent")
    args = ap.parse_args()

    paths = list(args.replays)
    if args.dir:
        paths += sorted(glob.glob(os.path.join(args.dir, "*.json")))
    paths = [p for p in paths if os.path.basename(p) != "manifest.csv"]
    if not paths:
        raise SystemExit("no replays given")

    buckets = collections.defaultdict(lambda: {"blurb": "", "sightings": [], "games": []})
    for path in paths:
        with open(path) as f:
            replay = json.load(f)
        m = re.search(r"(\d{6,})", os.path.basename(path))
        episode = m.group(1) if m else os.path.basename(path)
        tpd = int((replay.get("configuration") or {}).get("turnsPerDay", 24) or 24)
        profs = [profile(replay, p, tpd) for p in range(len(replay["steps"][0]))]
        for p, pr in enumerate(profs):
            if pr["name"] == args.me:
                continue
            arch, blurb = classify(pr)
            other = profs[1 - p] if len(profs) == 2 else None
            b = buckets[arch]
            b["blurb"] = blurb
            b["sightings"].append(pr)
            b["games"].append({
                "episode": episode,
                "them": pr["final"],
                "us": other["final"] if other and other["name"] == args.me else None,
            })

    os.makedirs(OUT_DIR, exist_ok=True)
    lines = ["# Opponent archetype index\n",
             "Auto-maintained by `tools/scout.py`. Re-running refreshes the data "
             "sections and preserves hand-written notes.\n",
             "| archetype | sightings | our record | best score seen |",
             "|---|---:|---|---:|"]
    for arch in sorted(buckets):
        b = buckets[arch]
        ours = [g for g in b["games"] if g["us"] is not None]
        w = sum(1 for g in ours if g["us"] > g["them"])
        rec = f"{w}W-{len(ours)-w}L" if ours else "—"
        best = max(s["final"] for s in b["sightings"])
        lines.append(f"| [`{arch}`](opponents/{arch}.md) | {len(b['sightings'])} "
                     f"| {rec} | ${best:,.0f} |")

        path = os.path.join(OUT_DIR, f"{arch}.md")
        notes = preserve_notes(path, DEFAULT_NOTES)
        with open(path, "w", encoding="utf-8") as f:
            f.write(render(arch, b["blurb"], b["sightings"], b["games"]) + notes)
        print(f"wrote {os.path.relpath(path, ROOT)}  "
              f"({len(b['sightings'])} sightings)")

    with open(INDEX, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"wrote {os.path.relpath(INDEX, ROOT)}")


if __name__ == "__main__":
    main()
