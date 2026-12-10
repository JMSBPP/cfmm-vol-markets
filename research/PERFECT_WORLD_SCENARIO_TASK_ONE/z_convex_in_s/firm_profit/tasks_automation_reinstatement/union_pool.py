"""Union pooling of simulated s across all 30 runs (A 20 closed-form + B 10 AR).

Coordinator rulings 2026-12-10 (canonical conventions):
  ONE Z(s) per Z-level across all 30 runs:
    Pi(s) = max_{x in [0,1]} { s*x - (c/2) x^2 },  c  = p95(pooled s)
    V(s)  = max{1, 1 - b*s* + b*s},               s* = median(pooled s), b=0.8
  POOL = stochastic levels t=1..120 from BOTH agents (deterministic t=0
    EXCLUDED — A's s0=1 mass inflates the pool).  As-consumed by Z otherwise:
    A UNCLIPPED closed-form s (1000,121) key "s"; B POST-CLIP AR s (1000,121)
    keys=run_id.  (B extended to 121 levels / 120 increments per ruling 1.)
  CERT GRID = QUANTILE-SPACED, 4001 pts at quantiles of the pooled s
    distribution (uniform-over-union-support REJECTED: vacuous under A's
    fat tails).  Same recipe as runner.quantile_grid (imported, single source).
    Per-run min grid spacing within [p1,p99] reported (grid must resolve
    EVERY run's support).
  HELD for user: winsorization vs per-run s/s0 normalization vs per-U
    constants (median mismatch A~0.8-0.9 vs B~0.57 is not tail-driven).
    Diagnostic gathered here: per-run s median/p1/p99/max + fraction of
    path-time above candidate s* in {0.57, 0.77, 0.84, 1.0}.

--dry-run: read A's scratch manifests (/tmp/zconvex_v2_{global,us}) READ-ONLY.
Final pass awaits final COLOMBIAN sims from both agents (user Q1 answered
2026-12-10: COLOMBIA via Croma) + A's in-repo arrays.  Nothing here commits
run outputs.
"""
import json
import sys
from pathlib import Path

import numpy as np

from runner import quantile_grid  # single source for the grid recipe

HERE = Path(__file__).resolve().parent
WORKER = HERE.parent.parent / "worker_income" / "tasks_automation_reinstatement"
GRID_N = 4001
S_STAR_CANDIDATES = [0.57, 0.77, 0.84, 1.0]


def load_b(zlevel):
    d = HERE if zlevel == "firm_profit" else WORKER
    npz = np.load(d / "s_arrays.npz")
    man = json.load(open(d / "s_arrays_manifest.json"))
    out = {}
    for rid in npz.files:
        s = npz[rid]
        assert s.shape == (1000, 121), (rid, s.shape)
        assert np.isfinite(s).all()
        out[rid] = s
    return out, man


def load_a(mode_dir, zlevel):
    man = json.load(open(mode_dir / "s_manifest.json"))
    arrays, issues = {}, []
    if man["array_spec"]["key"] != "s":
        issues.append(f"unexpected key {man['array_spec']['key']}")
    for e in man["entries"]:
        if e["z"] != zlevel:
            continue
        if not e["valid"]:
            issues.append(f"{e['dir']}: valid=false — EXCLUDED from pool")
            continue
        p = mode_dir / e["s_path"]
        if not p.exists():
            issues.append(f"{e['dir']}: MISSING {p}")
            continue
        s = np.load(p)["s"]
        if s.shape != (1000, 121):
            issues.append(f"{e['dir']}: shape {s.shape} != (1000,121)")
            continue
        if not np.isfinite(s).all():
            issues.append(f"{e['dir']}: non-finite values")
            continue
        if s.dtype != np.float64:
            issues.append(f"{e['dir']}: dtype {s.dtype} != float64")
        arrays[e["dir"]] = s
    return arrays, man, issues


def stochastic(arrays):
    """Canonical pool input: t=1..120 (drop deterministic t=0)."""
    return {k: v[:, 1:] for k, v in arrays.items()}


def constants(pool):
    flat = np.concatenate([a.ravel() for a in pool])
    grid, kind = quantile_grid(flat, GRID_N)
    return {
        "n_values": int(flat.size),
        "c_p95": float(np.percentile(flat, 95)),
        "s_star_median": float(np.median(flat)),
        "min": float(flat.min()), "max": float(flat.max()),
        "grid": [float(grid[0]), float(grid[-1])],
        "grid_kind": kind, "grid_n": int(grid.size),
    }, grid


def run_diag(s_stoch, grid):
    p1, p99 = np.percentile(s_stoch, [1, 99])
    gin = grid[(grid >= p1) & (grid <= p99)]
    return {
        "median": float(np.median(s_stoch)),
        "p1": float(p1), "p99": float(p99),
        "max": float(s_stoch.max()),
        "frac_above_s_star": {str(t): float((s_stoch > t).mean())
                              for t in S_STAR_CANDIDATES},
        "grid_min_spacing_in_p1_p99": float(np.diff(gin).min()) if gin.size >= 2 else None,
        "grid_pts_in_p1_p99": int(gin.size),
    }


