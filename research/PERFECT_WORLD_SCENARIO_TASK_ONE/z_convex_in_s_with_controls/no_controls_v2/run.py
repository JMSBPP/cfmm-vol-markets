"""
no_controls_v2/run.py — real-data replication, no controls, WITH TWO FIXES
(user 2026-12: "fix first", after no_controls/ returned 12/12 AGREE at low power).

Fix (b) — constants from VALID runs only.
  The pilot z_constants pooled ALL runs of a Z, including the Q19a-excluded
  SECOP (I_ai/I) runs whose s collapses to 0 or explodes. Worker: 4 of 8 pooled
  runs are identically 0, so median(s) = s* = 0.0925 sat below every real and
  almost every simulated s -> V was on its linear branch 100% of months.
  Here c = p95, s* = median are recomputed on the pooled VALID s_paths
  (t=1..120, winsor p99.5 grid-only -> median/p95 invariant), same rule as
  run_all.pilot_constants, minus the INVALID runs (consistent with Q19a).
  Still PROVISIONAL: AR2022 runs (B) are not in the pool yet (#205).
  s paths do not depend on Z constants, so no re-simulation is needed.

Fix (a) — no-convexity baseline.
  Var_w Z ~ Z'(s)^2 Var_w(s) and Var_w(s) ~ s^2 RV_w, so corr(VarZ, RV) > 0
  partly by construction. Baseline: same statistic with Z := s (linear).
  Convexity excess per path/real:  dRho = rho(VarZ,RV) - rho(Var s,RV).
  Verdicts: (i) level rho vs sim within-path 95% band (as v1);
            (ii) real dRho vs sim within-path dRho 95% band;
            (iii) is real dRho > 0 (block-bootstrap 95% CI excludes 0)?
"""
import glob, json, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "no_controls"))
import run as v1  # noqa: E402  (real_s, windows, corr, rowcorr, hac_t, ZC)
import z_funcs  # noqa: E402

ZC, L = v1.ZC, v1.L
rng = np.random.default_rng(20261211)


def cells():
    out = []
    for p in sorted(glob.glob(str(ZC / "*" / "*" / "j*" / "config.json"))):
        if "tasks_automation" in p:
            continue
        d = Path(p).parent
        out.append((d, json.loads(Path(p).read_text()), not (d / "REASON.json").exists()))
    return out


def valid_constants(cs):
    res = {}
    for z in ("firm_profit", "worker_income"):
        pooled = np.concatenate([np.load(d / "s_paths.npz")["s"][:, 1:].ravel()
                                 for d, c, ok in cs if ok and c["z"] == z])
        cap = float(np.quantile(pooled, .995)); pw = np.minimum(pooled, cap)
        old = next(c["z_constants"] for d, c, ok in cs if c["z"] == z)
        res[z] = {"c": float(np.quantile(pw, .95)), "s_star": float(np.median(pw)),
                  "b": old.get("b", .8), "winsorize_cap_p99_5": cap,
                  "n_pooled": int(pooled.size),
                  "n_runs": sum(1 for d, c, ok in cs if ok and c["z"] == z),
                  "old_pilot": {k: old[k] for k in ("c", "s_star")},
                  "source": "PROVISIONAL: VALID-only pool of A runs (Q19a SECOP excl), AR2022 not yet pooled (#205)"}
    return res


def boot_diff(vz, vs, rv, B=2000):
    n = len(rv); nb = int(np.ceil(n / L)); out = []
    for _ in range(B):
        st = rng.integers(0, n - L + 1, nb)
        ix = (st[:, None] + np.arange(L)[None, :]).ravel()[:n]
        out.append(v1.corr(vz[ix], rv[ix]) - v1.corr(vs[ix], rv[ix]))
    out = np.array(out); out = out[np.isfinite(out)]
    return [float(np.quantile(out, .025)), float(np.quantile(out, .975))] if len(out) else [None, None]


def band(x, v):
    x = x[np.isfinite(x)]; lo, hi = np.quantile(x, [.025, .975])
    return float(np.median(x)), [float(lo), float(hi)], (
        "DEGENERATE" if not np.isfinite(v) else "AGREE" if lo <= v <= hi else "DISAGREE")


