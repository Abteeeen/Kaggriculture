#!/usr/bin/env python3
"""Head-to-head arena for Kaggriculture agents.

Runs N seeded games, alternating seats so neither agent gets a positional edge,
and reports win rate with a binomial confidence interval plus score stats.

    python tools/arena.py --games 20 farmbot starter
    python tools/arena.py --games 40 --jobs 8 farmbot random
    python tools/arena.py --games 10 --profile farmbot starter
"""

import argparse
import math
import os
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

BUILTINS = {"random", "pass", "starter"}


def _resolve(name):
    """Agent name -> something kaggle_environments.run accepts."""
    if name in BUILTINS:
        return name
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        f"{name}.py")
    if os.path.exists(path):
        return path
    if name == "farmbot":
        return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "main.py")
    if os.path.exists(name):
        return name
    raise SystemExit(f"unknown agent: {name}")


def play(args):
    a_name, b_name, seed, swap, episode_steps = args
    from kaggle_environments import make

    a, b = _resolve(a_name), _resolve(b_name)
    left, right = (b, a) if swap else (a, b)
    env = make("kaggriculture",
               configuration={"episodeSteps": episode_steps, "seed": seed},
               debug=False)
    t0 = time.time()
    env.run([left, right])
    elapsed = time.time() - t0

    final = env.steps[-1]
    scores = [float(s.reward or 0) for s in final]
    statuses = [s.status for s in final]
    a_score, b_score = (scores[1], scores[0]) if swap else (scores[0], scores[1])
    a_status = statuses[1] if swap else statuses[0]
    b_status = statuses[0] if swap else statuses[1]
    return {"seed": seed, "swap": swap, "a": a_score, "b": b_score,
            "a_status": a_status, "b_status": b_status, "secs": elapsed}


def wilson(k, n, z=1.96):
    if n == 0:
        return 0.0, 0.0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("agent_a")
    ap.add_argument("agent_b", nargs="?", default="starter")
    ap.add_argument("--games", type=int, default=10)
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--steps", type=int, default=720)
    ap.add_argument("--seed0", type=int, default=1000)
    ap.add_argument("--quiet", action="store_true")
    args = ap.parse_args()

    tasks = []
    for i in range(args.games):
        tasks.append((args.agent_a, args.agent_b, args.seed0 + i, i % 2 == 1, args.steps))

    results = []
    t0 = time.time()
    if args.jobs <= 1:
        for t in tasks:
            results.append(play(t))
            if not args.quiet:
                _line(results[-1], args)
    else:
        with ProcessPoolExecutor(max_workers=args.jobs) as ex:
            futs = {ex.submit(play, t): t for t in tasks}
            for f in as_completed(futs):
                try:
                    r = f.result()
                except Exception as exc:                       # noqa: BLE001
                    print(f"  game failed: {exc}", file=sys.stderr)
                    continue
                results.append(r)
                if not args.quiet:
                    _line(r, args)

    if not results:
        raise SystemExit("no games completed")

    wins = sum(1 for r in results if r["a"] > r["b"])
    ties = sum(1 for r in results if r["a"] == r["b"])
    n = len(results)
    lo, hi = wilson(wins, n)
    a_scores = [r["a"] for r in results]
    b_scores = [r["b"] for r in results]
    errors = [r for r in results if r["a_status"] not in ("DONE", "ACTIVE")]

    print()
    print("=" * 72)
    print(f"  {args.agent_a}  vs  {args.agent_b}      ({n} games, {time.time()-t0:.0f}s)")
    print("=" * 72)
    print(f"  win rate    {wins}/{n} = {100*wins/n:5.1f}%   "
          f"(95% CI {100*lo:.0f}-{100*hi:.0f}%)   ties: {ties}")
    print(f"  {args.agent_a:<12} mean ${statistics.mean(a_scores):>10,.0f}   "
          f"median ${statistics.median(a_scores):>10,.0f}   "
          f"min ${min(a_scores):>9,.0f}   max ${max(a_scores):>10,.0f}")
    print(f"  {args.agent_b:<12} mean ${statistics.mean(b_scores):>10,.0f}   "
          f"median ${statistics.median(b_scores):>10,.0f}   "
          f"min ${min(b_scores):>9,.0f}   max ${max(b_scores):>10,.0f}")
    print(f"  mean margin ${statistics.mean(a - b for a, b in zip(a_scores, b_scores)):>+11,.0f}")
    print(f"  slowest game {max(r['secs'] for r in results):.0f}s  "
          f"(720-turn budget is {720}s of agent time)")
    if errors:
        print(f"  !! {len(errors)} games where {args.agent_a} did not finish cleanly: "
              f"{sorted({r['a_status'] for r in errors})}")
    return 0 if wins > n / 2 else 1


def _line(r, args):
    mark = "W" if r["a"] > r["b"] else ("T" if r["a"] == r["b"] else "L")
    print(f"  [{mark}] seed {r['seed']:<5} {args.agent_a}=${r['a']:>10,.0f}  "
          f"{args.agent_b}=${r['b']:>10,.0f}  ({r['secs']:.0f}s)")


if __name__ == "__main__":
    sys.exit(main())
