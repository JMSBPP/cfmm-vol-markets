"""
jensen_gap_v4/run.py — real data, no controls, Jensen-gap hedge test
(user 2026-12: option (a) after redesign_v3 showed the rolling-corr
statistic cannot detect convexity even in-model).

Per rolling window w (L=12 increments, 13 levels), path-anchored kink
(redesign_v3 rule: firm c=p95(own path), worker s*=median(own path), b=.8):
    JG_w  = mean_t Z(s_t) - Z(mean_t s_t)      Jensen gap (>=0 by convexity)
    RV_w  = sum (dlog s_t)^2                   variance-claim payoff on s
    VS_w  = var_t(s_t)                         level-variance (ideal claim)
Hedge question (ROOT.md): does a variance claim on s pay when the convexity
loss/gain realises?
    beta  = OLS slope JG_w ~ RV_w   (H1: beta>0)
    HE    = R^2(JG_w ~ RV_w)        hedge effectiveness of the RV claim
    HE_VS = R^2(JG_w ~ VS_w)        same with ideal level-variance claim
Sign check P(JG_w>0) is mechanical under convex Z — reported, not a test.
Inference: block bootstrap over windows (L=12, B=2000) 5/95 pct;
  SUPPORT iff beta 5th pct>0, CONTRADICT iff 95th<0, else NULL.
Sim benchmark: same stats per simulated path (s_paths.npz truncated);
  real HE vs sim 95% band -> AGREE/DISAGREE.
AR2022 (#205) not included; INVALID SECOP cells excluded (Q19a). No controls.
"""
import glob, json, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "no_controls"))
import run as v1  # noqa: E402  (no_controls/run.py)
import importlib.util
_sp = importlib.util.spec_from_file_location("v3", HERE.parent / "redesign_v3" / "run.py")
v3 = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(v3)

ZC, L = v1.ZC, v1.L
rng = np.random.default_rng(20261213)


def z_fixed(z, S, kink):
    k = np.asarray(kink)[..., None]
    if z == "firm_profit":
        x = np.clip(S / k, 0, 1); return S * x - 0.5 * k * x ** 2
    return np.maximum(1.0, 1.0 - v3.B_SLOPE * k + v3.B_SLOPE * S)


def win_stats(z, s, kink):
    """s (...,T) -> JG, RV, VS each (...,T-L)."""
    T = s.shape[-1]
    idx = np.arange(T - L)[:, None] + np.arange(L + 1)[None, :]
    Sw = s[..., idx]                                   # (...,W,L+1)
    Zw = z_fixed(z, Sw, np.asarray(kink)[..., None])
    zm = z_fixed(z, Sw.mean(-1), kink)
    jg = Zw.mean(-1) - zm
    _, rv = v1.windows(s, s)
    return jg, rv, Sw.var(-1)


def ols(y, x):
    """row-wise slope and R^2; works on 1D or 2D (rows=paths)."""
    x = np.atleast_2d(x); y = np.atleast_2d(y)
    xc = x - x.mean(-1, keepdims=True); yc = y - y.mean(-1, keepdims=True)
    sxx = (xc**2).sum(-1); syy = (yc**2).sum(-1); sxy = (xc*yc).sum(-1)
    with np.errstate(invalid="ignore", divide="ignore"):
        b = np.where(sxx > 0, sxy / sxx, np.nan)
        r2 = np.where((sxx > 0) & (syy > 0), sxy**2 / (sxx * syy), np.nan)
    return b, r2


def boot(jg, rv, B=2000):
    n = len(rv); nb = int(np.ceil(n / L))
    st = rng.integers(0, n - L + 1, (B, nb))
    ix = (st[:, :, None] + np.arange(L)).reshape(B, -1)[:, :n]
    b, r2 = ols(jg[ix], rv[ix])
    q = lambda a: [float(v) for v in np.nanquantile(a, [.05, .95])] if np.isfinite(a).any() else [None, None]
    return q(b), q(r2)


