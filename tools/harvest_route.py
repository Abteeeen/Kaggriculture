#!/usr/bin/env python3
"""Harvest a played season out of a replay and emit a route agent.

This is the technique behind the public v22 artifact, generalised and made
repeatable. Every finished Kaggriculture episode leaves a public replay
containing both players' full action lists, so a strong season can be lifted
out and replayed move-for-move.

    python tools/harvest_route.py --list                       # rank candidates
    python tools/harvest_route.py --episode 90713117 --seat 1 \
        --out agents/harvested --name "v1"

What you get is a self-contained agent directory: the 719 recorded turns as one
compressed blob, plus a reactive shell for the few things a frozen script cannot
handle (see agents/harvested/main.py).

Two cautions, both learned the hard way:

* **A route is a recording, not a strategy.** It reproduces the *actions* of a
  season, not the reasoning. Harvest a game won against a weak opponent and you
  freeze a trajectory that only worked because nobody contested the market.
  `--list` therefore ranks by score *and* shows the opponent's score; prefer a
  high score against a strong opponent.
* **Provenance travels with the route.** The emitted agent records the episode,
  seat and team name it came from. Do not strip it.
"""

import argparse
import base64
import glob
import json
import os
import re
import sys
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TPD = 24


def _episode_id(path):
    m = re.search(r"(\d{6,})", os.path.basename(path))
    return m.group(1) if m else os.path.basename(path)


def candidates(replay_dir, min_steps=700):
    rows = []
    for path in glob.glob(os.path.join(replay_dir, "*.json")):
        try:
            with open(path) as f:
                replay = json.load(f)
        except Exception:                                   # noqa: BLE001
            continue
        steps = replay.get("steps") or []
        if len(steps) < min_steps:
            continue
        names = (replay.get("info") or {}).get("TeamNames") or []
        for seat in range(len(steps[0])):
            score = float(steps[-1][seat].get("reward") or 0)
            rival = float(steps[-1][1 - seat].get("reward") or 0)
            rows.append({
                "score": score, "rival": rival, "episode": _episode_id(path),
                "seat": seat, "team": names[seat] if seat < len(names) else "?",
                "path": path,
            })
    rows.sort(key=lambda r: -r["score"])
    return rows


def extract(path, seat):
    """Pull one seat's per-turn actions out of a replay."""
    with open(path) as f:
        replay = json.load(f)
    route = []
    for step in replay["steps"]:
        action = step[seat].get("action")
        if not isinstance(action, dict):
            action = {"farmer": ["PASS"], "hands": [], "market": []}
        route.append({
            "farmer": action.get("farmer") or ["PASS"],
            "hands": action.get("hands") or [],
            "market": action.get("market") or [],
        })
    # The final recorded step carries no action; drop it so len == episodeSteps-1.
    while route and route[-1] == {"farmer": ["PASS"], "hands": [], "market": []}:
        route.pop()
    return route, replay


def encode(route):
    raw = json.dumps(route, separators=(",", ":")).encode()
    return base64.b85encode(zlib.compress(raw, 9)).decode(), len(raw)


def chunk(blob, width=100):
    return "\n".join("    '%s'" % blob[i:i + width] for i in range(0, len(blob), width))


def emit(out_dir, name, blob, meta):
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "route_data.py"), "w") as f:
        f.write(f'''"""Recorded season, harvested from a public Kaggriculture replay.

PROVENANCE — do not strip.
    episode : {meta['episode']}
    seat    : {meta['seat']}
    team    : {meta['team']}
    score   : ${meta['score']:,.0f}   (opponent ${meta['rival']:,.0f})
    turns   : {meta['turns']}
    raw     : {meta['raw_bytes']:,} bytes JSON before compression

Produced by tools/harvest_route.py. Every finished episode leaves a public
replay containing both players' actions; this is one seat's season, replayed
move-for-move.
"""

import base64
import json
import zlib

PROVENANCE = {meta!r}

ACTIONS = json.loads(zlib.decompress(base64.b85decode((
{chunk(blob)}
))))
''')
    return os.path.join(out_dir, "route_data.py")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--replays", default=None, help="directory of replay json")
    ap.add_argument("--list", action="store_true", help="rank harvest candidates")
    ap.add_argument("--episode")
    ap.add_argument("--seat", type=int)
    ap.add_argument("--out", default=os.path.join(ROOT, "agents", "harvested"))
    ap.add_argument("--name", default="harvested")
    ap.add_argument("--top", type=int, default=15)
    args = ap.parse_args()

    replay_dir = args.replays or os.environ.get("KAGG_REPLAYS") or os.path.join(ROOT, "replays")
    if not os.path.isdir(replay_dir):
        raise SystemExit(f"no replay directory at {replay_dir} (use --replays)")

    rows = candidates(replay_dir)
    if not rows:
        raise SystemExit("no complete replays found")

    if args.list or not args.episode:
        print(f"{'score':>11}{'opponent':>11}  {'episode':<11}{'seat':>4}  team")
        for r in rows[:args.top]:
            print(f"{r['score']:>11,.0f}{r['rival']:>11,.0f}  {r['episode']:<11}"
                  f"{r['seat']:>4}  {r['team']}")
        print("\nPrefer a high score against a *strong* opponent — a route won against")
        print("a weak bot freezes a season nobody contested.")
        if not args.episode:
            return

    match = [r for r in rows if r["episode"] == str(args.episode)
             and (args.seat is None or r["seat"] == args.seat)]
    if not match:
        raise SystemExit(f"episode {args.episode} seat {args.seat} not found")
    row = max(match, key=lambda r: r["score"])

    route, _replay = extract(row["path"], row["seat"])
    blob, raw = encode(route)
    meta = {"episode": row["episode"], "seat": row["seat"], "team": row["team"],
            "score": row["score"], "rival": row["rival"], "turns": len(route),
            "raw_bytes": raw, "name": args.name}
    path = emit(args.out, args.name, blob, meta)
    print(f"\nharvested {len(route)} turns from episode {row['episode']} seat {row['seat']}"
          f" ({row['team']}, ${row['score']:,.0f})")
    print(f"wrote {os.path.relpath(path, ROOT)}  "
          f"({raw:,} bytes JSON -> {len(blob):,} chars encoded)")


if __name__ == "__main__":
    main()
