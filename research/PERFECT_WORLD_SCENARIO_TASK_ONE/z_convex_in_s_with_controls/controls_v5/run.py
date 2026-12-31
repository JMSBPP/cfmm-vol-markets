"""
controls_v5/run.py — jensen_gap_v4 hedge test WITH controls, firm cells (user (a), 2026-12).

Same windows / path-anchored kinks / JG_w, RV_w as jensen_gap_v4. Per control set X_w,
Frisch–Waugh partial regression of JG_w on RV_w given [1, X_w]:
    beta_p  = partial slope              (H1 beta_p > 0; block bootstrap L=12 B=2000, 5/95)
    HE_p    = partial R^2 of RV           (share of JG left after X that the RV claim covers)
    dR2     = R^2([X,RV]) - R^2([X])      (hedge effectiveness added by the claim on top of X)
Control sets (one sub-result each, same trimmed sample w >= L for every spec):
    none       — v4 baseline re-estimated on the trimmed sample
    v_t        — vol-state proxy: lagged RV of s over the preceding 12 increments
                 (latent Heston v is unobservable in data; same proxy used in sim)
    a_level    — mean_w log(a_t/a_0)
    j_level    — mean_w log(j_t/j_0)
    all_joint  — [v_t, a_level, j_level]
Sim: (j, a, vj, va) re-simulated with the run's own kernel call (seed 42+run_id); gate =
re-simulated s equals stored s_paths.npz (rel. err < 1e-9) else STOP. Extra sim-only
diagnostic: v_true = window-mean [vj, va] instead of the lagged-RV proxy.
Worker cells, SECOP (Q19a), AR2022 (#205) not included. Constants not used (path-anchored).
"""
import glob, json, sys, importlib.util
from pathlib import Path
import numpy as np, pandas as pd

HERE = Path(__file__).resolve().parent
def _load(name, path):
    sp = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
v1 = _load("v1", HERE.parent / "no_controls" / "run.py")
v3 = _load("v3", HERE.parent / "redesign_v3" / "run.py")
v4 = _load("v4", HERE.parent / "jensen_gap_v4" / "run.py")
from pipeline import _j_side, _a_side, rho_ja_for  # noqa: E402  (path set by v1)
import kernel, mrs, calibrate as cal  # noqa: E402

ZC, L = v1.ZC, v1.L
rng = np.random.default_rng(20261214)
SPECS = ["none", "v_t", "a_level", "j_level", "all_joint"]


def real_ja(cfg):
    _, _, jr, jp = _j_side(cfg); _, _, ar, ap = _a_side(cfg)
    js = pd.Series(jr, index=pd.PeriodIndex(jp, freq="M"))
    as_ = pd.Series(ar, index=pd.PeriodIndex(ap, freq="M"))
    c = js.index.intersection(as_.index)
    jv, av = js.reindex(c).values, as_.reindex(c).values
    return jv / jv[0], av / av[0], c


def s_of(cfg, j, a):
    s = mrs.ces_s(j, a, rho=cal.RHO_CES) if cfg["u"] == "ces" else mrs.cd_s(j, a)
    return s / s[..., [0]] if s.ndim > 1 else s / s[0]


def resim(cfg):
    """exact replica of pipeline.run_one's kernel call."""
    pj, _, jr, jp = _j_side(cfg); pa, pa_prov, ar, ap = _a_side(cfg)
    n = pa_prov.get("n_observed_months", len(ar)); ar, ap = ar[:n], ap[:n]
    rho, _ = rho_ja_for(cfg, jr, jp, ar, ap)
    import certs
    rid = certs.run_id(cfg["z_idx"], cfg["u_idx"], cfg["j_idx"], cfg["a_idx"])
    return kernel.simulate_pair(pj, pa, rho_ja=rho, rho_lev=cal.RHO_LEV, seed=42 + rid)


def win_mean(x):
    T = x.shape[-1]; idx = np.arange(T - L)[:, None] + np.arange(L + 1)[None, :]
    return x[..., idx].mean(-1)


