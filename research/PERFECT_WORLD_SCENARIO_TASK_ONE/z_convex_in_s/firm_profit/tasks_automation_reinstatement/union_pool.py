"""Union pooling of simulated s across all 30 runs (A 20 closed-form + B 10 AR).

Canonical conventions (coordinator rulings + user decisions 2026-12-10):
  ONE Z(s) per Z-level across all 30 runs:
    Pi(s) = max_{x in [0,1]} { s*x - (c/2) x^2 },  c  = p95(pooled s)
    V(s)  = max{1, 1 - b*s* + b*s},               s* = median(pooled s), b=0.8
  POOL = stochastic levels t=1..120 from BOTH agents (deterministic t=0
    EXCLUDED).  As-consumed by Z otherwise: A UNCLIPPED closed-form s
    (1000,121) key "s"; B POST-CLIP AR s (1000,121) keys=run_id.
  NORMALIZATION (user Q1 APPROVED 2026-12-10): per-run s_t/s_0.  B's runner
    normalizes (s_arrays.npz keys=run_id are NORMALIZED; '<rid>__raw' keys
    are pre-normalization and SKIPPED here).  A's closed-form s_0=1 is the
    identity — A arrays used as-is (s_0 checked, flagged if != 1).
  WINSORIZATION (ruling 4 / Q1): pool winsorized at p99.5 for CONSTANTS +
    GRID CAP only.  c=p95 and s*=median are invariant to the cap; it binds
    the grid's upper tail.  Per-run diagnostics use UNWINSORIZED s.
  CERT GRID = QUANTILE-SPACED, 4001 pts at quantiles of the (winsorized)
    pooled s distribution — same recipe as runner.quantile_grid (imported,
    single source).  Per-run min grid spacing within [p1,p99] reported.

--dry-run: PROVISIONAL COLOMBIA PREVIEW — A's scratch manifests
  (/tmp/zconvex_v2_colombia, read-only) + B's normalized in-repo-branch
  arrays; global/us modes retained as SUPERSEDED reproducibility records.
  FINAL pass awaits A's FINAL 20 s-arrays committed to the repo (SHA relayed
  by coordinator) + A's Q2-exposure-normalized / Q4-constructed series.
  Nothing here commits run outputs.
"""
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from runner import quantile_grid  # single source for the grid recipe

HERE = Path(__file__).resolve().parent
WORKER = HERE.parent.parent / "worker_income" / "tasks_automation_reinstatement"
ZROOT = HERE.parent.parent  # z_convex_in_s (A's in-repo s_manifest.json lives here)
GRID_N = 4001
S_STAR_CANDIDATES = [0.57, 0.77, 0.84, 1.0]
MODES = ("colombia", "global", "us")  # colombia = current estimand


def load_b(zlevel):
    """B's NORMALIZED post-clip s (Q1).  '__raw' keys are skipped."""
    d = HERE if zlevel == "firm_profit" else WORKER
    npz = np.load(d / "s_arrays.npz")
    man = json.load(open(d / "s_arrays_manifest.json"))
    out, issues = {}, []
    if "normalization" not in man:
        issues.append("B manifest lacks normalization field — arrays may be "
                      "pre-Q1 (stale); re-run runner.py")
    for rid in npz.files:
        if rid.endswith("__raw"):
            continue
        s = npz[rid]
        assert s.shape == (1000, 121), (rid, s.shape)
        assert np.isfinite(s).all()
        if not np.allclose(s[:, 0], 1.0):
            issues.append(f"B:{rid}: s[:,0] != 1 — not normalized?")
        out[rid] = s
    return out, man, issues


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
        # Q1: A's closed-form s_0 = 1 identity — verify, never re-level A.
        s0 = np.unique(s[:, 0])
        if s0.size != 1 or not np.isclose(s0[0], 1.0):
            issues.append(f"{e['dir']}: A s_0={s0[:3]} != 1 identity — "
                          "FLAGGED, used as-is (no silent re-leveling)")
        arrays[e["dir"]] = s
    return arrays, man, issues


