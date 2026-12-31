"""
controls_v6/innovations/run.py — STEP 1 (fix the test): innovations / pre-whitening.
PROVISIONAL; real path = one aggregate Colombian path; 8 VALID firm cells.

JG_w, RV_w, VS_w as jensen_gap_v4 (rolling L=12, path-anchored kink). Each series is
replaced by its AR(p) residual, p in 0..3 chosen by BIC per series (common sample
w >= 3), then  eJG ~ eRV  (Davis–Willen 2000; Lamont 2001; LITERATURE C2).
Specs:
  levels_same_sample   JG ~ RV on the residual sample (w >= 3), for comparison
  innov_none           eJG ~ eRV
  innov_v5_all_joint   eJG ~ eRV | [rv_lag, a_level, j_level] (v5 controls, w >= 12)
Mechanical check: R^2(JG ~ VS) (v4 "HE_levelvar" ~ 1) vs R^2(eJG ~ eVS).
Sim: the identical AR(p)-BIC filter is applied path by path to the re-simulated paths.
Inference: block bootstrap L=12, B=2000 (residuals of overlapping windows stay MA(11)).
"""
import importlib.util, json
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
_sp = importlib.util.spec_from_file_location("c6", HERE.parent / "common.py")
c6 = importlib.util.module_from_spec(_sp); _sp.loader.exec_module(c6)
L, PMAX = c6.L12, 3
rng = np.random.default_rng(20261215)
SPECS = ["levels_same_sample", "innov_none", "innov_v5_all_joint"]


def r2(y, x):
    return v4ols(y, x)[1]


def v4ols(y, x):
    b, r = c6.v4.ols(y, x)
    return b, r


def main():
    cells, exc = c6.load_cells()
    rows = list(exc)
    for c in cells:
        c6.self_check(c)
        z = c["cfg"]["z"]; st = c6.starts_for(c["T"], L)
        jg, rv, vs = c6.win(z, c["s"], c["kink"], L, st)
        jgS, rvS, vsS = c6.win(z, c["Ss"], c["kS"], L, st)
        ejg, pj = c6.ar_bic_resid(jg, PMAX); erv, pr = c6.ar_bic_resid(rv, PMAX); evs, pv = c6.ar_bic_resid(vs, PMAX)
        ejgS, pjS = c6.ar_bic_resid(jgS, PMAX); ervS, _ = c6.ar_bic_resid(rvS, PMAX); evsS, _ = c6.ar_bic_resid(vsS, PMAX)
        r = {"cell": c["cell"], "status": "OK", "n_months": c["T"], "sim_resim_rel_err": c["resim_rel_err"],
             "n_sim": c["n_sim"], "ar_p_real": {"JG": int(pj), "RV": int(pr), "VS": int(pv)},
             "ar_p_sim_JG_share": {str(p): float(np.mean(pjS == p)) for p in range(PMAX + 1)}, "specs": {}}
        r["specs"]["levels_same_sample"] = c6.estimate(rng, jg[PMAX:], rv[PMAX:], None,
                                                       jgS[:, PMAX:], rvS[:, PMAX:], None)
        r["specs"]["innov_none"] = c6.estimate(rng, ejg, erv, None, ejgS, ervS, None)
        # v5 all_joint controls live on windows w >= L; residual r <-> window r + PMAX
        Cr = c6.v5.controls(c["s"], c["j"], c["a"])["all_joint"]
        Cs = c6.v5.controls(c["Ss"], c["Sj"], c["Sa"])["all_joint"]
        cut = L - PMAX
        r["specs"]["innov_v5_all_joint"] = c6.estimate(rng, ejg[cut:], erv[cut:], Cr,
                                                       ejgS[:, cut:], ervS[:, cut:], Cs)
        # mechanical level-variance link
        _, h_lv = v4ols(jg, vs); _, h_lvS = v4ols(jgS, vsS)
        _, h_ilv = v4ols(ejg, evs); _, h_ilvS = v4ols(ejgS, evsS)
        _, h_rv = v4ols(jg, rv); _, h_irv = v4ols(ejg, erv)
        r["mechanical"] = {"R2_JG_VS_levels": float(h_lv[0]), "R2_JG_VS_innov": float(h_ilv[0]),
                           "sim_R2_JG_VS_levels_med": float(np.nanmedian(h_lvS)),
                           "sim_R2_JG_VS_innov_med": float(np.nanmedian(h_ilvS)),
                           "R2_JG_RV_levels": float(h_rv[0]), "R2_JG_RV_innov": float(h_irv[0])}
        rows.append(r)
    summ = {sp: c6.ok_cells_summary(rows, sp) for sp in SPECS}
    c6.write(HERE, {"experiment": "controls_v6/innovations — AR(p<=3,BIC) residuals of JG, RV (STEP 1)",
                    "window_increments": L, "pmax": PMAX, "seed": 20261215, "summary": summ, "cells": rows},
             render(rows, summ))


def render(rows, summ):
    out = ["# controls_v6/innovations — table (PROVISIONAL)", "", "Summary: " + json.dumps(summ), ""]
    for sp in SPECS:
        out += [f"### {sp}", "", c6.spec_table(rows, sp), ""]
    out += ["### mechanical level-variance link: R^2(JG ~ VS) levels vs innovations", "",
            "| cell | AR p (JG,RV,VS) | R2 JG~VS levels | R2 JG~VS innov | sim med levels | sim med innov | R2 JG~RV levels | R2 JG~RV innov |",
            "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        if r.get("status") != "OK":
            continue
        m, p = r["mechanical"], r["ar_p_real"]
        out.append(f"| {r['cell']} | {p['JG']},{p['RV']},{p['VS']} | {m['R2_JG_VS_levels']:.2f} | {m['R2_JG_VS_innov']:.2f} | "
                   f"{m['sim_R2_JG_VS_levels_med']:.2f} | {m['sim_R2_JG_VS_innov_med']:.2f} | "
                   f"{m['R2_JG_RV_levels']:.2f} | {m['R2_JG_RV_innov']:.2f} |")
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    main()
