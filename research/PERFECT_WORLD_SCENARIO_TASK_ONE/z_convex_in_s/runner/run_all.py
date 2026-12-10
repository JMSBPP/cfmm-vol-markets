"""
run_all.py — subagent A's 20 closed-form runs (firm_profit 12 + worker_income 8).

Usage:
  python run_all.py --j-mode global_assumed --constants constants.json
  python run_all.py --j-mode us_fred --constants constants.json
  python run_all.py --j-mode global_assumed --pilot --out-root /tmp/scratch
      (--pilot computes PROVISIONAL pooling constants for infrastructure
       testing only; final runs must use B's piloted constants relayed by
       the coordinator, passed via --constants.)

Canonical Z constants (coordinator 2026-12-10, UNION POOLING): constants
must be IDENTICAL across all 30 runs (A's 20 + B's 10). Sequence: user Q1
(j-source) -> A sims persist post-clip s arrays (s_paths.npz per run +
s_manifest.json) -> B READ-ONLY loads A's s arrays, pools the union of all
30 runs, recomputes c = p95, s* = median, grids -> coordinator relays final
constants -> A regenerates certs + corr. --pilot here is PROVISIONAL
testing only.

a-side source for I_ai/I flips with j-mode for geographic consistency:
  global_assumed -> OECD-aggregate MSTI BERD/GERD
  us_fred        -> ANBERDi4 USA (C26+J)/_T (July-anchor interpolation,
                    NO tail-fill, kappa/xi flagged ASSUMED — B's fixes)

Run-id injectivity (LAWS.one_output_per_run): ((z*3+u)*2+j)*3+a, asserted
distinct across all 20 runs before any output is written.
"""
import argparse
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
Z_ROOT = HERE.parent

import calibrate as cal
import certs
import kernel
import mrs
import pipeline

# pair tables (settled design): j_idx/a_idx per Z
FIRM_PAIRS = [
    # j_idx, a_idx, j_name, a_name, j_kind, a_source(global), deflator
    (0, 0, "real_product_wage", "K_ai/L (BOTZ proxy)", "real_product_wage", "botz", "GDPDEF"),
    (0, 1, "real_product_wage", "K_ai/K (TBD)", "real_product_wage", "assumed_tbd", None),
    (0, 2, "real_product_wage", "I_ai/I (TBD-mapped, sim-only)", "real_product_wage", "assumed_tbd", None),
    (1, 0, "labour_share", "K_ai/L (TBD)", "labour_share", "assumed_tbd", None),
    (1, 1, "labour_share", "K_ai/K (TBD)", "labour_share", "assumed_tbd", None),
    (1, 2, "labour_share", "I_ai/I (R&D share proxy)", "labour_share", "rd_share", None),
]
WORKER_PAIRS = [
    (0, 0, "unemployment_rate", "AEI(t) (TBD)", "unemployment_rate", "assumed_tbd", None),
    (0, 1, "unemployment_rate", "I_ai/I (BOTZ proxy)", "unemployment_rate", "botz", None),
    (1, 0, "real_consumption_wage", "AEI(t) (TBD)", "real_consumption_wage", "assumed_tbd", None),
    (1, 1, "real_consumption_wage", "I_ai/I (R&D share proxy)", "real_consumption_wage", "rd_share", None),
]
DIR_NAMES = {
    ("firm_profit", 0, 0): "j0a0_wage_kail_botz",
    ("firm_profit", 0, 1): "j0a1_wage_kaik",
    ("firm_profit", 0, 2): "j0a2_wage_iaii",
    ("firm_profit", 1, 0): "j1a0_share_kail",
    ("firm_profit", 1, 1): "j1a1_share_kaik",
    ("firm_profit", 1, 2): "j1a2_share_iaii_rd",
    ("worker_income", 0, 0): "j0a0_unemp_aei",
    ("worker_income", 0, 1): "j0a1_unemp_iaii_botz",
    ("worker_income", 1, 0): "j1a0_wage_aei",
    ("worker_income", 1, 1): "j1a1_wage_iaii_rd",
}
Z_IDX = {"firm_profit": 0, "worker_income": 1}
U_IDX = {"ces": 0, "cobb_douglas": 1}

RUNNER_TEMPLATE = '''#!/usr/bin/env python3
"""Thin per-run launcher — all logic lives in z_convex_in_s/runner/."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "runner"))
from pipeline import run_one

here = Path(__file__).resolve().parent
cfg = json.loads((here / "config.json").read_text())
result = run_one(cfg, here)
print(json.dumps(result, indent=1))
'''


