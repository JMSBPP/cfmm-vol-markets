"""
redesign_v3/run.py — real data, no controls, redesigned convexity test
(user 2026-12: option (b) "redesign before controls", after no_controls_v2
found convexity excess <= 0 and worker kink unreached on real paths).

Change 1 — path-anchored kinks.  Pooled-sim constants put the worker kink at
  s*~1 = the s/s0 start point, which trending real paths leave within months
  (wage x AEI never reaches it -> DEGENERATE).  Here every path (real AND each
  simulated path) gets its kink from ITS OWN distribution, same rule as the
  pilot pool:  worker s* = median(s_path),  firm c = p95(s_path).
  => the kink is always inside the path's range (~50% / ~95% of months on the
  curved branch), so the test can see convexity if it exists.  Same rule on
  both sides keeps the real-vs-sim comparison like-for-like.

Change 2 — test convexity directly.  Primary statistic is the convexity
  excess  dRho = rho(Var_w Z, RV_w) - rho(Var_w s, RV_w)  (Z := s baseline
  removes the mechanical level/vol identity).  Hypothesis H1: dRho > 0.
  One-sided block bootstrap (L=12 blocks, B=2000): SUPPORT iff 5th pct > 0;
  CONTRADICT iff 95th pct < 0; else NULL.  Sim: share of paths with dRho>0
  and real dRho vs sim 95% band (AGREE/DISAGREE).
AR2022 (#205) not included; INVALID SECOP cells excluded (Q19a).
"""
import glob, json, sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "no_controls"))
import run as v1  # noqa: E402

ZC, L, B_SLOPE = v1.ZC, v1.L, 0.8
rng = np.random.default_rng(20261212)


def z_path_anchored(z, S):
    """S (...,T). Kink per path from its own distribution."""
    if z == "firm_profit":
        c = np.quantile(S, .95, axis=-1, keepdims=True)
        x = np.clip(S / c, 0, 1)
        return S * x - 0.5 * c * x ** 2, c[..., 0]
    s_star = np.median(S, axis=-1, keepdims=True)
    return np.maximum(1.0, 1.0 - B_SLOPE * s_star + B_SLOPE * S), s_star[..., 0]


def boot_q(vz, vs, rv, B=2000):
    n = len(rv); nb = int(np.ceil(n / L)); out = []
    for _ in range(B):
        st = rng.integers(0, n - L + 1, nb)
        ix = (st[:, None] + np.arange(L)[None, :]).ravel()[:n]
        out.append(v1.corr(vz[ix], rv[ix]) - v1.corr(vs[ix], rv[ix]))
    out = np.array(out); out = out[np.isfinite(out)]
    return [float(q) for q in np.quantile(out, [.05, .95])] if len(out) else [None, None]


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
        zr, kink = z_path_anchored(cfg["z"], s)
        vz, rv = v1.windows(s, zr); vs, _ = v1.windows(s, s)
        drho = v1.corr(vz, rv) - v1.corr(vs, rv)
        q = boot_q(vz, vs, rv)
        test = ("SUPPORT" if q[0] is not None and q[0] > 0 else
                "CONTRADICT" if q[1] is not None and q[1] < 0 else "NULL")
        S = np.load(d / "s_paths.npz")["s"][:, :len(common)]
        zS, _ = z_path_anchored(cfg["z"], S)
        vzS, rvS = v1.windows(S, zS); vsS, _ = v1.windows(S, S)
        dS = v1.rowcorr(vzS, rvS) - v1.rowcorr(vsS, rvS); dS = dS[np.isfinite(dS)]
        lo, hi = np.quantile(dS, [.025, .975])
        curved = float(np.mean(s < kink)) if cfg["z"] == "firm_profit" else float(np.mean(s > kink))
        r.update(status="OK", kink_real=float(kink), frac_months_curved=curved,
                 rho_real=v1.corr(vz, rv), rho_real_linear=v1.corr(vs, rv), drho_real=drho,
                 drho_boot_5_95=q, test_H1_drho_pos=test,
                 sim_drho_med=float(np.median(dS)), sim_drho_95=[float(lo), float(hi)],
                 sim_share_drho_pos=float(np.mean(dS > 0)), n_sim_finite=int(dS.size),
                 verdict_sim=("AGREE" if lo <= drho <= hi else "DISAGREE"))
        rows.append(r)
    ok = [r for r in rows if r["status"] == "OK"]
    summ = {t: sum(r["test_H1_drho_pos"] == t for r in ok) for t in ("SUPPORT", "NULL", "CONTRADICT")}
    summ["sim_AGREE"] = sum(r["verdict_sim"] == "AGREE" for r in ok); summ["n_ok"] = len(ok)
    (HERE / "results.json").write_text(json.dumps(
        {"experiment": "redesign_v3 — path-anchored kinks + direct dRho>0 test", "window_increments": L,
         "kink_rule": "firm c=p95(own path), worker s*=median(own path), b=0.8",
         "summary": summ, "cells": rows}, indent=1))
    hdr = ("| cell | mo | kink | curved frac | dRho real [5,95] | H1 dRho>0 | sim dRho med [95] | sim P(dRho>0) | vs sim |\n"
           "|---|---|---|---|---|---|---|---|---|\n")
    ls = []
    for r in rows:
        if r["status"] != "OK":
            ls.append(f"| {r['cell']} | {r['n_months']} | — | — | — | EXCL | — | — | — |"); continue
        q = r["drho_boot_5_95"]
        ls.append(f"| {r['cell']} | {r['n_months']} | {r['kink_real']:.3f} | {r['frac_months_curved']:.2f} | "
                  f"{r['drho_real']:+.3f} [{q[0]:+.2f},{q[1]:+.2f}] | {r['test_H1_drho_pos']} | "
                  f"{r['sim_drho_med']:+.3f} [{r['sim_drho_95'][0]:+.2f},{r['sim_drho_95'][1]:+.2f}] | "
                  f"{r['sim_share_drho_pos']:.2f} | {r['verdict_sim']} |")
    txt = f"Summary: {summ}\n\n" + hdr + "\n".join(ls) + "\n"
    (HERE / "table.md").write_text(txt); print(txt)


if __name__ == "__main__":
    main()
