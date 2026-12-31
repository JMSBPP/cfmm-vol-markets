"""
no_controls/run.py — REAL-DATA replication (no controls) of z_convex_in_s.

Original (simulated) estimand, per cell:
    corr_paths( Var_t Z(s), RV(s) )  across N=1000 simulated 120-month paths.
Real data has ONE path, so the cross-path correlation is replaced by a
cross-WINDOW correlation on the observed path:
    windows w of L=12 increments (13 levels), rolling step 1;
    VarZ_w = var(Z(s_t), t in w),  RV_w = sum (dlog s_t)^2, t in w;
    rho_real = corr_w(VarZ_w, RV_w).
Like-for-like benchmark: the SAME rolling-window statistic computed inside
each simulated path of that cell (s_paths.npz, truncated to the real span),
giving a model distribution of rho_window. Verdict:
    AGREE    if rho_real in [p2.5, p97.5] of the simulated within-path dist,
    DISAGREE otherwise.
Also reported: non-overlapping-window corr, moving-block bootstrap CI
(block 12), HAC (Newey-West, 12 lags) t-stat of the standardized slope,
and the percentile of the full-span real RV(s) in the simulated RV dist.

Real s: committed zero-network loaders via pipeline._j_side/_a_side
(colombia_committed), j,a normalized to the first common month, s from the
same mrs.ces_s/cd_s, s/s0 (Q1 ruling 4), Z from the run's own z_constants
(PROVISIONAL pilot — same as the simulated runs). No controls.
"""
import glob, json, os, sys
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
ZC = HERE.parents[1] / "z_convex_in_s"
sys.path.insert(0, str(ZC / "runner"))
import pipeline, mrs, z_funcs, calibrate as cal  # noqa: E402

L = 12
rng = np.random.default_rng(20261210)


def real_s(cfg):
    _, _, jr, jp = pipeline._j_side(cfg)
    _, pap, ar, ap = pipeline._a_side(cfg)
    js = pd.Series(jr, index=pd.PeriodIndex(jp, freq="M"))
    as_ = pd.Series(ar, index=pd.PeriodIndex(ap, freq="M"))
    common = js.index.intersection(as_.index)
    jv, av = js.reindex(common).values, as_.reindex(common).values
    if np.any(av <= 0) or np.any(jv <= 0):
        return None, common, "nonpositive_level_in_real_series"
    jv, av = jv / jv[0], av / av[0]
    s = mrs.ces_s(jv, av, rho=cal.RHO_CES) if cfg["u"] == "ces" else mrs.cd_s(jv, av)
    return s / s[0], common, None


def windows(s, Z):
    """s,Z shape (..., T). returns VarZ, RV shape (..., T-L)."""
    T = s.shape[-1]
    dl2 = np.diff(np.log(s), axis=-1) ** 2
    cs = np.concatenate([np.zeros(dl2.shape[:-1] + (1,)), np.cumsum(dl2, -1)], -1)
    rv = cs[..., L:] - cs[..., :-L]                       # T-L windows
    idx = np.arange(T - L)[:, None] + np.arange(L + 1)[None, :]
    vz = np.var(Z[..., idx], axis=-1)
    return vz, rv


def corr(x, y):
    x, y = np.asarray(x), np.asarray(y)
    if x.std() < 1e-15 or y.std() < 1e-15:
        return float("nan")
    return float(np.corrcoef(x, y)[0, 1])


def rowcorr(X, Y):
    Xc = X - X.mean(1, keepdims=True); Yc = Y - Y.mean(1, keepdims=True)
    den = np.sqrt((Xc**2).sum(1) * (Yc**2).sum(1))
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den > 0, (Xc * Yc).sum(1) / den, np.nan)


def hac_t(x, y, lags=L):
    x = (x - x.mean()) / x.std(); y = (y - y.mean()) / y.std()
    b = float(x @ y / (x @ x)); e = y - b * x; u = x * e; n = len(x)
    S = u @ u
    for k in range(1, min(lags, n - 1) + 1):
        S += 2 * (1 - k / (lags + 1)) * (u[k:] @ u[:-k])
    se = np.sqrt(S) / (x @ x)
    return b, float(b / se) if se > 0 else float("nan")


def block_boot(vz, rv, B=2000):
    n = len(vz); nb = int(np.ceil(n / L)); out = []
    for _ in range(B):
        st = rng.integers(0, n - L + 1, nb)
        ix = (st[:, None] + np.arange(L)[None, :]).ravel()[:n]
        out.append(corr(vz[ix], rv[ix]))
    out = np.array(out); out = out[np.isfinite(out)]
    return [float(np.quantile(out, .025)), float(np.quantile(out, .975))] if len(out) else [None, None]