def build_configs(j_mode, constants):
    cfgs = []
    for z, pairs in (("firm_profit", FIRM_PAIRS), ("worker_income", WORKER_PAIRS)):
        for (ji, ai, jname, aname, jkind, asrc, defl) in pairs:
            a_source = asrc
            if asrc == "rd_share":
                a_source = "anberd_us" if j_mode == "us_fred" else "msti"
            for u in ("ces", "cobb_douglas"):
                cfg = {
                    "z": z, "z_idx": Z_IDX[z], "u": u, "u_idx": U_IDX[u],
                    "j_idx": ji, "a_idx": ai, "j_name": jname, "a_name": aname,
                    "j_kind": jkind, "j_mode": j_mode,
                    "a_source": a_source, "deflator": defl,
                    "z_constants": constants[z],
                    "run_dir_name": DIR_NAMES[(z, ji, ai)],
                }
                cfg["run_id"] = certs.run_id(cfg["z_idx"], cfg["u_idx"], ji, ai)
                cfg["seed"] = 42 + cfg["run_id"]
                cfgs.append(cfg)
    ids = [c["run_id"] for c in cfgs]
    assert len(ids) == len(set(ids)) == 20, "run-id injectivity violated"
    return cfgs


def pilot_constants(j_mode):
    """PROVISIONAL pooling pilot (testing only; final constants come from B).

    Pooling: for each pair of Z and each U, simulate (j,a) with the run's
    calibrated/assumed params and seed, compute s per path per step, pool
    ALL values across runs of that Z; c = p95, s* = median.
    """
    out = {}
    for z, pairs in (("firm_profit", FIRM_PAIRS), ("worker_income", WORKER_PAIRS)):
        pooled = []
        for (ji, ai, jname, aname, jkind, asrc, defl) in pairs:
            cfg = {"z": z, "z_idx": Z_IDX[z], "j_idx": ji, "a_idx": ai,
                   "j_kind": jkind, "j_mode": j_mode,
                   "a_source": ("anberd_us" if j_mode == "us_fred" else "msti")
                   if asrc == "rd_share" else asrc,
                   "deflator": defl, "j_name": jname, "a_name": aname}
            pj, jprov, j_real, j_periods = pipeline._j_side(cfg)
            if pj is None:
                raise RuntimeError(f"pilot: j fetch failed for {jname}")
            pa, aprob, a_real, a_periods = pipeline._a_side(cfg)
            if j_real is not None and a_real is not None:
                n_obs_a = aprob.get("n_observed_months", len(a_real))
                a_real = a_real[:n_obs_a]
                a_periods = a_periods[:n_obs_a]
            rho_ja, _ = pipeline.rho_ja_for(cfg, j_real, j_periods,
                                            a_real, a_periods)
            for u in ("ces", "cobb_douglas"):
                rid = certs.run_id(Z_IDX[z], U_IDX[u], ji, ai)
                sim = kernel.simulate_pair(pj, pa, rho_ja=rho_ja,
                                           rho_lev=cal.RHO_LEV, seed=42 + rid)
                s = (mrs.ces_s(sim["j"], sim["a"], rho=cal.RHO_CES)
                     if u == "ces" else mrs.cd_s(sim["j"], sim["a"]))
                pooled.append(s.ravel())
        pooled = np.concatenate(pooled)
        out[z] = {"c": float(np.quantile(pooled, 0.95)),
                  "s_star": float(np.median(pooled)), "b": 0.8,
                  "source": "PROVISIONAL pilot by A (testing only — replace "
                            "with B's relayed constants for final runs)",
                  "pooling": "all simulated s values across Z's U-variants "
                             "and j/a pairs (N=1000 x 121 x runs)",
                  "n_pooled": int(pooled.size)}
    return out


