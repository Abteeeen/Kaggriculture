#!/usr/bin/env python3
"""Build and smoke-test the adaptive counter submission archive."""

import argparse
import gzip
import io
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
import tempfile


ROOT = Path(__file__).resolve().parents[1]
AGENT_DIR = ROOT / "agents" / "adaptive_counter"
LIMIT_BYTES = 100 * 1024 * 1024
FILES = {
    AGENT_DIR / "main.py": "main.py",
    AGENT_DIR / "kaggriculture_adaptive_route.py": "kaggriculture_adaptive_route.py",
    AGENT_DIR / "ATTRIBUTION.md": "ATTRIBUTION.md",
    ROOT / "agents" / "hybrid" / "ATTRIBUTION.md": "UPSTREAM_ATTRIBUTION.md",
}


def build(output: Path) -> int:
    """Create an archive with Kaggle's required root-level ``main.py``."""
    manifest = list(FILES.items())
    for source, _ in manifest:
        if not source.is_file():
            raise SystemExit(f"missing submission file: {source}")

    output = output.resolve()
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=f".{output.name}.", suffix=".tmp", dir=output.parent
    )
    os.close(descriptor)
    temporary = Path(temporary_name)
    try:
        with temporary.open("wb") as raw:
            with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as gz:
                with tarfile.open(fileobj=gz, mode="w") as archive:
                    for source, archive_name in manifest:
                        payload = source.read_bytes()
                        info = tarfile.TarInfo(archive_name)
                        info.size = len(payload)
                        info.mode = 0o644
                        info.mtime = 0
                        info.uid = info.gid = 0
                        info.uname = info.gname = ""
                        archive.addfile(info, fileobj=io.BytesIO(payload))
        size = temporary.stat().st_size
        if size > LIMIT_BYTES:
            raise SystemExit(
                f"archive is {size / 1024 / 1024:.1f} MiB; limit is 100 MiB"
            )
        os.replace(temporary, output)
        return size
    finally:
        temporary.unlink(missing_ok=True)


def verify(output: Path, seed: int, seat: int = 0) -> tuple[float, float]:
    """Extract the archive and play a complete game through Kaggle's loader."""
    if seat not in (0, 1):
        raise ValueError("seat must be 0 or 1")
    temp_dir = Path(tempfile.mkdtemp(prefix="kagg-adaptive-sub-"))
    try:
        with tarfile.open(output) as archive:
            archive.extractall(temp_dir)
        script = (
            "from kaggle_environments import make\n"
            f"env=make('kaggriculture',configuration={{'episodeSteps':720,'seed':{seed}}},debug=True)\n"
            f"agents=['starter','starter']; agents[{seat}]='main.py'\n"
            "env.run(agents)\n"
            "last=env.steps[-1]\n"
            f"print('RESULT',last[{seat}].reward,last[{seat}].status,last[{1 - seat}].reward)\n"
        )
        result = subprocess.run(
            [sys.executable, "-c", script],
            cwd=temp_dir,
            capture_output=True,
            text=True,
            timeout=1200,
            check=False,
        )
        line = next(
            (value for value in result.stdout.splitlines() if value.startswith("RESULT")),
            None,
        )
        if line is None:
            print(result.stdout[-2000:])
            print(result.stderr[-2000:], file=sys.stderr)
            raise SystemExit("submission loader smoke test failed")
        _, ours, status, opponent = line.split()
        if status != "DONE":
            raise SystemExit(f"submission finished with status {status}")
        ours_value = float(ours)
        opponent_value = float(opponent)
        if ours_value <= 3000:
            raise SystemExit(f"submission scored only ${ours_value:,.0f}")
        return ours_value, opponent_value
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "adaptive-counter-submission.tar.gz",
    )
    parser.add_argument("--seed", type=int, default=17)
    parser.add_argument("--seat", type=int, choices=(0, 1), default=0)
    parser.add_argument("--no-verify", action="store_true")
    args = parser.parse_args()

    size = build(args.out)
    print(f"built {args.out} ({size / 1024:.0f} KiB)")
    if args.no_verify:
        return
    ours, opponent = verify(args.out, args.seed, args.seat)
    print(f"verified full loader game: counter ${ours:,.0f} vs starter ${opponent:,.0f}")


if __name__ == "__main__":
    main()
