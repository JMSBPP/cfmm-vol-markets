"""
run_all.py — subagent A's 20 closed-form runs (firm_profit 12 + worker_income 8).

Usage:
  python run_all.py --j-mode colombia_croma --constants constants.json
      [--ai-proxy {botz,wb_rd,wb_patents,secop_ai,tbd}] [--labour-share {constructed,proxy,tbd}]
  python run_all.py --j-mode us_fred --constants constants.json   (SUPERSEDED)
  python run_all.py --j-mode colombia_croma --pilot --out-root /tmp/scratch
      (--pilot computes PROVISIONAL pooling constants for infrastructure
       testing only; final runs must use B's union-pooled constants relayed
       by the coordinator, passed via --constants.)

ESTIMAND: COLOMBIA via the Croma API (user decision 2026-12-10).
global_assumed / us_fred are retained but SUPERSEDED for this estimand.

USER DECISIONS Q1-Q4 (2026-12-10, FINAL-eligible s arrays):
  Q1: per-run s_t/s0 normalization (identity for closed-form, s0=1);
      winsorize p99.5 for CONSTANTS POOLING + GRID CAP only; RV/corr on
      as-consumed normalized s.
  Q2: a-side stays international AI index — BOTZ primary (live), with
      REQUIRED Colombian-exposure normalization
      a_t = (X_t/X_0)*(PIB_CO_real_t/PIB_CO_real_0) (Banrep REAL 15152).
      K_ai/L and I_ai/I cells -> BOTZ; K_ai/K and AEI stay TBD sim-only.
      wb_rd/wb_patents/secop_ai SHELVED as later Colombia robustness
      (parameterized via --ai-proxy). NVDA / nominal-PIB / intensity-form
      sensitivities later (TASKS.md).
  Q3: GEIH INGLABO short history 2023-01..2026-09 KEPT (43 mo); kappa=2,
      xi=2.5*sqrt(theta) ASSUMED; rationale: AI is recent, pre-2023 wages
      carry no information for this estimand.
  Q4: labour share j1 CONSTRUCTED = wage bill / nominal PIB, preferred
      mean(INGLABO) x employed count (DANE 'employed', full window);
      --labour-share constructed (default); proxy/tbd legacy options.

Legacy a-side mapping (SUPERSEDED modes): global_assumed -> OECD MSTI;
us_fred -> ANBERDi4 USA (July-anchor interpolation, NO tail-fill,
kappa/xi ASSUMED — B's fixes).

Canonical Z constants (coordinator 2026-12-10, UNION POOLING; Q19a user
ruling 2026-12-10 shrinks the FINAL pool to 22 = A's 12 VALID + B's 10
AR2022; the 8 SECOP I_ai/I INVALID cells stay EXCLUDED as documented data
findings, no flooring/clipping/proxy substitution): constants must be
IDENTICAL across all 22 FINAL runs. Sequence: user Q1
(j-source) -> A sims persist post-clip s arrays (s_paths.npz per run +
s_manifest.json) -> B READ-ONLY loads A's s arrays, pools the union of all
22 runs, recomputes c = p95, s* = median, grids -> coordinator relays final
constants (sha256-gated) -> A regenerates certs + corr. --pilot here is
PROVISIONAL testing only.

a-side source for I_ai/I flips with j-mode for geographic consistency:
  global_assumed -> OECD-aggregate MSTI BERD/GERD
  us_fred        -> ANBERDi4 USA (C26+J)/_T (July-anchor interpolation,
                    NO tail-fill, kappa/xi flagged ASSUMED — B's fixes)
Run-id injectivity (LAWS.one_output_per_run): ((z*3+u)*2+j)*3+a, asserted
distinct across all 20 runs before any output is written.
"""
import argparse
import hashlib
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
'''


def _resolve_a_source(asrc, aname, j_mode, ai_proxy):
    """Q2 (user 2026-12-10): BOTZ primary international AI index for every
    a-side cell with a proxy (K_ai/L and I_ai/I); K_ai/K and AEI stay TBD
    (sim-only). wb_rd/wb_patents/secop_ai SHELVED as later Colombia
    robustness (parameterized). Legacy modes keep their old mapping."""
    if j_mode == "colombia_committed":
        # Milestone 8 (A3): ALL FOUR a-cells have committed sources — K_ai/K
        # (PIM v2 x m_AI=.02) and AEI are NO LONGER TBD sim-only. I_ai/I is
        # SECOP II / FBKF (Q5 PRIMARY), not BOTZ; K_ai/L stays BOTZ + CO
        # exposure (Q2). --ai-proxy is ignored in this mode.
        if "K_ai/L" in aname:
            return "botz"
        if "K_ai/K" in aname:
            return "kaik"
        if "I_ai/I" in aname:
            return "iaii"
        if "AEI" in aname:
            return "aei"
        return asrc
    if j_mode != "colombia_croma":
        if asrc == "rd_share":
            return "anberd_us" if j_mode == "us_fred" else "msti"
        return asrc
    if asrc == "rd_share" or (asrc == "assumed_tbd" and "I_ai/I" in aname):
        return {"botz": "botz", "wb_rd": "wb_rd", "wb_patents": "wb_patents",
                "secop_ai": "secop_ai", "tbd": "assumed_tbd"}[ai_proxy]
    if asrc == "assumed_tbd" and "K_ai/L" in aname:
        return "botz"
    return asrc


def build_configs(j_mode, constants, ai_proxy="botz", labour_share_mode="constructed"):
    cfgs = []
    for z, pairs in (("firm_profit", FIRM_PAIRS), ("worker_income", WORKER_PAIRS)):
        for (ji, ai, jname, aname, jkind, asrc, defl) in pairs:
            a_source = _resolve_a_source(asrc, aname, j_mode, ai_proxy)
            if j_mode == "colombia_croma" and a_source == "botz":
                aname = aname.split(" (")[0] + " (BOTZ proxy, CO-exposure normalized)"
            if j_mode == "colombia_committed":
                aname = aname.split(" (")[0] + {
                    "botz": " (BOTZ proxy, CO-exposure normalized, committed)",
                    "kaik": " (PIM v2 x m_AI=.02, committed DERIVED-PARTIAL)",
                    "iaii": " (SECOP II / FBKF, committed)",
                    "aei": " (AIOE x GEIH, committed; Q18 exp transform APPROVED)",
                }[a_source]
                defl = None  # US deflator policy RETIRED for this estimand
            if j_mode == "colombia_croma" and defl is not None:
                defl = None  # US deflator policy RETIRED for this estimand
            for u in ("ces", "cobb_douglas"):
                cfg = {
                    "z": z, "z_idx": Z_IDX[z], "u": u, "u_idx": U_IDX[u],
                    "j_idx": ji, "a_idx": ai, "j_name": jname, "a_name": aname,
                    "j_kind": jkind, "j_mode": j_mode,
                    "a_source": a_source, "deflator": defl,
                    "ai_proxy": ai_proxy, "labour_share_mode": labour_share_mode,
                    "z_constants": {k: v for k, v in constants[z].items()
                                    if k != "grid_values"},
                    "run_dir_name": DIR_NAMES[(z, ji, ai)],
                }
                if constants[z].get("grid_values") is not None:
                    # relayed union cert grid: runtime-only (private key),
                    # NEVER persisted (B commits the pooled constants file).
                    cfg["_cert_grid"] = constants[z]["grid_values"]
                cfg["run_id"] = certs.run_id(cfg["z_idx"], cfg["u_idx"], ji, ai)
                cfg["seed"] = 42 + cfg["run_id"]
                cfgs.append(cfg)
    ids = [c["run_id"] for c in cfgs]
    assert len(ids) == len(set(ids)) == 20, "run-id injectivity violated"
    return cfgs


def pilot_constants(j_mode, ai_proxy="botz", labour_share_mode="constructed"):
    """PROVISIONAL pooling pilot (testing only; final constants come from B).

    Pooling (RULING 2026-12-10 + user Q1): pool STOCHASTIC levels t=1..120
    only (deterministic t=0 s0=1 EXCLUDED); WINSORIZE at p99.5 for constants
    + grid cap ONLY (c=p95 and median are invariant to a p99.5 cap; the cap
    becomes the grid hi). RV/corr never see the winsorized s.
    """
    out = {}
    for z, pairs in (("firm_profit", FIRM_PAIRS), ("worker_income", WORKER_PAIRS)):
        pooled = []
        for (ji, ai, jname, aname, jkind, asrc, defl) in pairs:
            asrc = _resolve_a_source(asrc, aname, j_mode, ai_proxy)
            if j_mode in ("colombia_croma", "colombia_committed") and defl is not None:
                defl = None
            cfg = {"z": z, "z_idx": Z_IDX[z], "j_idx": ji, "a_idx": ai,
                   "j_kind": jkind, "j_mode": j_mode,
                   "a_source": asrc, "deflator": defl,
                   "j_name": jname, "a_name": aname,
                   "ai_proxy": ai_proxy, "labour_share_mode": labour_share_mode}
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
                pooled.append(s[:, 1:].ravel())  # t=1..120 (ruling: drop t=0)
        pooled = np.concatenate(pooled)
        # Q1 ruling 4: winsorize p99.5 for CONSTANTS + GRID CAP only.
        cap = float(np.quantile(pooled, 0.995))
        pw = np.minimum(pooled, cap)
        out[z] = {"c": float(np.quantile(pw, 0.95)),
                  "s_star": float(np.median(pw)), "b": 0.8,
                  "winsorize_cap_p99_5": cap,
                  "winsorize_policy": "p99.5 cap for constants pooling + grid "
                                      "hi ONLY (user Q1 ruling 4); c=p95 and "
                                      "median invariant to the cap; RV/corr "
                                      "on as-consumed normalized s",
                  "source": "PROVISIONAL pilot by A (testing only — replace "
                            "with B's relayed constants for final runs)",
                  "pooling": "stochastic s levels t=1..120 across Z's U-variants "
                             "and j/a pairs (N=1000 x 120 x runs); deterministic "
                             "t=0 EXCLUDED (coordinator ruling 2026-12-10)",
                  "n_pooled": int(pooled.size)}
    return out


def _exec(cfg_and_dir):
    cfg, outdir = cfg_and_dir
    return pipeline.run_one(cfg, outdir)


def _pool_entry(c, r, root):
    """Pool-prep entry for one VALID run (Q19a): sha256 of the UNCLIPPED
    float64 (1000,121) s levels npz + array checks + j/a provenance.
    B pools t=1..120 via [:,1:] (coordinator ruling 2026-12-10)."""
    d = Path(r["dir"])
    npz = d / "s_paths.npz"
    s = np.load(npz)["s"]
    calib = json.loads((d / "calibration.json").read_text())
    prov = {}
    for side in ("j", "a"):
        p = calib[f"{side}_side"]["provenance"]
        cov = p.get("coverage", {})
        prov[side] = {"source": p.get("source"),
                      "status": cov.get("status"),
                      "n_months": cov.get("n_months"),
                      "kappa_xi": cov.get("kappa_xi"),
                      "flags": cov.get("flags", [])}
    return {"run_id": r["run_id"], "z": c["z"], "u": c["u"],
            "j": c["j_name"], "a": c["a_name"],
            "j_idx": c["j_idx"], "a_idx": c["a_idx"],
            "dir": str(d.relative_to(root)),
            "s_path": str(npz.relative_to(root)),
            "valid": r["valid"],
            "sha256_s_npz": hashlib.sha256(npz.read_bytes()).hexdigest(),
            "array_checks": {"dtype": str(s.dtype), "shape": list(s.shape),
                             "all_finite": bool(np.isfinite(s).all()),
                             "strictly_positive": bool((s > 0).all()),
                             "s0_equals_1": bool(np.all(s[:, 0] == 1.0)),
                             "unclipped_levels_t0_t120": True},
            "provenance": prov}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--j-mode", choices=cal.J_MODES, required=True)
    ap.add_argument("--constants", help="JSON file with B's relayed constants")
    ap.add_argument("--pilot", action="store_true",
                    help="provisional A pilot constants (testing only)")
    ap.add_argument("--out-root", default=None,
                    help="override output root (scratch testing)")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--ai-proxy", choices=("botz", "wb_rd", "wb_patents", "secop_ai", "tbd"),
                    default="botz",
                    help="Colombia I_ai/I proxy — Q2 (2026-12-10): botz "
                         "(DEFAULT, international AI index + CO-exposure "
                         "normalization); wb_rd/wb_patents/secop_ai SHELVED "
                         "as later robustness; tbd = ASSUMED sim-only")
    ap.add_argument("--labour-share", choices=("constructed", "proxy", "tbd"),
                    default="constructed",
                    help="Colombia labour_share — Q4 (2026-12-10): constructed "
                         "(DEFAULT) = mean(INGLABO) x employed / PIB nominal; "
                         "proxy = raw sum(INGLABO)/PIB (legacy); tbd = ASSUMED "
                         "(legacy)")
    args = ap.parse_args()

    if args.constants:
        constants = json.loads(Path(args.constants).read_text())
    elif args.pilot:
        constants = pilot_constants(args.j_mode, args.ai_proxy, args.labour_share)
        print("PROVISIONAL pilot constants:", json.dumps(constants, indent=1))
    else:
        sys.exit("need --constants (final) or --pilot (testing only)")

    cfgs = build_configs(args.j_mode, constants, args.ai_proxy, args.labour_share)
    if args.j_mode == "colombia_croma":
        # Pre-warm the 24h Croma disk cache SEQUENTIALLY in this process so
        # the 4 pool workers never race duplicate fresh calls (the quarterly
        # GEIH wage alone is 40 calls; 4x duplication would breach the
        # 100-requests/24h per-endpoint rate limit).
        seen = set()
        for cfg in cfgs:
            jkey = ("j", cfg["j_kind"], cfg["labour_share_mode"])
            if jkey not in seen:
                seen.add(jkey)
                pipeline._j_side(cfg)
            akey = ("a", cfg["a_source"])
            if akey not in seen:
                seen.add(akey)
                pipeline._a_side(cfg)
    root = Path(args.out_root) if args.out_root else Z_ROOT
    jobs = []
    for cfg in cfgs:
        outdir = root / cfg["z"] / cfg["u"] / cfg["run_dir_name"]
        outdir.mkdir(parents=True, exist_ok=True)
        cfg_pub = {k: v for k, v in cfg.items() if not k.startswith("_")}
        (outdir / "config.json").write_text(json.dumps(cfg_pub, indent=1))
        (outdir / "runner.py").write_text(RUNNER_TEMPLATE)
        jobs.append((cfg, str(outdir)))

    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        results = list(ex.map(_exec, jobs))

    # s-array manifest (coordinator requirement 2026-12-10; Q19a pool-prep):
    # B READ-ONLY loads these s arrays (A UNCLIPPED closed-form; B post-clip
    # AR) to pool the UNION of the 22 FINAL runs (12 A VALID + 10 B AR2022).
    excluded = []
    for c, r in zip(cfgs, results):
        if not r["valid"]:
            rj = Path(r["dir"]) / "REASON.json"
            fc = (json.loads(rj.read_text()).get("failed_certificates", [])
                  if rj.is_file() else [])
            excluded.append({"run_id": r["run_id"], "z": c["z"], "u": c["u"],
                             "dir": str(Path(r["dir"]).relative_to(root)),
                             "failed_certificates": fc})
    manifest = {
        "purpose": "union pooling of simulated s across the 22 FINAL runs "
                   "(Q19a: A 12 VALID + B 10 AR2022) -> canonical c=p95, "
                   "s*=median, grids",
        "status": ("PROVISIONAL Z CONSTANTS ONLY — colombia_committed "
                   "ZERO-NETWORK wiring (Q14a employee wage FULL 120mo "
                   "single-source DANE-direct, Q17 APPROVED; Q2a D1/PIB "
                   "labour share; Q5 SECOP II I_ai/I; Q13a AEI with Q18 "
                   "APPROVED exp transform, tag aei_exp_transform_ASSUMED "
                   "retained). Constants are A-only pilot; USER GO FINAL "
                   "(Q19a 2026-12-10): FINAL pool = 22 (12 A VALID + 10 B "
                   "AR2022); 8 SECOP I_ai/I INVALID cells stay EXCLUDED as "
                   "documented data findings (REASON.json kept; no "
                   "flooring/clipping/proxy substitution). FINAL 12 re-run "
                   "GATED on sha256 match of B2's frozen "
                   "union_pooled_constants.json (mismatch = STOP)."
                   if args.pilot and args.j_mode == "colombia_committed" else
                   "PROVISIONAL Z CONSTANTS ONLY — s arrays FINAL-ELIGIBLE "
                   "(user Q1-Q4 approved 2026-12-10: per-run s_t/s0 "
                   "normalization; CO-exposure a-side via Banrep real PIB "
                   "15152; constructed labour share j1; GEIH short history "
                   "kept). Constants here are A-only pilot pending B's "
                   "union pool (A20+B10); final certs/corr HELD until the "
                   "union constants are relayed."
                   if args.pilot else
                   "FINAL — constants relayed from B's union pool"),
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
            "convention": "RULING (coordinator 2026-12-10): union pooling "
                          "EXCLUDES the deterministic t=0; pool stochastic "
                          "levels t=1..120 only, across the 22 FINAL runs "
                          "(Q19a: 12 A VALID + 10 B AR2022; 8 SECOP INVALID "
                          "excluded).",
            "A_closed_form": "UNCLIPPED s, (1000,121) LEVELS t=0..120; "
                             "pooler slices [:, 1:] (120 levels). Z itself "
                             "consumes every level incl. t=0.",
            "B_ar": "POST-CLIP s (AR box clip applies to s itself), "
                    "(1000,121) levels t=0..120 (B implemented ruling 2), "
                    "pool [:, 1:]; keys=run_id, in "
                    "z_convex_in_s/{firm_profit,worker_income}/"
                    "tasks_automation_reinstatement/s_arrays.npz",
            "cert_grid": "quantile-spaced 4001-point grid over the pooled s "
                         "support (uniform REJECTED; B's quantile_grid recipe, "
                         "endpoints +/-1%, log-spaced fallback if degenerate); "
                         "convexity = diff of first divided differences >= "
                         "-1e-10*max(1,mean|z|) (B's runner.convexity_cert; "
                         "sign-equivalent to 2nd divided differences, "
                         "spacing>0); every run's [p1,p99] resolved; min "
                         "in-support spacing reported in certificates.json",
        },
        "entries": [_pool_entry(c, r, root)
                    for c, r in zip(cfgs, results) if r["valid"]],
        "q19a_ruling": {
            "approved_by_user": "2026-12-10",
            "decision": "8 SECOP II I_ai/I INVALID cells stay EXCLUDED as "
                        "documented data findings (REASON.json kept; no "
                        "flooring/clipping/proxy substitution)",
            "excluded_runs": excluded,
        },
        "final_pool_plan": {
            "n_runs": 22,
            "composition": "12 A VALID closed-form + 10 B AR2022",
            "per_z": {"firm_profit": "8A+6B=14",
                      "worker_income": "4A+4B=8"},
            "pooling": "t=1..120 via [:,1:], per-run s_t/s0 normalized",
            "constants": "winsor p99.5 GRID-ONLY; c=p95(s), s*=median(s)",
            "gate": "FINAL 12 re-run gated on sha256 match of B2's frozen "
                    "union_pooled_constants.json (mismatch = STOP)",
        },
    }
    (root / "s_manifest.json").write_text(json.dumps(manifest, indent=1))

    # Z-level convexity certs: QUANTILE-spaced 4001-pt grid over the pooled
    # STOCHASTIC s support of each Z's valid runs (t=1..120, ruling 2+3),
    # diff of first divided differences (B-aligned), per-run [p1,p99]
    # resolution.
    certdir = root / "certificates"
    certdir.mkdir(parents=True, exist_ok=True)
    import z_funcs
    for z in ("firm_profit", "worker_income"):
        f = z_funcs.make_z(z, constants[z])
        pools, supports = [], []
        for cfg, r in zip(cfgs, results):
            if cfg["z"] != z or not r["valid"]:
                continue
            sp = np.load(Path(r["dir"]) / "s_paths.npz")["s"][:, 1:]
            pools.append(sp.ravel())
            q1, q99 = np.quantile(sp, [0.01, 0.99])
            supports.append((float(q1), float(q99)))
        if pools:
            pool = np.concatenate(pools)
            cap = constants[z].get("winsorize_cap_p99_5")
            if cap is None:
                cap = float(np.quantile(pool, 0.995))
            c = certs.convex_grid_cert_quantile(
                f, np.minimum(pool, cap), run_supports=supports,
                grid=constants[z].get("grid_values"))
        else:
            c = {"law": "z_convex_in_s", "all_pass": False,
                 "note": "no valid runs for this Z — grid cert not computed"}
        c["z"] = z
        c["z_constants"] = {k: v for k, v in constants[z].items()
                            if k != "grid_values"}
        (certdir / f"{z}.json").write_text(json.dumps(c, indent=1))

    valid = [r for r in results if r["valid"]]
    lines = ["# Closed-form branches (subagent A) — summary", "",
             f"j_mode: {args.j_mode}"
             + (f" (ai_proxy={args.ai_proxy}, labour_share={args.labour_share})"
                if args.j_mode == "colombia_croma" else
                " (ZERO-NETWORK committed snapshots; Q14a/Q2a/Q5/Q13a wiring)"
                if args.j_mode == "colombia_committed" else " (SUPERSEDED mode)"),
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
              ("Constants PROVISIONAL (A-only pilot); s arrays for B's "
               "read-only union pooling: s_manifest.json + per-run s_paths.npz."
               if args.pilot else
               "Constants FINAL — B's UNION pool (22 runs, Q19a) relayed by the "
               "coordinator; cert grids used EXACTLY as relayed. s arrays "
               "unchanged (constants-independent): s_manifest.json + per-run "
               "s_paths.npz.")]
    (root / "summary_closed_form.md").write_text("\n".join(lines) + "\n")
    if args.j_mode == "colombia_committed":
        cov = _coverage_table(cfgs, results, root)
        with open(root / "summary_closed_form.md", "a") as fh:
            fh.write("\n" + cov + "\n")
        print("\n" + cov)
    print(f"\ns manifest: {root / 's_manifest.json'}")
    return 0 if len(valid) == 20 else 1


def _coverage_table(cfgs, results, root):
    """REAL/DERIVED/ASSUMED coverage per j/a per cell (milestone 8 requirement).

    Reads each run's calibration.json provenance.coverage blocks. ASSUMED
    months are EXCLUDED from calibration spans (never backfilled) and listed
    here; Q18 exp transform is user-APPROVED (tag aei_exp_transform_ASSUMED
    retained — level modeling assumption).
    """
    lines = ["## Coverage table — REAL / DERIVED / ASSUMED per j/a per cell",
             "",
             "Status legend: REAL = committed monthly observations; DERIVED =",
             "constructed/interpolated from REAL anchors; DERIVED-PARTIAL =",
             "DERIVED with an ASSUMED anchor (m_AI=.02, never FITS). ASSUMED",
             "months are EXCLUDED from the calibration span (no backfill) and",
             "listed below. κ/ξ: real-calibrated for monthly-REAL series;",
             "ASSUMED scale-aware for interpolated series (B's fix: j wage",
             "2.5√θ, j share 2.6667√θ, a-side 6√θ; κ=2).",
             "",
             "| run_id | Z | U | j cell | j status | j months (excl) | j κ/ξ | a cell | a status | a months (excl) | a κ/ξ |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    seen_pairs = {}
    for cfg, r in zip(cfgs, results):
        calib = json.loads((Path(r["dir"]) / "calibration.json").read_text())
        jc = calib["j_side"]["provenance"].get("coverage", {})
        ac = calib["a_side"]["provenance"].get("coverage", {})

        def cell(c, name):
            n = c.get("n_months", "?")
            ex = len(c.get("excluded_assumed_months", [])) + \
                len(c.get("excluded_zero_months", []))
            excl = f"{n} (−{ex})" if ex else str(n)
            return (name, c.get("status", "?"), excl,
                    c.get("kappa_xi", "?"))
        jn, js_, je, jk = cell(jc, cfg["j_name"])
        an, as_, ae, ak = cell(ac, cfg["a_name"].split(" (")[0])
        lines.append(f"| {r['run_id']} | {cfg['z']} | {cfg['u']} | {jn} | {js_} "
                     f"| {je} | {jk} | {an} | {as_} | {ae} | {ak} |")
        key = (cfg["z"], cfg["j_idx"], cfg["a_idx"])
        if key not in seen_pairs:
            seen_pairs[key] = (cfg, jc, ac)
    invalid = [(cfg, r) for cfg, r in zip(cfgs, results) if not r["valid"]]
    if invalid:
        lines += ["", "### INVALID runs (excluded from headline)", ""]
        for cfg, r in sorted(invalid, key=lambda t: t[1]["run_id"]):
            rj = Path(r["dir"]) / "REASON.json"
            fc = []
            if rj.is_file():
                fc = json.loads(rj.read_text()).get("failed_certificates", [])
            lines.append(f"- run {r['run_id']} ({cfg['z']}/{cfg['u']}/"
                         f"{Path(r['dir']).name}): failed certificates: "
                         f"{', '.join(fc) or '?'}")
        lines += ["",
                  "Diagnosed cause (all INVALID cells in this PROVISIONAL set "
                  "are SECOP II I_ai/I): the committed Q5 PRIMARY series is a "
                  "lumpy procurement-flow share — 77 non-contiguous nonzero "
                  "months with order-of-magnitude jumps — so real-calibrated "
                  "theta ~ 80 (annualized vol ~ 894%). Closed-form log-Euler "
                  "paths then underflow to s = 0 exactly (log 0 undefined -> "
                  "RV/corr nan) or explode (s ~ 2e4); rv_dispersion (and CD "
                  "cd_limit_check) certificates fail LOUDLY. No silent "
                  "flooring, clipping or backfill applied. USER RULED Q19(a) "
                  "(2026-12-10): these 8 cells stay EXCLUDED as documented "
                  "data findings (REASON.json kept; no flooring/clipping/"
                  "proxy substitution). FINAL pool = 22 (12 A VALID + 10 B "
                  "AR2022). Quarterly-aggregated SECOP I_ai/I sensitivity "
                  "(tests the monthly-resolution lumpiness hypothesis) is "
                  "POST-FINAL (TASKS.md).", ""]
    lines += ["", "### Excluded months & flags (per pair, both U variants share calibration)", ""]
    for key, (cfg, jc, ac) in seen_pairs.items():
        lines.append(f"- **{cfg['z']} j{cfg['j_idx']}a{cfg['a_idx']}** "
                     f"({cfg['j_name']} × {cfg['a_name'].split(' (')[0]}):")
        for side, c in (("j", jc), ("a", ac)):
            exa = c.get("excluded_assumed_months", [])
            exz = c.get("excluded_zero_months", [])
            if exa:
                lines.append(f"  - {side}: {len(exa)} ASSUMED months excluded: "
                             f"{exa[0]}..{exa[-1]}")
            if exz:
                lines.append(f"  - {side}: {len(exz)} zero months excluded from "
                             f"log-calibration (TRUE zeros, not missing): "
                             f"{exz[0]}..{exz[-1]}")
            fl = c.get("flags", [])
            if fl:
                lines.append(f"  - {side} flags: {', '.join(fl)}")
    lines += ["",
              "Q18 APPROVED (user): exp transform user-sanctioned, tag kept. "
              "Q17 APPROVED: wage j FULL 120mo single-source DANE-direct. "
              "Q19(a) APPROVED (user 2026-12-10): 8 SECOP I_ai/I INVALID "
              "cells stay EXCLUDED as documented data findings (REASON.json "
              "kept; no flooring/clipping/proxy substitution); FINAL pool "
              "shrinks to 22 = 12 A VALID + 10 B AR2022 (firm 8A+6B=14, "
              "worker 4A+4B=8); winsor p99.5 GRID-ONLY, c=p95(s), "
              "s*=median(s); FINAL 12 re-run GATED on sha256 match of B2's "
              "frozen union_pooled_constants.json (mismatch = STOP). "
              "POST-FINAL sensitivities (TASKS.md): Q11 m_AI sweep "
              "{.01,.05,.10,.25,.50,1}; Q12a NVDA/HS6-847950; "
              "quarterly-aggregated SECOP I_ai/I (tests monthly-resolution "
              "lumpiness hypothesis).",
              "",
              "Directory names are legacy (run-id keyed, LAWS.one_output_per_run); "
              "the actual a-source per run is in config.json — e.g. "
              "j0a1_unemp_iaii_botz now hosts SECOP II committed (Q5 PRIMARY), "
              "j1a1_wage_iaii_rd / j1a2_share_iaii_rd likewise.",
              "",
              "Headline corr(Var Z, RV(s)) remains SIMULATION-ONLY in every "
              "artifact; real data enters calibration.json / validation "
              "envelope only."]
    return "\n".join(lines)


if __name__ == "__main__":
    sys.exit(main())