def _exec(cfg_and_dir):
    cfg, outdir = cfg_and_dir
    return pipeline.run_one(cfg, outdir)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--j-mode", choices=cal.J_MODES, required=True)
    ap.add_argument("--constants", help="JSON file with B's relayed constants")
    ap.add_argument("--pilot", action="store_true",
                    help="provisional A pilot constants (testing only)")
    ap.add_argument("--out-root", default=None,
                    help="override output root (scratch testing)")
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()

    if args.constants:
        constants = json.loads(Path(args.constants).read_text())
    elif args.pilot:
        constants = pilot_constants(args.j_mode)
        print("PROVISIONAL pilot constants:", json.dumps(constants, indent=1))
    else:
        sys.exit("need --constants (final) or --pilot (testing only)")

    cfgs = build_configs(args.j_mode, constants)
    root = Path(args.out_root) if args.out_root else Z_ROOT
    jobs = []
    for cfg in cfgs:
        outdir = root / cfg["z"] / cfg["u"] / cfg["run_dir_name"]
        outdir.mkdir(parents=True, exist_ok=True)
        (outdir / "config.json").write_text(json.dumps(cfg, indent=1))
        (outdir / "runner.py").write_text(RUNNER_TEMPLATE)
        jobs.append((cfg, str(outdir)))

    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        results = list(ex.map(_exec, jobs))

    # s-array manifest (coordinator requirement 2026-12-10): B READ-ONLY
    # loads these post-clip s arrays to pool the UNION of all 30 runs.
    manifest = {
        "purpose": "union pooling of post-clip simulated s across all 30 "
                   "runs (A 20 + B 10) -> canonical c=p95, s*=median, grids",
        "generated_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "j_mode": args.j_mode,
        "constants_source": {z: constants[z].get("source", "unspecified")
                             for z in constants},
        "clip_policy": "closed-form branch applies NO clip to s (s>0 by "
                       "log-Euler construction); only x*=clip(s/c,0,1) "
                       "inside Pi. Arrays are s as fed to Z.",
        "array_spec": {"key": "s", "dtype": "float64",
                       "shape": [kernel.N_PATHS, kernel.W_STEPS + 1],
                       "note": "121 recorded levels / 120 increments"},
        "union_pooling_alignment": {
            "convention": "pool the s each run's Z actually consumes "
                          "(coordinator relay 2026-12-10)",
            "A_closed_form": "UNCLIPPED s, (1000,121) LEVELS t=0..120; "
                             "Z consumes every level incl. t=0 (s0=1)",
            "B_ar": "POST-CLIP s (AR box clip applies to s itself), "
                    "(1000,120), keys=run_id, in "
                    "z_convex_in_s/{firm_profit,worker_income}/"
                    "tasks_automation_reinstatement/s_arrays.npz",
            "alignment_note": "A 121 levels vs B 120: if B's 120 are levels "
                              "t=1..120, drop A's t=0 column for like-for-like "
                              "level pooling; if increments, do NOT pool "
                              "against A levels. B decides + documents the "
                              "chosen alignment in the union-pool artifact.",
        },
        "entries": [{"run_id": r["run_id"], "z": c["z"], "u": c["u"],
                     "j": c["j_name"], "a": c["a_name"],
                     "dir": str(Path(r["dir"]).relative_to(root)),
                     "s_path": str((Path(r["dir"]) / "s_paths.npz").relative_to(root)),
                     "valid": r["valid"]}
                    for c, r in zip(cfgs, results) if r["valid"]],
    }
    (root / "s_manifest.json").write_text(json.dumps(manifest, indent=1))

    # Z-level convexity certs on a wide grid (canonical forms, U-agnostic)
    certdir = root / "certificates"
    certdir.mkdir(parents=True, exist_ok=True)
    import z_funcs
    for z in ("firm_profit", "worker_income"):
        f = z_funcs.make_z(z, constants[z])
        c = certs.convex_grid_cert(f, 0.02, 50.0, n=4001)
        c["z"] = z
        c["z_constants"] = constants[z]
        (certdir / f"{z}.json").write_text(json.dumps(c, indent=1))

    valid = [r for r in results if r["valid"]]
    lines = ["# Closed-form branches (subagent A) — summary", "",
             f"j_mode: {args.j_mode}",
             f"constants: {json.dumps({z: {k: constants[z][k] for k in ('c', 's_star', 'b') if k in constants[z]} for z in constants})}",
             "",
             "| run_id | Z | U | dir | valid | corr (SIM-ONLY) | RV disp | envelope |",
             "|---|---|---|---|---|---|---|---|"]
    for cfg, r in zip(cfgs, results):
        corr = f"{r['corr']:+.4f}" if r["corr"] is not None else "—"
        disp = f"{r['rv_dispersion']:.3f}" if r["rv_dispersion"] is not None else "—"
        lines.append(f"| {r['run_id']} | {cfg['z']} | {cfg['u']} | "
                     f"{cfg['run_dir_name']} | {r['valid']} | {corr} | {disp} | "
                     f"{r['envelope']} |")
    lines += ["", f"{len(valid)}/20 VALID; headline corr is simulation-only.",
              "INVALID runs carry REASON.json and are excluded from any headline.",
              "",
              "Constants are PROVISIONAL unless relayed from B's UNION pool "
              "(all 30 runs). s arrays for B's read-only union pooling: "
              "s_manifest.json + per-run s_paths.npz."]
    (root / "summary_closed_form.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"\ns manifest: {root / 's_manifest.json'}")
    return 0 if len(valid) == 20 else 1


if __name__ == "__main__":
    sys.exit(main())
