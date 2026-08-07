"""Extract the frozen agents embedded in the two research notebooks.

This script deliberately performs a byte-for-byte extraction. It does not
rewrite, optimise, or silently repair either policy. That keeps benchmark
results attributable to the original notebook artifact.
"""

from __future__ import annotations

import argparse
import ast
import base64
import hashlib
import json
from pathlib import Path
import zlib


V22_CELL_INDEX = 11
STRUCTURED_POLICY_CELL_INDEX = 15


def _read_cell(notebook_path: Path, index: int) -> str:
    notebook = json.loads(notebook_path.read_text(encoding="utf-8"))
    cells = notebook.get("cells", [])
    if index >= len(cells):
        raise ValueError(f"{notebook_path} has no cell {index}")
    cell = cells[index]
    if cell.get("cell_type") != "code":
        raise ValueError(f"{notebook_path} cell {index} is not code")
    return "".join(cell.get("source", []))


def _literal_assignment(module: ast.Module, name: str):
    for node in module.body:
        if not isinstance(node, ast.Assign):
            continue
        if any(isinstance(target, ast.Name) and target.id == name for target in node.targets):
            return ast.literal_eval(node.value)
    raise ValueError(f"assignment {name!r} was not found")


def extract_v22(notebook_path: Path) -> bytes:
    """Return the exact frozen ``main.py`` bytes embedded in the v22 notebook."""
    source = _read_cell(notebook_path, V22_CELL_INDEX)
    module = ast.parse(source, filename=str(notebook_path))
    encoded_parts = _literal_assignment(module, "_AGENT_B85_PARTS")
    expected_bytes = _literal_assignment(module, "EXPECTED_MAIN_BYTES")
    expected_sha256 = _literal_assignment(module, "EXPECTED_MAIN_SHA256")

    raw = zlib.decompress(base64.b85decode("".join(encoded_parts).encode("ascii")))
    actual_sha256 = hashlib.sha256(raw).hexdigest()
    if len(raw) != expected_bytes:
        raise ValueError(f"v22 byte mismatch: expected {expected_bytes}, got {len(raw)}")
    if actual_sha256 != expected_sha256:
        raise ValueError(
            f"v22 SHA-256 mismatch: expected {expected_sha256}, got {actual_sha256}"
        )
    compile(raw, "v22_price_impact.py", "exec")
    return raw


def extract_structured_policy(notebook_path: Path) -> bytes:
    """Return the Python source from the notebook's ``%%agentfile`` cell."""
    source = _read_cell(notebook_path, STRUCTURED_POLICY_CELL_INDEX)
    lines = source.splitlines(keepends=True)
    if not lines or lines[0].strip() != "%%agentfile":
        raise ValueError("structured-policy cell no longer begins with %%agentfile")
    raw = "".join(lines[1:]).encode("utf-8")
    compile(raw, "structured_economic_policy.py", "exec")
    return raw


def _write_verified(path: Path, raw: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    written = path.read_bytes()
    if written != raw:
        raise OSError(f"verification failed after writing {path}")
    print(f"{path}: {len(raw)} bytes, sha256={hashlib.sha256(raw).hexdigest()}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--v22-notebook", type=Path, required=True)
    parser.add_argument("--structured-notebook", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    _write_verified(
        args.output_dir / "v22_price_impact.py",
        extract_v22(args.v22_notebook),
    )
    _write_verified(
        args.output_dir / "structured_economic_policy.py",
        extract_structured_policy(args.structured_notebook),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