def main():
    rows = []
    for cfgp in sorted(glob.glob(str(ZC / "*" / "*" / "j*" / "config.json"))):
        if "tasks_automation" in cfgp:
            continue
        d = Path(cfgp).parent
        cfg = json.loads(Path(cfgp).read_text())
        cell = f"{cfg['z']}/{cfg['u']}/{d.name}"
        sim_valid = not (d / "REASON.json").exists()
        sim_corr = json.loads((d / "stats.json").read_text())["headline_corr_varZ_rvS"]
        s, common, err = real_s(cfg)
        r = {"cell": cell, "run_id": cfg["run_id"], "sim_valid": sim_valid,
             "sim_headline_corr_crosspath": sim_corr,
             "real_span": [str(common[0]), str(common[-1])], "n_months": len(common)}
        if err or not sim_valid:
            r.update(status="EXCLUDED", reason=err or "sim INVALID (Q19a SECOP)")
            rows.append(r); continue
        f = z_funcs.make_z(cfg["z"], cfg["z_constants"])
        Z = f(s)
        vz, rv = windows(s, Z)
        rho = corr(vz, rv)
        nonov = slice(0, None, L)
        b, t = hac_t(vz, rv) if np.isfinite(rho) else (float("nan"), float("nan"))
        # simulated like-for-like: same span length, same window stat per path
        S = np.load(d / "s_paths.npz")["s"][:, :len(common)]
        Zs = f(S)
        vzs, rvs = windows(S, Zs)
        rho_sim = rowcorr(vzs, rvs); rho_sim = rho_sim[np.isfinite(rho_sim)]
        lo, hi = np.quantile(rho_sim, [.025, .975])
        rv_full = float(np.sum(np.diff(np.log(s)) ** 2))
        rv_sim_full = np.sum(np.diff(np.log(S), axis=1) ** 2, axis=1)
        if cfg["z"] == "worker_income":
            regime = float(np.mean(s > cfg["z_constants"]["s_star"]))
        else:
            regime = float(np.mean(s < cfg["z_constants"]["c"]))
        r.update(status="OK",
                 n_windows_rolling=len(vz), n_windows_nonoverlap=len(vz[nonov]),
                 rho_real_rolling=rho,
                 rho_real_nonoverlap=corr(vz[nonov], rv[nonov]),
                 rho_real_block_boot_95ci=block_boot(vz, rv) if np.isfinite(rho) else [None, None],
                 hac_std_slope=b, hac_t=t,
                 sim_within_path_rho_median=float(np.median(rho_sim)),
                 sim_within_path_rho_95=[float(lo), float(hi)],
                 rho_real_pctile_in_sim=float(np.mean(rho_sim <= rho)) if np.isfinite(rho) else None,
                 verdict=("AGREE" if np.isfinite(rho) and lo <= rho <= hi else
                          "DEGENERATE" if not np.isfinite(rho) else "DISAGREE"),
                 rv_full_real=rv_full,
                 rv_full_pctile_in_sim=float(np.mean(rv_sim_full <= rv_full)),
                 real_s_range=[float(s.min()), float(s.max())],
                 frac_months_in_curved_regime=regime,
                 regime_note=("worker: share of months s>s* (switch branch, V linear)"
                              if cfg["z"] == "worker_income"
                              else "firm: share of months s<c (quadratic branch)"))
        rows.append(r)
    out = {"experiment": "z_convex_in_s_with_controls/no_controls — REAL-DATA replication, no controls",
           "window_increments": L, "constants": "per-run z_constants (PROVISIONAL A pilot, as in sim)",
           "agree_rule": "rho_real_rolling inside simulated within-path 95% band",
           "cells": rows}
    (HERE / "results.json").write_text(json.dumps(out, indent=1))
    hdr = "| cell | months | rho_real roll | nonov | boot95 | HAC t | sim within-path med [95] | sim cross-path | RV pct | curved | verdict |\n|---|---|---|---|---|---|---|---|---|---|---|\n"
    lines = []
    for r in rows:
        if r["status"] != "OK":
            lines.append(f"| {r['cell']} | {r['n_months']} | — | — | — | — | — | {r['sim_headline_corr_crosspath']:+.3f} | — | — | EXCLUDED ({r['reason']}) |")
            continue
        bc = r["rho_real_block_boot_95ci"]
        lines.append(f"| {r['cell']} | {r['n_months']} | {r['rho_real_rolling']:+.3f} | {r['rho_real_nonoverlap']:+.3f} | "
                     f"[{bc[0]:+.2f},{bc[1]:+.2f}] | {r['hac_t']:+.2f} | {r['sim_within_path_rho_median']:+.3f} "
                     f"[{r['sim_within_path_rho_95'][0]:+.2f},{r['sim_within_path_rho_95'][1]:+.2f}] | "
                     f"{r['sim_headline_corr_crosspath']:+.3f} | {r['rv_full_pctile_in_sim']:.2f} | "
                     f"{r['frac_months_in_curved_regime']:.2f} | {r['verdict']} |")
    (HERE / "table.md").write_text(hdr + "\n".join(lines) + "\n")
    print(hdr + "\n".join(lines))


if __name__ == "__main__":
    main()
