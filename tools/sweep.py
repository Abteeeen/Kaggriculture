#!/usr/bin/env python3
"""Parameter sweep over farmbot/config.py tunables.

Every knob is read from the environment, so a sweep just re-runs the arena with
different env vars. Uses the *same* seeds for every setting so comparisons are
paired rather than noisy.

    python tools/sweep.py --games 8 HERD_SLACK=6,10,14,20
    python tools/sweep.py --games 8 MAX_HANDS=8,11,14 RESERVE_PREMIUM=0.3,0.45,0.6
"""

import argparse
import itertools
import os
import statistics
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run(env_overrides, games, seed0, opp, jobs):
    env = dict(os.environ)
    for k, v in env_overrides.items():
        env["FARMBOT_" + k] = str(v)
    env["PYTHONPATH"] = ROOT + os.pathsep + env.get("PYTHONPATH", "")
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "tools", "arena.py"), "farmbot", opp,
         "--games", str(games), "--seed0", str(seed0), "--jobs", str(jobs), "--quiet"],
        capture_output=True, text=True, env=env, cwd=ROOT,
    )
    scores, wins, n = None, None, None
    for line in out.stdout.splitlines():
        if "win rate" in line:
            frag = line.split("win rate")[1].split("=")[0].strip()
            wins, n = (int(x) for x in frag.split("/"))
        if line.strip().startswith("farmbot") and "mean $" in line:
            parts = line.replace(",", "").split("$")
            scores = (float(parts[1].split()[0]), float(parts[2].split()[0]),
                      float(parts[3].split()[0]))
    if scores is None:
        return None
    return {"mean": scores[0], "median": scores[1], "min": scores[2],
            "wins": wins, "n": n, "stderr": out.stderr[-400:]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("params", nargs="+", help="NAME=v1,v2,v3")
    ap.add_argument("--games", type=int, default=8)
    ap.add_argument("--seed0", type=int, default=2000)
    ap.add_argument("--opp", default="starter")
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    args = ap.parse_args()

    names, value_lists = [], []
    for spec in args.params:
        name, values = spec.split("=", 1)
        names.append(name)
        value_lists.append(values.split(","))

    combos = list(itertools.product(*value_lists))
    print(f"{len(combos)} settings x {args.games} games vs {args.opp}\n")
    if "dumper" in args.opp:
        print("WARNING: baselines/dumper.py imports farmbot.planner, so FARMBOT_* env\n"
              "vars change BOTH agents. Results are only trustworthy for knobs the\n"
              "dumper does not reach (market/reserve settings). For labour, land and\n"
              "herd knobs, sweep against 'starter' or a frozen copy of the agent.\n")
    header = "".join(f"{n[:14]:>16}" for n in names)
    print(header + f"{'mean':>12}{'median':>12}{'min':>12}{'wins':>8}")
    print("-" * (len(header) + 44))

    results = []
    for combo in combos:
        overrides = dict(zip(names, combo))
        r = run(overrides, args.games, args.seed0, args.opp, args.jobs)
        if r is None:
            print("".join(f"{v:>16}" for v in combo) + "   FAILED")
            continue
        results.append((r["mean"], r["min"], overrides, r))
        print("".join(f"{v:>16}" for v in combo)
              + f"{r['mean']:>12,.0f}{r['median']:>12,.0f}{r['min']:>12,.0f}"
              + f"{str(r['wins'])+'/'+str(r['n']):>8}")

    if results:
        results.sort(key=lambda r: (r[0], r[1]), reverse=True)
        best = results[0]
        print(f"\nbest by mean: {best[2]}  ->  ${best[0]:,.0f} "
              f"(median ${best[3]['median']:,.0f}, min ${best[3]['min']:,.0f})")
        print("Prefer a setting with a high *min* too — the leaderboard plays many")
        print("games and one collapse costs more rating than one blowout wins.")


if __name__ == "__main__":
    main()