def stochastic(arrays):
    """Canonical pool input: t=1..120 (drop deterministic t=0)."""
    return {k: v[:, 1:] for k, v in arrays.items()}


def constants(pool):
    """Union constants on the WINSORIZED (p99.5) pool — ruling 4 / Q1."""
    flat_raw = np.concatenate([a.ravel() for a in pool])
    w995 = float(np.percentile(flat_raw, 99.5))
    flat = np.minimum(flat_raw, w995)
    grid, kind = quantile_grid(flat, GRID_N)
    return {
        "n_values": int(flat.size),
        "c_p95": float(np.percentile(flat, 95)),
        "s_star_median": float(np.median(flat)),
        "winsor_p99_5": w995,
        "n_winsorized": int((flat_raw > w995).sum()),
        "raw_max": float(flat_raw.max()),
        "min": float(flat.min()), "max": float(flat.max()),
        "grid": [float(grid[0]), float(grid[-1])],
        "grid_kind": kind, "grid_n": int(grid.size),
        "normalization": "per-run s_t/s_0 (Q1 approved); B normalized, A s0=1",
        "pool_levels": "t=1..120 stochastic, post-clip as consumed",
    }, grid


def run_diag(s_stoch, grid, s_star=None):
    p1, p99 = np.percentile(s_stoch, [1, 99])
    gin = grid[(grid >= p1) & (grid <= p99)]
    d = {
        "median": float(np.median(s_stoch)),
        "p1": float(p1), "p99": float(p99),
        "max": float(s_stoch.max()),
        "frac_above_s_star": {str(t): float((s_stoch > t).mean())
                              for t in S_STAR_CANDIDATES},
        "grid_min_spacing_in_p1_p99": float(np.diff(gin).min()) if gin.size >= 2 else None,
        "grid_pts_in_p1_p99": int(gin.size),
    }
    if s_star is not None:
        d["frac_above_union_s_star"] = float((s_stoch > s_star).mean())
    return d