def main():
    rows = []
    for p in sorted(glob.glob(str(ZC / "*" / "*" / "j*" / "config.json"))):
        if "tasks_automation" in p:
            continue
        d = Path(p).parent; cfg = json.loads(Path(p).read_text())
        cell = f"{cfg['z']}/{cfg['u']}/{d.name}"
        s, common, err = v1.real_s(cfg)
        r = {"cell": cell, "n_months": len(common)}
        if err or (d / "REASON.json").exists():
            r.update(status="EXCLUDED", reason=err or "sim INVALID (Q19a SECOP)"); rows.append(r); continue
        _, kink = v3.z_path_anchored(cfg["z"], s)
        jg, rv, vs = win_stats(cfg["z"], s, kink)
        b, he = ols(jg, rv); _, he_vs = ols(jg, vs)
        bq, hq = boot(jg, rv)
        test = ("SUPPORT" if bq[0] is not None and bq[0] > 0 else
                "CONTRADICT" if bq[1] is not None and bq[1] < 0 else "NULL")
        S = np.load(d / "s_paths.npz")["s"][:, :len(common)]
        S = S[np.all(S > 0, axis=1)]
        _, kS = v3.z_path_anchored(cfg["z"], S)
        jgS, rvS, vsS = win_stats(cfg["z"], S, kS)
        bS, heS = ols(jgS, rvS); _, heVS = ols(jgS, vsS)
        f = np.isfinite(heS); lo, hi = np.quantile(heS[f], [.025, .975])
        r.update(status="OK", kink_real=float(kink),
                 share_jg_pos=float(np.mean(jg > 1e-12)), jg_mean=float(jg.mean()),
                 beta=float(b[0]), beta_boot_5_95=bq, test_H1_beta_pos=test,
                 HE_rv=float(he[0]), HE_rv_boot_5_95=hq, HE_levelvar=float(he_vs[0]),
                 sim_beta_pos_share=float(np.nanmean(bS > 0)),
                 sim_HE_rv_med=float(np.nanmedian(heS)), sim_HE_rv_95=[float(lo), float(hi)],
                 sim_HE_levelvar_med=float(np.nanmedian(heVS)),
                 verdict_sim=("AGREE" if lo <= he[0] <= hi else "DISAGREE"), n_sim=int(f.sum()))
        rows.append(r)
    ok = [r for r in rows if r["status"] == "OK"]
    summ = {t: sum(r["test_H1_beta_pos"] == t for r in ok) for t in ("SUPPORT", "NULL", "CONTRADICT")}
    summ["sim_AGREE"] = sum(r["verdict_sim"] == "AGREE" for r in ok); summ["n_ok"] = len(ok)
    (HERE / "results.json").write_text(json.dumps(
        {"experiment": "jensen_gap_v4 — JG_w ~ RV_w hedge test, path-anchored kinks, no controls",
         "window_increments": L, "summary": summ, "cells": rows}, indent=1))
    hdr = ("| cell | mo | P(JG>0) | beta [5,95] | H1 beta>0 | HE_RV [5,95] | HE_levelvar | sim HE_RV med [95] | sim P(beta>0) | sim HE_levelvar | vs sim |\n"
           "|---|---|---|---|---|---|---|---|---|---|---|\n")
    ls = []
    for r in rows:
        if r["status"] != "OK":
            ls.append(f"| {r['cell']} | {r['n_months']} | — | — | EXCL | — | — | — | — | — | — |"); continue
        bq, hq = r["beta_boot_5_95"], r["HE_rv_boot_5_95"]
        ls.append(f"| {r['cell']} | {r['n_months']} | {r['share_jg_pos']:.2f} | {r['beta']:+.3g} [{bq[0]:+.2g},{bq[1]:+.2g}] | "
                  f"{r['test_H1_beta_pos']} | {r['HE_rv']:.2f} [{hq[0]:.2f},{hq[1]:.2f}] | {r['HE_levelvar']:.2f} | "
                  f"{r['sim_HE_rv_med']:.2f} [{r['sim_HE_rv_95'][0]:.2f},{r['sim_HE_rv_95'][1]:.2f}] | "
                  f"{r['sim_beta_pos_share']:.2f} | {r['sim_HE_levelvar_med']:.2f} | {r['verdict_sim']} |")
    txt = f"Summary: {summ}\n\n" + hdr + "\n".join(ls) + "\n"
    (HERE / "table.md").write_text(txt); print(txt)


if __name__ == "__main__":
    main()
