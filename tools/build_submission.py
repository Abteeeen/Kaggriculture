#!/usr/bin/env python3
"""Build and verify submission.tar.gz.

Does three things a bare `tar -czf` does not:
  * excludes __pycache__ (stale bytecode is an avoidable risk, and it bloats the archive)
  * extracts the result to a scratch directory and plays a real game from there,
    which is the only way to catch import-path and loader mistakes
  * checks the 100 MiB submission limit

    python tools/build_submission.py
    python tools/build_submission.py --no-verify     # skip the test game
"""

import argparse
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIMIT_BYTES = 100 * 1024 * 1024
INCLUDE = ["main.py", "farmbot"]


def _filter(info):
    parts = info.name.split("/")
    if "__pycache__" in parts or info.name.endswith((".pyc", ".pyo")):
        return None
    return info


def build(out_path):
    with tarfile.open(out_path, "w:gz") as tar:
        for name in INCLUDE:
            src = os.path.join(ROOT, name)
            if not os.path.exists(src):
                raise SystemExit(f"missing {name} — run from the repo root")
            tar.add(src, arcname=name, filter=_filter)
    return os.path.getsize(out_path)


def verify(out_path, seed=3, steps=720):
    """Extract to a clean dir and play a real game from there."""
    tmp = tempfile.mkdtemp(prefix="kagg-sub-")
    try:
        with tarfile.open(out_path) as tar:
            tar.extractall(tmp)
        script = (
            "from kaggle_environments import make\n"
            f"env = make('kaggriculture', configuration={{'episodeSteps':{steps},"
            f"'seed':{seed}}}, debug=True)\n"
            "env.run(['main.py','starter'])\n"
            "f = env.steps[-1]\n"
            "print('RESULT', f[0].reward, f[0].status, f[1].reward)\n"
        )
        proc = subprocess.run([sys.executable, "-c", script], cwd=tmp,
                              capture_output=True, text=True)
        line = next((l for l in proc.stdout.splitlines() if l.startswith("RESULT")), None)
        if line is None:
            print(proc.stdout[-2000:])
            print(proc.stderr[-2000:], file=sys.stderr)
            raise SystemExit("verification FAILED — the agent did not finish a game")
        _, ours, status, theirs = line.split()
        ours, theirs = float(ours), float(theirs)
        if status != "DONE":
            raise SystemExit(f"verification FAILED — status {status}")
        if ours <= 3000:
            raise SystemExit(
                f"verification FAILED — scored {ours:,.0f}, i.e. at or below the "
                "$3000 starting bank. The agent almost certainly crashed on load "
                "and was replaced by a no-op. Check main.py.")
        return ours, theirs
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.path.join(ROOT, "submission.tar.gz"))
    ap.add_argument("--no-verify", action="store_true")
    ap.add_argument("--seed", type=int, default=3)
    args = ap.parse_args()

    size = build(args.out)
    print(f"built {args.out}  ({size/1024:.0f} KiB)")
    if size > LIMIT_BYTES:
        raise SystemExit(f"too big: {size/1024/1024:.1f} MiB > 100 MiB limit")

    with tarfile.open(args.out) as tar:
        names = tar.getnames()
    assert "main.py" in names, "main.py must be at the archive root"
    assert not any("__pycache__" in n for n in names), "__pycache__ leaked in"
    print(f"contents ok: {len(names)} entries, main.py at root, no bytecode")

    if args.no_verify:
        print("skipped verification (--no-verify)")
        return
    ours, theirs = verify(args.out, args.seed)
    print(f"verified: played a full game from a clean extract — "
          f"us ${ours:,.0f} vs starter ${theirs:,.0f}")
    print("\nready to submit:")
    print(f"  kaggle competitions submit kaggriculture -f {os.path.basename(args.out)} "
          f"-m \"your message\"")


if __name__ == "__main__":
    main()
