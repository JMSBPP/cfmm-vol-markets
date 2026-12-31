"""Validation suite for the AR(2022) task-economy solver + numeric MRS.

Run BEFORE any experiment runs (contract: solver + calibration validated and
documented first).  Checks:

  V1  root-find convergence: bracketed bisection residual over a wide (j,a)
      grid covering (and extending beyond) the simulated support.
  V2  CES closed-form reduction: lam=0 (no comparative advantage) collapses
      the task economy to a two-block CES equilibrium; sigma=0.5 has a
      closed form (quadratic in sqrt(W)).  Numeric U must match it.
  V3  Cobb-Douglas limit: lam=0, sigma=1 closed form W=m/L, U=1/(cK^b W^m).
  V4  no-automation limit: a->0 => U(j,0)=j exactly (pure-labor economy).
  V5  monotonicity / economic consistency: U_j>0, W_j<0, displacement
      (labor share falling in a at nu=0), s>0 (U_a>0) over the support grid.
  V6  FD-MRS step convergence: s(h) vs s(h/2) Richardson agreement; and in
      the lam=0 limit numeric-pipeline MRS vs closed-form-limit MRS.

Writes validation.json + validation.md next to this file.
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone

import numpy as np

import model as M

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    results = {}
    ok_all = True

    # support grid: j in [0.2, 3] (labor-supply index), a in [0.01, 0.97]
    jg = np.linspace(0.2, 3.0, 61)
    ag = np.linspace(0.01, 0.97, 61)
    J, A = np.meshgrid(jg, ag, indexing="ij")

    # V1 convergence
    u, d, res = M.solve_wage(J, A)
    v1 = {"max_residual": float(res.max()), "mean_residual": float(res.mean()),
          "n_points": int(J.size), "iters": M._BISECT_ITERS,
          "bracket_lnW": [M._U_LO, M._U_HI]}
    v1["pass"] = bool(res.max() < 1e-8)
    results["V1_rootfind_convergence"] = v1
    ok_all &= v1["pass"]

    # V2 CES closed-form reduction (lam=0, sigma=0.5).
    # The two-block CES closed form applies where capital is cost-effective
    # (W > cK = R/gamma0); outside that region the lam=0 economy has an
    # indifference flat / pure-labor corner, so the check grid is restricted
    # to j <= 0.9, a <= 0.5 (there m/cK >= 1 > j, guaranteeing W_cf > cK).
    J2, A2 = np.meshgrid(np.linspace(0.2, 0.9, 41), np.linspace(0.01, 0.5, 41),
                         indexing="ij")
    kw0 = dict(lam=0.0, sigma=0.5)
    unum = M.output(J2, A2, **kw0)
    ucf = M.ces_limit_output(J2, A2, sigma=0.5)
    wnum = M.wage(J2, A2, **kw0)
    rel = np.abs(unum - ucf) / np.maximum(np.abs(ucf), 1e-12)
    v2 = {"max_rel_err": float(rel.max()), "mean_rel_err": float(rel.mean()),
          "min_W_over_cK": float((wnum / (M.RENTAL / M.GAMMA0)).min())}
    v2["pass"] = bool(rel.max() < 1e-7 and v2["min_W_over_cK"] > 1.0)
    results["V2_CES_closed_form_limit"] = v2
    ok_all &= v2["pass"]

    # V3 CD limit (lam=0, sigma=1), same cost-effectiveness region
    kw1 = dict(lam=0.0, sigma=1.0)
    unum1 = M.output(J2, A2, **kw1)
    ucf1 = M.ces_limit_output(J2, A2, sigma=1.0)
    rel1 = np.abs(unum1 - ucf1) / np.maximum(np.abs(ucf1), 1e-12)
    v3 = {"max_rel_err": float(rel1.max()), "mean_rel_err": float(rel1.mean())}
    v3["pass"] = bool(rel1.max() < 1e-7)
    results["V3_CD_closed_form_limit"] = v3
    ok_all &= v3["pass"]

    # V4 no-automation limit U(j,0)=j
    jv = np.linspace(0.2, 3.0, 200)
    u0 = M.output(jv, np.full_like(jv, 1e-9))   # a~0 (clip floor 1e-3 applies)
    # at the clip floor a=1e-3 the economy is essentially pure labor; use the
    # exact structural limit by phi=0 instead (no automatable tasks at all)
    u0_exact = M.output(jv, np.full_like(jv, 0.5), phi=0.0)
    rel4 = np.abs(u0_exact - jv) / jv
    v4 = {"max_rel_err_exact_phi0": float(rel4.max()),
          "max_abs_err_a_at_clip_floor": float(np.abs(u0 - jv).max())}
    v4["pass"] = bool(rel4.max() < 1e-9)
    results["V4_no_automation_limit"] = v4
    ok_all &= v4["pass"]

    # V5 monotonicity / consistency on the support box (automation regime)
    J, A = np.meshgrid(np.linspace(*M.SUPPORT_J, 81),
                       np.linspace(*M.SUPPORT_A, 81), indexing="ij")
    eps_j, eps_a = 1e-4, 1e-4
    uj = (M.output(J * (1 + eps_j), A) - M.output(J * (1 - eps_j), A)) / (2 * eps_j * J)
    ua = (M.output(J, A * (1 + eps_a)) - M.output(J, A * (1 - eps_a))) / (2 * eps_a * A)
    wj = (M.wage(J * (1 + eps_j), A) - M.wage(J * (1 - eps_j), A)) / (2 * eps_j * J)
    ls = M.labor_share(J, A, nu=0.0)
    ls_a = (M.labor_share(J, A * (1 + eps_a), nu=0.0)
            - M.labor_share(J, A * (1 - eps_a), nu=0.0)) / (2 * eps_a * A)
    s = M.mrs(J, A)
    _u, _d, _r = M.solve_wage(J, A)
    binding_frac = float((_d >= M.PHI * A - 1e-9).mean())
    v5 = {"min_U_j": float(uj.min()), "max_W_j": float(wj.max()),
          "min_U_a": float(ua.min()),
          "max_dLaborShare_da_nu0": float(ls_a.max()),
          "min_s": float(s.min()), "max_s": float(s.max()),
          "median_s": float(np.median(s)), "p95_s": float(np.percentile(s, 95)),
          "labor_share_range_nu0": [float(ls.min()), float(ls.max())],
          "binding_fraction": binding_frac,
          "support_box": {"j": list(M.SUPPORT_J), "a": list(M.SUPPORT_A)}}
    v5["pass"] = bool(uj.min() > 0 and wj.max() < 0 and ua.min() > 0
                      and ls_a.max() < 0 and s.min() > 0
                      and np.isfinite(s).all() and ls.max() <= 1.0 + 1e-9
                      and binding_frac == 1.0)
    results["V5_monotonicity_consistency"] = v5
    ok_all &= v5["pass"]

    # V6 FD step convergence + limit-pipeline MRS cross-check (CES region)
    s_h = M.mrs(J, A, hj_rel=1e-4, ha_rel=1e-4)
    s_h2 = M.mrs(J, A, hj_rel=5e-5, ha_rel=5e-5)
    rich = np.abs(s_h - s_h2) / np.maximum(np.abs(s_h2), 1e-12)
    s_num_lim = M.mrs(J2, A2, **kw0)
    s_cf_lim = M.ces_limit_mrs(J2, A2, sigma=0.5)
    relm = np.abs(s_num_lim - s_cf_lim) / np.maximum(np.abs(s_cf_lim), 1e-12)
    v6 = {"max_rel_richardson": float(rich.max()),
          "max_rel_err_mrs_vs_limit_closedform": float(relm.max())}
    v6["pass"] = bool(rich.max() < 1e-5 and relm.max() < 1e-5)
    results["V6_FD_MRS_convergence"] = v6
    ok_all &= v6["pass"]

    out = {"date": datetime.now(timezone.utc).isoformat(),
           "model": "AR(2022) tasks_automation_reinstatement",
           "baseline_params": {k: getattr(M, k) for k in
                               ("SIGMA", "LAMBDA", "GAMMA0", "RENTAL", "PHI", "NU")},
           "support_grid": {"j": [0.2, 3.0], "a": [0.01, 0.97], "n": 61},
           "checks": results, "ALL_PASS": bool(ok_all)}
    with open(os.path.join(HERE, "validation.json"), "w") as f:
        json.dump(out, f, indent=2)

    lines = ["# Solver validation — AR(2022) tasks_automation_reinstatement",
             "", f"Date: {out['date']}", "",
             "Baseline params: " + json.dumps(out["baseline_params"]), "",
             "| check | key numbers | pass |", "|---|---|---|"]
    for k, v in results.items():
        nums = {kk: vv for kk, vv in v.items() if kk != "pass"}
        lines.append(f"| {k} | `{json.dumps(nums)}` | {'✅' if v['pass'] else '❌'} |")
    lines += ["", f"**ALL_PASS = {ok_all}**", "",
              "V2/V3 are the 'reduces to CES closed form in the appropriate limit'",
              "checks: λ→0 (no comparative advantage) collapses the task economy to a",
              "two-block CES equilibrium (σ=0.5 quadratic closed form; σ=1 CD).",
              "V6 cross-checks the numeric FD-MRS pipeline against the closed-form",
              "limit MRS.  No experiment runs before ALL_PASS."]
    with open(os.path.join(HERE, "validation.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print(json.dumps(out, indent=2))
    return 0 if ok_all else 1


if __name__ == "__main__":
    raise SystemExit(main())
