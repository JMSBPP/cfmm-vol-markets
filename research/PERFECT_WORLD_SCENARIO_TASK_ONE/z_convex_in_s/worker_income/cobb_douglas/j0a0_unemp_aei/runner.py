#!/usr/bin/env python3
"""Thin per-run launcher — all logic lives in z_convex_in_s/runner/."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "runner"))
from pipeline import run_one

here = Path(__file__).resolve().parent
cfg = json.loads((here / "config.json").read_text())
gp = cfg.get("z_constants", {}).get("grid_provenance")
if gp:
    # FINAL mode: the cert grid is B's relayed union quantile grid, used
    # EXACTLY as given. It lives in B's committed union constants file
    # (never duplicated here); verify the snapshot sha256 before use.
    import hashlib
    union = Path(__file__).resolve().parents[3] / gp["repo_path"]
    if not union.exists():
        sys.exit(f"relayed union constants missing: {union}")
    raw = union.read_bytes()
    if hashlib.sha256(raw).hexdigest() != gp["sha256"]:
        sys.exit("union constants sha256 mismatch vs grid_provenance — STOP")
    cfg["_cert_grid"] = json.loads(raw)["z_levels"][cfg["z"]]["grid_values"]
result = run_one(cfg, here)
print(json.dumps(result, indent=1))