def dry_run():
    report = {"status": "PROVISIONAL DRY-RUN — A scratch arrays, pre-Colombia final",
              "alignment": "CANONICAL (coordinator 2026-12-10): stochastic levels "
                           "t=1..120 from BOTH agents; quantile-spaced 4001-pt grid",
              "modes": {}}
    diag_rows = []
    for mode in ("global", "us"):
        md = Path(f"/tmp/zconvex_v2_{mode}")
        if not (md / "s_manifest.json").exists():
            report["modes"][mode] = {"error": "manifest missing"}
            continue
        mrep = {}
        for z in ("firm_profit", "worker_income"):
            b, bman = load_b(z)
            a, aman, issues = load_a(md, z)
            bs, as_ = stochastic(b), stochastic(a)
            pool = list(as_.values()) + list(bs.values())
            uc, grid = constants(pool)
            bc, _ = constants(list(bs.values()))
            ac, _ = constants(list(as_.values()))
            # sensitivity: as-consumed incl t=0 (superseded convention)
            uc_asconsumed, _ = constants(list(a.values()) + list(b.values()))
            per_run = {}
            for name, s in as_.items():
                per_run[f"A:{name}"] = run_diag(s, grid)
            for name, s in bs.items():
                per_run[f"B:{name}"] = run_diag(s, grid)
            for name, d in per_run.items():
                diag_rows.append(dict(mode=mode, z=z, run=name, **d))
            mrep[z] = {
                "n_A_runs": len(a), "n_B_runs": len(b),
                "shape_both": [1000, 121], "pool_levels": "t=1..120",
                "issues": issues,
                "union_constants_CANONICAL": uc,
                "union_constants_as_consumed_SENSITIVITY": uc_asconsumed,
                "B_only_constants": bc,
                "A_only_constants": ac,
                "A_clip_policy": aman["clip_policy"],
                "per_run_diagnostics": per_run,
            }
        report["modes"][mode] = mrep
    out = HERE / "dryrun_union_report.json"
    json.dump(report, open(out, "w"), indent=1)
    json.dump(diag_rows, open(HERE / "dryrun_s_diagnostics.json", "w"), indent=1)
    # markdown diagnostic table (ruling 4)
    lines = ["# Per-run s diagnostics (PROVISIONAL dry-run, t=1..120)",
             "", "frac>s* = fraction of path-time above candidate s*.", ""]
    for mode in ("global", "us"):
        if mode not in report["modes"] or "error" in report["modes"][mode]:
            continue
        lines += [f"## j-mode {mode}", "",
                  "| run | z | median | p1 | p99 | max | frac>0.57 | frac>0.77 | frac>0.84 | frac>1.0 | grid pts in [p1,p99] |",
                  "|---|---|---|---|---|---|---|---|---|---|---|"]
        for r in diag_rows:
            if r["mode"] != mode:
                continue
            f = r["frac_above_s_star"]
            lines.append(f"| {r['run']} | {r['z']} | {r['median']:.4f} | "
                         f"{r['p1']:.4f} | {r['p99']:.4f} | {r['max']:.4g} | "
                         f"{f['0.57']:.3f} | {f['0.77']:.3f} | {f['0.84']:.3f} | "
                         f"{f['1.0']:.3f} | {r['grid_pts_in_p1_p99']} |")
        lines.append("")
    (HERE / "dryrun_s_diagnostics.md").write_text("\n".join(lines))
    for mode, mrep in report["modes"].items():
        print(f"=== j-mode {mode} ===")
        if "error" in mrep:
            print(" ", mrep["error"]); continue
        for z, r in mrep.items():
            u = r["union_constants_CANONICAL"]
            print(f"{z}: A {r['n_A_runs']} + B {r['n_B_runs']} runs, "
                  f"pool n={u['n_values']} (t=1..120)")
            print(f"  CANONICAL   : c={u['c_p95']:.6f} s*={u['s_star_median']:.6f} "
                  f"grid=[{u['grid'][0]:.6g},{u['grid'][1]:.6g}] ({u['grid_kind']}, {u['grid_n']} pts)")
            print(f"  B-only      : c={r['B_only_constants']['c_p95']:.6f} "
                  f"s*={r['B_only_constants']['s_star_median']:.6f}")
            for name, d in r["per_run_diagnostics"].items():
                if name.startswith("B:"):
                    print(f"  {name}: grid pts in [p1,p99]={d['grid_pts_in_p1_p99']}, "
                          f"min spacing={d['grid_min_spacing_in_p1_p99']:.3g}")
            for i in r["issues"]:
                print("  ISSUE:", i)
    print("report:", out)
    print("diagnostics:", HERE / "dryrun_s_diagnostics.md")


if __name__ == "__main__":
    if "--dry-run" in sys.argv:
        dry_run()
    else:
        print("final union pass not yet enabled: awaits final Colombian sims "
              "from both agents (user Q1 answered 2026-12-10: COLOMBIA via Croma)")