def controls(s, j, a, v=None):
    """-> dict spec -> (..., n, k) on trimmed windows w>=L; plus JG/RV trimmed later."""
    _, rv = v1.windows(s, s)
    lag = rv[..., :-L]                                  # RV of windows w-L, for w>=L
    al = win_mean(np.log(a))[..., L:]; jl = win_mean(np.log(j))[..., L:]
    C = {"none": None, "v_t": lag[..., None], "a_level": al[..., None],
         "j_level": jl[..., None], "all_joint": np.stack([lag, al, jl], -1)}
    if v is not None:
        C["v_true_sim"] = np.stack([win_mean(v[0])[..., L:], win_mean(v[1])[..., L:]], -1)
    return C


def _resid(y, M):
    MtM = np.einsum("...nk,...nl->...kl", M, M) + 1e-12 * np.eye(M.shape[-1])
    coef = np.linalg.solve(MtM, np.einsum("...nk,...n->...k", M, y)[..., None])[..., 0]
    return y - np.einsum("...nk,...k->...n", M, coef)


def partial(y, x, C):
    """batched FWL. y,x (...,n); C (...,n,k) or None -> beta_p, HE_p, dR2."""
    one = np.ones(y.shape + (1,))
    M = one if C is None else np.concatenate([one, (C - C.mean(-2, keepdims=True)) /
                                              (C.std(-2, keepdims=True) + 1e-300)], -1)
    ry, rx = _resid(y, M), _resid(x, M)
    sxx, syy, sxy = (rx**2).sum(-1), (ry**2).sum(-1), (rx*ry).sum(-1)
    tss = ((y - y.mean(-1, keepdims=True))**2).sum(-1)
    with np.errstate(invalid="ignore", divide="ignore"):
        b = np.where(sxx > 1e-300, sxy / sxx, np.nan)
        hp = np.where((sxx > 1e-300) & (syy > 1e-300), sxy**2 / (sxx*syy), np.nan)
        dr2 = np.where(tss > 0, (sxy**2 / sxx) / tss, np.nan)
    return b, hp, dr2


def boot_idx(n, B=2000):
    nb = int(np.ceil(n / L)); st = rng.integers(0, n - L + 1, (B, nb))
    return (st[:, :, None] + np.arange(L)).reshape(B, -1)[:, :n]


def q(a):
    a = a[np.isfinite(a)]
    return [float(v) for v in np.quantile(a, [.05, .95])] if a.size else [None, None]