def main():
    cs = cells(); K = valid_constants(cs); rows = []
    for d, cfg, ok in cs:
        cell = f"{cfg['z']}/{cfg['u']}/{d.name}"
        s, common, err = v1.real_s(cfg)
        r = {"cell": cell, "n_months": len(common)}
        if err or not ok:
            r.update(status="EXCLUDED", reason=err or "sim INVALID (Q19a SECOP)"); rows.append(r); continue
        f = z_funcs.make_z(cfg["z"], K[cfg["z"]])
        vz, rv = v1.windows(s, f(s)); vs, _ = v1.windows(s, s)
        rho, rho_s = v1.corr(vz, rv), v1.corr(vs, rv)
        S = np.load(d / "s_paths.npz")["s"][:, :len(common)]
        vzS, rvS = v1.windows(S, f(S)); vsS, _ = v1.windows(S, S)
        rz, rs = v1.rowcorr(vzS, rvS), v1.rowcorr(vsS, rvS)
        med, b95, ver = band(rz, rho)
        dmed, d95, dver = band(rz - rs, rho - rho_s)
        kink = K[cfg["z"]]["s_star"] if cfg["z"] == "worker_income" else K[cfg["z"]]["c"]
        curved = float(np.mean(s < kink)) if cfg["z"] == "firm_profit" else float(np.mean(s > kink))
        bc = boot_diff(vz, vs, rv)
        r.update(status="OK", rho_real=rho, rho_real_linear=rho_s, drho_real=rho - rho_s,
                 drho_boot95=bc, drho_sig_pos=bool(bc[0] is not None and bc[0] > 0),
                 hac_t=(v1.hac_t(vz, rv)[1] if np.isfinite(rho) else float("nan")),
                 sim_rho_med=med, sim_rho_95=b95, verdict_level=ver,
                 sim_drho_med=dmed, sim_drho_95=d95, verdict_convexity=dver,
                 kink=kink, frac_months_branch=curved,
                 branch_note="firm: s<c quadratic; worker: s>s* switch (kink inside range iff 0<frac<1)",
                 frac_sim_paths_cross_kink=float(np.mean(((S[:, 1:] > kink).any(1)) & ((S[:, 1:] < kink).any(1)))))
        rows.append(r)
    out = {"experiment": "z_convex_in_s_with_controls/no_controls_v2 — real data, no controls, fixes (a)+(b)",
           "window_increments": L, "constants_valid_only": K, "cells": rows}
    (HERE / "results.json").write_text(json.dumps(out, indent=1))
    hdr = ("| cell | mo | branch frac | rho real | rho lin | dRho real [boot95] | sim rho med [95] | lvl | sim dRho med [95] | convex |\n"
           "|---|---|---|---|---|---|---|---|---|---|\n")
    ls = []
    for r in rows:
        if r["status"] != "OK":
            ls.append(f"| {r['cell']} | {r['n_months']} | — | — | — | — | — | EXCL | — | — |"); continue
        b = [x if x is not None else float("nan") for x in r["drho_boot95"]]
        ls.append(f"| {r['cell']} | {r['n_months']} | {r['frac_months_branch']:.2f} | {r['rho_real']:+.3f} | "
                  f"{r['rho_real_linear']:+.3f} | {r['drho_real']:+.3f} [{b[0]:+.2f},{b[1]:+.2f}] | "
                  f"{r['sim_rho_med']:+.2f} [{r['sim_rho_95'][0]:+.2f},{r['sim_rho_95'][1]:+.2f}] | {r['verdict_level']} | "
                  f"{r['sim_drho_med']:+.3f} [{r['sim_drho_95'][0]:+.2f},{r['sim_drho_95'][1]:+.2f}] | {r['verdict_convexity']} |")
    k = "\n".join(f"- {z}: c={v['c']:.4f} s*={v['s_star']:.4f} (pilot c={v['old_pilot']['c']:.4f} s*={v['old_pilot']['s_star']:.4f}), {v['n_runs']} VALID runs"
                  for z, v in K.items())
    txt = "Constants (VALID-only pool):\n" + k + "\n\n" + hdr + "\n".join(ls) + "\n"
    (HERE / "table.md").write_text(txt); print(txt)


if __name__ == "__main__":
    main()