def dry_run():
    report = {"status": "PROVISIONAL COLOMBIA PREVIEW — A scratch + B "
                        "normalized (Q1 implemented); FINAL awaits A's FINAL "
                        "20 s-arrays in-repo (SHA relay) + Q2/Q4 series. "
                        "global/us modes = SUPERSEDED reproducibility records.",
              "alignment": "CANONICAL: t=1..120 BOTH agents; per-run s_t/s_0 "
                           "(Q1); pool winsorized p99.5 (ruling 4); "
                           "quantile-spaced 4001-pt grid",
              "modes": {}}
    diag_rows = []
    for mode in MODES:
        md = Path(f"/tmp/zconvex_v2_{mode}")
        if not (md / "s_manifest.json").exists():
            report["modes"][mode] = {"error": "manifest missing"}
            continue
        mrep = {}
        for z in ("firm_profit", "worker_income"):
            b, bman, bissues = load_b(z)
            a, aman, issues = load_a(md, z)
            issues = bissues + issues
            bs, as_ = stochastic(b), stochastic(a)
            pool = list(as_.values()) + list(bs.values())
            uc, grid = constants(pool)
            bc, _ = constants(list(bs.values()))
            ac, _ = constants(list(as_.values()))
            per_run = {}
            for name, s in as_.items():
                per_run[f"A:{name}"] = run_diag(s, grid, uc["s_star_median"])
            for name, s in bs.items():
                per_run[f"B:{name}"] = run_diag(s, grid, uc["s_star_median"])
            for name, d in per_run.items():
                diag_rows.append(dict(mode=mode, z=z, run=name, **d))
            mrep[z] = {
                "n_A_runs": len(a), "n_B_runs": len(b),
                "shape_both": [1000, 121], "pool_levels": "t=1..120",
                "issues": issues,
                "union_constants_CANONICAL": uc,
                "B_only_constants": bc,
                "A_only_constants": ac,
                "A_clip_policy": aman["clip_policy"],
                "per_run_diagnostics": per_run,
            }
        report["modes"][mode] = mrep
    out = HERE / "dryrun_union_report.json"
    json.dump(report, open(out, "w"), indent=1)
    json.dump(diag_rows, open(HERE / "dryrun_s_diagnostics.json", "w"), indent=1)
    lines = ["# Per-run s diagnostics (PROVISIONAL; t=1..120, normalized, "
             "pool winsorized p99.5)",
             "", "frac>s* = fraction of path-time above candidate s*; "
             "frac>u_s* = above THIS mode's union s*.", ""]
    for mode in MODES:
        if mode not in report["modes"] or "error" in report["modes"][mode]:
            continue
        lines += [f"## j-mode {mode}" + (" (SUPERSEDED)" if mode != "colombia" else ""),
                  "",
                  "| run | z | median | p1 | p99 | max | frac>u_s* | grid pts in [p1,p99] |",
                  "|---|---|---|---|---|---|---|---|"]
        for r in diag_rows:
            if r["mode"] != mode:
                continue
            lines.append(f"| {r['run']} | {r['z']} | {r['median']:.4f} | "
                         f"{r['p1']:.4f} | {r['p99']:.4f} | {r['max']:.4g} | "
                         f"{r.get('frac_above_union_s_star', float('nan')):.3f} | "
                         f"{r['grid_pts_in_p1_p99']} |")
        lines.append("")
    (HERE / "dryrun_s_diagnostics.md").write_text("\n".join(lines))
    for mode, mrep in report["modes"].items():
        print(f"=== j-mode {mode} ===")
        if "error" in mrep:
            print(" ", mrep["error"]); continue
        for z, r in mrep.items():
            u = r["union_constants_CANONICAL"]
            print(f"{z}: A {r['n_A_runs']} + B {r['n_B_runs']} runs, "
                  f"pool n={u['n_values']} (t=1..120, winsor p99.5="
                  f"{u['winsor_p99_5']:.6g}, n_wins={u['n_winsorized']})")
            print(f"  UNION     : c={u['c_p95']:.6f} s*={u['s_star_median']:.6f} "
                  f"grid=[{u['grid'][0]:.6g},{u['grid'][1]:.6g}] ({u['grid_kind']}, {u['grid_n']} pts)")
            print(f"  B-only    : c={r['B_only_constants']['c_p95']:.6f} "
                  f"s*={r['B_only_constants']['s_star_median']:.6f}")
            for i in r["issues"]:
                print("  ISSUE:", i)
    print("report:", out)
    print("diagnostics:", HERE / "dryrun_s_diagnostics.md")


def load_a_repo(zlevel):
    """A's FINAL in-repo s arrays via z_convex_in_s/s_manifest.json (READ-ONLY)."""
    man = json.load(open(ZROOT / "s_manifest.json"))
    arrays, issues = {}, []
    for e in man["entries"]:
        if e["z"] != zlevel:
            continue
        if not e["valid"]:
            issues.append(f"{e['dir']}: valid=false — EXCLUDED from pool")
            continue
        p = ZROOT / e["s_path"]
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
        s0 = np.unique(s[:, 0])
        if s0.size != 1 or not np.isclose(s0[0], 1.0):
            issues.append(f"{e['dir']}: A s_0={s0[:3]} != 1 identity — "
                          "FLAGGED, used as-is (no silent re-leveling)")
        arrays[e["dir"]] = s
    return arrays, man, issues