def main():
    rows = []
    for p in sorted(glob.glob(str(ZC / "firm_profit" / "*" / "j*" / "config.json"))):
        if "tasks_automation" in p:
            continue
        d = Path(p).parent; cfg = json.loads(Path(p).read_text())
        cell = f"{cfg['z']}/{cfg['u']}/{d.name}"
        if (d / "REASON.json").exists():
            rows.append({"cell": cell, "status": "EXCLUDED", "reason": "sim INVALID (Q19a SECOP)"}); continue
        j, a, common = real_ja(cfg); T = len(common)
        s = s_of(cfg, j, a)
        assert np.allclose(s, v1.real_s(cfg)[0]), "real s mismatch vs v1"
        _, kink = v3.z_path_anchored(cfg["z"], s)
        jg, rv, _ = v4.win_stats(cfg["z"], s, kink); jg, rv = jg[L:], rv[L:]
        Cr = controls(s, j, a)
        sim = resim(cfg)
        Sst = np.load(d / "s_paths.npz")["s"]
        Ss = s_of(cfg, sim["j"], sim["a"])
        err = float(np.max(np.abs(Ss - Sst) / np.abs(Sst).clip(1e-300)))
        if not err < 1e-9:
            raise SystemExit(f"STOP: re-simulated s != stored s_paths for {cell} (rel err {err:.2e})")
        keep = np.all(Ss[:, :T] > 0, axis=1)
        Ss = Ss[keep, :T]; js, as_ = sim["j"][keep, :T] / sim["j"][keep, :1], sim["a"][keep, :T] / sim["a"][keep, :1]
        vv = (sim["vj"][keep, :T], sim["va"][keep, :T])
        _, kS = v3.z_path_anchored(cfg["z"], Ss)
        jgS, rvS, _ = v4.win_stats(cfg["z"], Ss, kS); jgS, rvS = jgS[:, L:], rvS[:, L:]
        Cs = controls(Ss, js, as_, vv)
        ix = boot_idx(len(rv))
        r = {"cell": cell, "status": "OK", "n_months": T, "n_windows_trimmed": len(rv),
             "sim_resim_rel_err": err, "n_sim": int(keep.sum()), "specs": {}}
        for sp in SPECS + ["v_true_sim"]:
            if sp == "v_true_sim":
                bS, hS, dS = partial(jgS, rvS, Cs[sp])
                r["specs"][sp] = {"sim_beta_pos_share": float(np.nanmean(bS > 0)),
                                  "sim_HE_p_med": float(np.nanmedian(hS))}
                continue
            C = Cr[sp]
            b, hp, dr2 = (float(x) for x in partial(jg, rv, C))
            bb, hb, _ = partial(jg[ix], rv[ix], None if C is None else C[ix])
            bq, hq = q(bb), q(hb)
            test = ("SUPPORT" if bq[0] is not None and bq[0] > 0 else
                    "CONTRADICT" if bq[1] is not None and bq[1] < 0 else "NULL")
            bS, hS, dS = partial(jgS, rvS, Cs[sp])
            f = np.isfinite(hS); lo, hi = np.quantile(hS[f], [.025, .975])
            r["specs"][sp] = {"beta_p": b, "beta_p_boot_5_95": bq, "test_H1": test,
                              "HE_p": hp, "HE_p_boot_5_95": hq, "dR2": dr2,
                              "sim_beta_pos_share": float(np.nanmean(bS > 0)),
                              "sim_HE_p_med": float(np.nanmedian(hS)), "sim_HE_p_95": [float(lo), float(hi)],
                              "sim_dR2_med": float(np.nanmedian(dS)),
                              "verdict_sim": "AGREE" if lo <= hp <= hi else "DISAGREE"}
        rows.append(r)
    ok = [r for r in rows if r["status"] == "OK"]
    summ = {sp: {t: sum(r["specs"][sp]["test_H1"] == t for r in ok) for t in ("SUPPORT", "NULL", "CONTRADICT")}
            | {"sim_AGREE": sum(r["specs"][sp]["verdict_sim"] == "AGREE" for r in ok)} for sp in SPECS}
    (HERE / "results.json").write_text(json.dumps(
        {"experiment": "controls_v5 — jensen_gap_v4 with controls (FWL partial), firm cells",
         "window_increments": L, "trim": "windows w>=L (lagged-RV control)", "summary": summ,
         "cells": rows}, indent=1))
    out = ["Summary (per control set): " + json.dumps(summ), ""]
    for sp in SPECS:
        out += [f"### {sp}", "",
                "| cell | beta_p [5,95] | H1 | HE_p [5,95] | dR2 | sim HE_p med [95] | sim P(beta>0) | sim P(beta>0) v_true | vs sim |",
                "|---|---|---|---|---|---|---|---|---|"]
        for r in rows:
            if r["status"] != "OK":
                out.append(f"| {r['cell']} | — | EXCL | — | — | — | — | — | — |"); continue
            x = r["specs"][sp]; bq, hq = x["beta_p_boot_5_95"], x["HE_p_boot_5_95"]
            out.append(f"| {r['cell'].split('/',1)[1]} | {x['beta_p']:+.3g} [{bq[0]:+.2g},{bq[1]:+.2g}] | {x['test_H1']} | "
                       f"{x['HE_p']:.2f} [{hq[0]:.2f},{hq[1]:.2f}] | {x['dR2']:.2f} | "
                       f"{x['sim_HE_p_med']:.2f} [{x['sim_HE_p_95'][0]:.2f},{x['sim_HE_p_95'][1]:.2f}] | "
                       f"{x['sim_beta_pos_share']:.2f} | {r['specs']['v_true_sim']['sim_beta_pos_share']:.2f} | {x['verdict_sim']} |")
        out.append("")
    txt = "\n".join(out); (HERE / "table.md").write_text(txt); print(txt)


if __name__ == "__main__":
    main()