def final_pool():
    """FINAL union pool: A's FINAL 20 in-repo arrays + B's 10 normalized.

    Writes union_pooled_constants.json (consumed by runner.py) ONLY if the
    degeneracy gate passes: for worker, BOTH sources must straddle the kink
    (aggregate frac(s>s*) >= 1e-4); a source with frac~0 is a degeneracy
    failure to REPORT, not winsorize away.  Firm: flag any source with
    frac(s>=c)~1 (x* pinned at 1 -> VarZ degenerate).
    """
    try:
        sha = subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=ZROOT, text=True).strip()
    except Exception:
        sha = "unknown"
    report = {"generated_at": datetime.now(timezone.utc).isoformat(),
              "agent": "subagent-B", "manifest_commit": sha,
              "convention": "t=1..120 stochastic; per-run s_t/s_0 (Q1; A "
                            "s0=1 identity, B normalized); pool winsorized "
                            "p99.5 for constants/grid cap ONLY; quantile "
                            "grid 4001 pts, deduped, min relative spacing "
                            "1e-5; divided-diff certs tol 1e-10*max(1,mean|Z|)",
              "z_levels": {}}
    stop = []
    for zl in ("firm_profit", "worker_income"):
        b, bman, bissues = load_b(zl)
        a, aman, aissues = load_a_repo(zl)
        issues = bissues + aissues
        bs, as_ = stochastic(b), stochastic(a)
        pool = list(as_.values()) + list(bs.values())
        uc, grid = constants(pool)
        ac, _ = constants(list(as_.values()))
        bc, _ = constants(list(bs.values()))
        s_star, c = uc["s_star_median"], uc["c_p95"]
        frac = {}
        for name, s in as_.items():
            frac[f"A:{name}"] = float((s > s_star).mean())
        for name, s in bs.items():
            frac[f"B:{name}"] = float((s > s_star).mean())
        a_frac = float(np.mean([(s > s_star).mean() for s in as_.values()]))
        b_frac = float(np.mean([(s > s_star).mean() for s in bs.values()]))
        a_pin = float(np.mean([(s >= c).mean() for s in as_.values()]))
        b_pin = float(np.mean([(s >= c).mean() for s in bs.values()]))
        coverage = {}
        for name, s in {**{f"A:{k}": v for k, v in as_.items()},
                        **{f"B:{k}": v for k, v in bs.items()}}.items():
            p1, p99 = np.percentile(s, [1, 99])
            gin = grid[(grid >= p1) & (grid <= p99)]
            coverage[name] = {
                "grid_pts_in_p1_p99": int(gin.size),
                "grid_min_spacing_in_p1_p99":
                    float(np.diff(gin).min()) if gin.size >= 2 else None,
                "median": float(np.median(s)), "max": float(s.max())}
        if zl == "worker_income":
            if a_frac < 1e-4:
                stop.append(f"worker A-source frac(s>s*)={a_frac:.6g} ~ 0 — "
                            "kink NOT straddled by A; DEGENERACY, STOP")
            if b_frac < 1e-4:
                stop.append(f"worker B-source frac(s>s*)={b_frac:.6g} ~ 0 — "
                            "kink NOT straddled by B; DEGENERACY, STOP")
        else:
            if a_pin > 1 - 1e-4:
                stop.append(f"firm A-source frac(s>=c)={a_pin:.6g} ~ 1 — "
                            "x* pinned at 1; DEGENERACY, STOP")
            if b_pin > 1 - 1e-4:
                stop.append(f"firm B-source frac(s>=c)={b_pin:.6g} ~ 1 — "
                            "x* pinned at 1; DEGENERACY, STOP")
        report["z_levels"][zl] = {
            "c": c, "s_star": s_star, "b": 0.8,
            "winsor_p99_5": uc["winsor_p99_5"],
            "n_winsorized": uc["n_winsorized"],
            "raw_pool_max": uc["raw_max"],
            "normalization": uc["normalization"],
            "grid": uc["grid"], "grid_kind": uc["grid_kind"],
            "grid_n": uc["grid_n"],
            "grid_values": [float(x) for x in grid],
            "n_s_values": uc["n_values"],
            "pooling": "UNION: A 12 firm / 8 worker (in-repo FINAL, "
                       "unclipped closed-form) + B 6 firm / 4 worker "
                       "(post-clip AR normalized); stochastic t=1..120",
            "n_A_runs": len(a), "n_B_runs": len(b),
            "A_only_constants": ac, "B_only_constants": bc,
            "frac_above_s_star_per_run": frac,
            "frac_above_s_star_A_aggregate": a_frac,
            "frac_above_s_star_B_aggregate": b_frac,
            "frac_at_or_above_c_A_aggregate": a_pin,
            "frac_at_or_above_c_B_aggregate": b_pin,
            "coverage_per_run": coverage,
            "issues": issues,
        }
    json.dump(report, open(HERE / "final_union_report.json", "w"), indent=1)
    if stop:
        print("STOP — degeneracy gate failed (NO union constants written):")
        for s_ in stop:
            print(" ", s_)
        sys.exit(2)
    out = {"status": "FINAL UNION constants over all 30 runs (A 20 + B 10)",
           "manifest_commit": sha,
           "generated_at": report["generated_at"],
           "agent": "subagent-B",
           "convention": report["convention"],
           "z_levels": {zl: {k: v for k, v in d.items()
                             if k not in ("A_only_constants", "B_only_constants",
                                          "frac_above_s_star_per_run",
                                          "coverage_per_run", "issues")}
                        for zl, d in report["z_levels"].items()}}
    json.dump(out, open(HERE / "union_pooled_constants.json", "w"), indent=1)
    anchors = {"firm_profit": (4.1916, 0.93755, 20.087),
               "worker_income": (34.892, 1.14096, 1585.88)}
    for zl, d in report["z_levels"].items():
        ac = d["A_only_constants"]
        ca, sa, wa = anchors[zl]
        print(f"=== {zl} FINAL UNION (A{d['n_A_runs']}+B{d['n_B_runs']}, "
              f"n={d['n_s_values']}) ===")
        print(f"  c={d['c']:.6f} s*={d['s_star']:.6f} "
              f"winsor_p99.5={d['winsor_p99_5']:.6g} "
              f"(n_wins={d['n_winsorized']}, raw_max={d['raw_pool_max']:.6g})")
        print(f"  grid=[{d['grid'][0]:.6g},{d['grid'][1]:.6g}] "
              f"{d['grid_kind']} {d['grid_n']} pts")
        print(f"  A-only sanity: c={ac['c_p95']:.4f} (anchor {ca}) "
              f"s*={ac['s_star_median']:.5f} (anchor {sa}) "
              f"cap={ac['winsor_p99_5']:.4g} (anchor {wa})")
        print(f"  delta vs A-only: dc={d['c']-ac['c_p95']:+.4f} "
              f"ds*={d['s_star']-ac['s_star_median']:+.5f}")
        print(f"  frac(s>s*): A={d['frac_above_s_star_A_aggregate']:.4f} "
              f"B={d['frac_above_s_star_B_aggregate']:.4f} | "
              f"frac(s>=c): A={d['frac_at_or_above_c_A_aggregate']:.4f} "
              f"B={d['frac_at_or_above_c_B_aggregate']:.4f}")
        zero = [k for k, v in d["frac_above_s_star_per_run"].items() if v == 0.0]
        if zero:
            print("  WARNING per-run frac(s>s*)==0:", zero)
        for i in d["issues"]:
            print("  ISSUE:", i)
    print("union constants:", HERE / "union_pooled_constants.json")
    print("report:", HERE / "final_union_report.json")


if __name__ == "__main__":
    if "--final" in sys.argv:
        final_pool()
    elif "--dry-run" in sys.argv:
        dry_run()
    else:
        print("--final: FINAL union pool from A's in-repo s_manifest.json + "
              "B's normalized arrays (writes union_pooled_constants.json). "
              "--dry-run: PROVISIONAL preview vs A's /tmp scratch.")
