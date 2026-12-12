"""Runner: AR(2022) tasks_automation_reinstatement branch — 10 runs.

firm_profit  (Z = Pi): 2 j x 3 a = 6 runs   z2xu3xj{1,2}xa{1,2,3}
worker_income (Z = V): 2 j x 2 a = 4 runs   z1xu3xj{1,2}xa{1,2}

Pipeline per run:
  simulate correlated Heston (j,a) [kernel.py, N=1000, 121 levels t=0..120
  = W=120 monthly INCREMENTS (coordinator ruling 2026-12-10; LAWS
  window_len()=120 counts increments), dt=1/12]
  -> clip (j,a) into the validated automation-regime support box (fraction
     reported) -> s = numeric MRS per path per step [model.py]
  -> Z(s) with POOLED constants (fixed rule, identical for subagents A/B):
       Pi(s) = max_{x in [0,1]} { s*x - (c/2) x^2 },  c  = p95(pooled s)
       V(s)  = max{ 1, 1 + b*(s - s*) },              s* = median(pooled s),
       b = 0.8 fixed; kink lands at s* by construction.
     Pooling definition (coordinator ruling 2026-12-10): STOCHASTIC levels
     t=1..120 only (deterministic t=0 excluded), post-clip, simulated paths
     only, across that Z-level's runs (firm: 6, worker: 4).  FINAL pool =
     UNION over all 30 runs (A 20 + B 10), same t=1..120 convention.
     NORMALIZATION (user Q1 APPROVED 2026-12-10): per-run s_t/s_0 before
     pooling/Z/certs (re-levels B only; A's closed-form s_0=1 identity).
     Pool WINSORIZED at p99.5 for CONSTANTS + GRID CAP only (ruling 4);
     run artifacts keep unwinsorized normalized s.
  -> RV_i = sum over 120 increments (dln s_i)^2 ; VarZ_i = var_t Z(s_i)
  -> certificates (Bool, consumed by LAWS.bend checkers):
       convexity: 2nd DIVIDED differences >= -tol on a QUANTILE-SPACED grid
         (4001 pts at quantiles of pooled s; uniform-over-support REJECTED
         by coordinator 2026-12-10 — vacuous under fat-tailed union support);
         per-run min grid spacing within [p1,p99] reported in cert metadata
       Jensen: per-step mean_i Z(s_it) - Z(mean_i s_it) >= -tol (121 bools)
       RV dispersion: std(RV)/mean(RV) >= 10%  else INVALID + REASON.json
       run-id injectivity (all 10 ids unique); metadata present
  -> corr(VarZ, RV) across paths (Pearson + Spearman), SIMULATION-ONLY.
     Degenerate VarZ (e.g. V flat over the run's whole support) -> INVALID
     with REASON.json, never a nan headline.

Headline corr is computed over VALID runs only.  No real-data corr anywhere
(real data = calibration + validation envelope only; multipath real-data
strategy is gated per TASKS.md R3 Q3).
"""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone

import numpy as np
from scipy import stats

import calibrate as C
import kernel as K
import model as M

HERE = os.path.dirname(os.path.abspath(__file__))
Z_ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
BRANCH_DIRS = {
    "firm_profit": HERE,
    "worker_income": os.path.join(Z_ROOT, "worker_income",
                                  "tasks_automation_reinstatement"),
}
SESSION = "pr202-research-perfect-world"
AGENT = "subagent-B"
SEED_BASE = 20261210

RUNS = {
    "z2xu3xj1xa1": ("firm_profit", "firm_j1_real_product_wage", "firm_a1_K_ai_over_L"),
    "z2xu3xj1xa2": ("firm_profit", "firm_j1_real_product_wage", "firm_a2_K_ai_over_K_botz"),
    "z2xu3xj1xa3": ("firm_profit", "firm_j1_real_product_wage", "firm_a3_I_ai_over_I_anberd"),
    "z2xu3xj2xa1": ("firm_profit", "firm_j2_labour_share", "firm_a1_K_ai_over_L"),
    "z2xu3xj2xa2": ("firm_profit", "firm_j2_labour_share", "firm_a2_K_ai_over_K_botz"),
    "z2xu3xj2xa3": ("firm_profit", "firm_j2_labour_share", "firm_a3_I_ai_over_I_anberd"),
    "z1xu3xj1xa1": ("worker_income", "worker_j1_employment", "worker_a1_AEI_botz_proxy"),
    "z1xu3xj1xa2": ("worker_income", "worker_j1_employment", "worker_a2_I_ai_over_I_anberd"),
    "z1xu3xj2xa1": ("worker_income", "worker_j2_real_consumption_wage", "worker_a1_AEI_botz_proxy"),
    "z1xu3xj2xa2": ("worker_income", "worker_j2_real_consumption_wage", "worker_a2_I_ai_over_I_anberd"),
}
B_SWITCH = 0.8
# Grid numerics (cert fix 2026-12-10): near-duplicate quantile points amplify
# float64 rounding of Z into divided-difference noise ~ eps*|Z|/spacing.
# With tol = 1e-10*max(1,mean|Z|), spacings below ~1e-5 relative can push a
# mathematically-convex Z past -tol (observed: worker V at the winsorize-cap
# point mass, spacing 2.7e-7 -> d2 = -1.63e-10 < -1.04e-10).  Enforce a
# minimum RELATIVE spacing instead of loosening tol.
MIN_REL_SPACING = 1e-5


def z_profit(s, c):
    x = np.minimum(s / c, 1.0)
    return s * x - 0.5 * c * x * x


def z_worker(s, s_star, b=B_SWITCH):
    return np.maximum(1.0, 1.0 + b * (s - s_star))


def quantile_grid(sp, n=4001):
    """Quantile-spaced cert grid (coordinator ruling 2026-12-10).

    n points at quantiles of the pooled s distribution, endpoints extended
    1% beyond pooled min/max.  Degenerate (duplicate) quantiles are deduped;
    a minimum RELATIVE spacing (MIN_REL_SPACING) is then enforced so float
    noise in divided differences stays well below the convexity tol — the
    winsorize p99.5 cap creates a point mass whose neighbouring quantile can
    land ~1e-7 away (cert numerics fix 2026-12-10; tol NOT loosened).  If
    dedup leaves too few points, top up log-spaced (ruling: log-spaced where
    quantiles degenerate).  Returns (grid, kind).
    """
    lo, hi = float(sp.min()) * 0.99, float(sp.max()) * 1.01
    q = np.quantile(sp, np.linspace(0.0, 1.0, n))
    g = np.unique(np.concatenate(([lo], q, [hi])))
    kind = "quantile"
    if g.size < n // 2:  # heavily degenerate -> log-spaced fallback
        g = np.unique(np.concatenate(([lo], np.geomspace(max(lo, 1e-12), hi, n), [hi])))
        kind = "log-spaced (quantiles degenerate)"
    # enforce minimum relative spacing (keep endpoints; ~4001 pts retained)
    keep = [float(g[0])]
    for x in g[1:]:
        if x - keep[-1] >= MIN_REL_SPACING * max(1.0, abs(float(x))):
            keep.append(float(x))
    if keep[-1] < float(g[-1]):
        if float(g[-1]) - keep[-1] < MIN_REL_SPACING * max(1.0, abs(float(g[-1]))):
            keep[-1] = float(g[-1])  # replace near-duplicate last interior pt
        else:
            keep.append(float(g[-1]))
    return np.asarray(keep), kind


def convexity_cert(zfun, grid):
    """Convexity on a NON-UNIFORM grid: slopes (1st divided differences)
    must be nondecreasing, i.e. 2nd divided differences >= -tol."""
    zz = zfun(grid)
    slopes = np.diff(zz) / np.diff(grid)
    d2 = np.diff(slopes)
    tol = 1e-10 * max(1.0, float(np.abs(zz).mean()))
    return bool((d2 >= -tol).all()), float(d2.min()), float(tol)


def main():
    cal_path = os.path.join(HERE, "calibration.json")
    cal = json.load(open(cal_path)) if os.path.exists(cal_path) else C.calibrate()
    date = datetime.now(timezone.utc).isoformat()

    # ---- injectivity (runner duty per LAWS.bend one_output_per_run) ----
    ids = list(RUNS.keys())
    assert len(ids) == len(set(ids)) == 10, "run-id injectivity violated"

    # ---- pass 1: simulate + s ----
    sim = {}
    for i, (rid, (zl, jn, an)) in enumerate(RUNS.items()):
        pair = cal["pairs"][rid]
        pj, pa = cal["series"][jn], cal["series"][an]
        J, A = K.simulate_pair(pj, pa, pair["rho_ja"], seed=SEED_BASE + i)
        jc = np.clip(J, *M.SUPPORT_J)
        ac = np.clip(A, *M.SUPPORT_A)
        s_raw = M.mrs(jc, ac)
        assert np.isfinite(s_raw).all() and (s_raw > 0).all(), f"{rid}: s invalid"
        # ---- Q1 APPROVED (user 2026-12-10): per-run s_t/s_0 normalization.
        # Re-levels B only (A's closed-form s has s_0 = 1 identity).  t=0 is
        # deterministic (j_0=1, a_0 fixed) -> s_0 identical across paths.
        # RV is invariant (dln s unchanged by a per-run constant); the pool
        # and Z constants live on the NORMALIZED support shared with A.
        s0 = float(s_raw[0, 0])
        assert np.all(s_raw[:, 0] == s0), f"{rid}: t=0 s not deterministic"
        s = s_raw / s0
        sim[rid] = dict(zl=zl, jn=jn, an=an, J=J, A=A, jc=jc, ac=ac, s=s,
                        s_raw=s_raw, s0=s0,
                        clip_j=float(((J != jc)).mean()),
                        clip_a=float(((A != ac)).mean()),
                        seed=SEED_BASE + i)

    # ---- pooled constants per Z-level (fixed rule) ----
    co = cal["j_source"] == "COLOMBIA_CROMA"
    # FINAL union mode: union_pooled_constants.json (written by
    # union_pool.py --final from A's FINAL 20 in-repo arrays + B's 10
    # normalized) OVERRIDES own-branch constants.  Own-branch values kept
    # nested as 'own_branch_provisional' for the record.
    union_path = os.path.join(HERE, "union_pooled_constants.json")
    union_mode = os.path.exists(union_path)
    union = json.load(open(union_path)) if union_mode else None
    if union_mode:
        pilot_label = ("FINAL — UNION constants over all 30 runs (A 20 "
                       "closed-form @ " + union["manifest_commit"] +
                       " + B 10 AR normalized; user Q1-Q4 approved "
                       "2026-12-10)")
    elif co:
        pilot_label = ("COLOMBIA estimand — PROVISIONAL own-branch constants, "
                       "pre-union (final = UNION over all 30 runs' FINAL "
                       "Colombian sims)")
    else:
        pilot_label = ("US-j PILOT — SUPERSEDED by Colombia decision (user "
                       "2026-12-10); reproducibility record only")
    pooled = {}
    for zl in ("firm_profit", "worker_income"):
        # stochastic levels t=1..120 only (coordinator ruling 2026-12-10:
        # deterministic t=0 excluded from the pool)
        sp_raw = np.concatenate([sim[r]["s"][:, 1:].ravel() for r in ids
                                 if sim[r]["zl"] == zl])
        # ---- ruling 4 / Q1 (user 2026-12-10): winsorize the pool at p99.5
        # for CONSTANTS + GRID CAP only (run artifacts keep unwinsorized s).
        # c=p95 and s*=median are invariant to a p99.5 cap by construction;
        # the cap binds the grid's upper tail (fat-tail hygiene).
        w995 = float(np.percentile(sp_raw, 99.5))
        sp = np.minimum(sp_raw, w995)
        c = float(np.percentile(sp, 95))
        s_star = float(np.median(sp))
        grid, grid_kind = quantile_grid(sp)
        pooled[zl] = dict(c=c, s_star=s_star, b=B_SWITCH,
                          winsor_p99_5=w995,
                          n_winsorized=int((sp_raw > w995).sum()),
                          raw_pool_max=float(sp_raw.max()),
                          normalization="per-run s_t/s_0 (Q1 approved "
                                        "2026-12-10; B re-leveled, A s0=1)",
                          grid=[float(grid[0]), float(grid[-1])],
                          grid_kind=grid_kind, grid_n=int(grid.size),
                          grid_values=[float(x) for x in grid],
                          n_s_values=int(sp.size),
                          status=pilot_label + " — t=1..120, normalized "
                                 "s_t/s_0, pool winsorized p99.5, quantile "
                                 "grid (coordinator rulings 2026-12-10).",
                          pooling="stochastic levels t=1..120 of all N*121 "
                                  "simulated s across this Z-level's runs, "
                                  "post-clip, simulated paths only; "
                                  "deterministic t=0 excluded")
        if union_mode:
            own = pooled[zl]
            pcu = dict(union["z_levels"][zl])
            pcu["own_branch_provisional"] = {
                k: own[k] for k in ("c", "s_star", "winsor_p99_5", "n_s_values")}
            pcu["status"] = pilot_label + " — t=1..120, normalized s_t/s_0, " \
                "pool winsorized p99.5, quantile grid w/ min-relative-spacing " \
                "1e-5 (coordinator rulings + user Q1 2026-12-10)."
            pooled[zl] = pcu
        with open(os.path.join(BRANCH_DIRS[zl], "pooled_constants.json"), "w") as f:
            json.dump(pooled[zl], f, indent=2)
        # persist post-clip per-path s arrays for independent union verification
        np.savez_compressed(
            os.path.join(BRANCH_DIRS[zl], "s_arrays.npz"),
            **{k: v for r in ids if sim[r]["zl"] == zl
               for k, v in ((r, sim[r]["s"]),
                            (r + "__raw", sim[r]["s_raw"]))})
        json.dump(dict(status=pilot_label,
                       normalization="keys=run_id are NORMALIZED s_t/s_0 "
                                     "(Q1 approved 2026-12-10); "
                                     "'<run_id>__raw' keys keep "
                                     "pre-normalization s", n_paths=K.N_PATHS,
                       w_levels=K.W_LEVELS, w_increments=K.W_INCREMENTS,
                       dtype="float64",
                       content="post-clip simulated s per run (keys=run_id), "
                               "121 levels t=0..120; UNION POOL uses t=1..120 "
                               "(deterministic t=0 excluded, coordinator "
                               "2026-12-10)",
                       runs={r: dict(seed=sim[r]["seed"],
                                     s0=sim[r]["s0"],
                                     clip_j=sim[r]["clip_j"],
                                     clip_a=sim[r]["clip_a"])
                             for r in ids if sim[r]["zl"] == zl}),
                  open(os.path.join(BRANCH_DIRS[zl], "s_arrays_manifest.json"), "w"),
                  indent=2)

    # ---- pass 2: Z, RV, VarZ, certs, corr, artifacts ----
    results = {}
    for rid, d in sim.items():
        zl = d["zl"]
        pc = pooled[zl]
        zfun = (lambda s: z_profit(s, pc["c"])) if zl == "firm_profit" \
            else (lambda s: z_worker(s, pc["s_star"]))
        s = d["s"]
        Z = zfun(s)
        dlns = np.diff(np.log(s), axis=1)
        RV = (dlns ** 2).sum(axis=1)
        VarZ = Z.var(axis=1, ddof=1)

        conv_ok, d2min, tol = convexity_cert(zfun, np.asarray(pc["grid_values"]))
        jensen = (Z.mean(axis=0) - zfun(s.mean(axis=0))) >= -1e-12
        disp = float(RV.std(ddof=1) / RV.mean())
        disp_ok = disp >= 0.10
        # grid resolution diagnostic (coordinator ruling 2026-12-10): min
        # spacing within THIS run's [p1,p99] support
        p1, p99 = np.percentile(s, [1, 99])
        g = np.asarray(pc["grid_values"])
        gin = g[(g >= p1) & (g <= p99)]
        min_spacing = float(np.diff(gin).min()) if gin.size >= 2 else None
        meta = dict(model="Acemoglu-Restrepo(2022) tasks_automation_reinstatement",
                    session=SESSION, date=date, agent=AGENT)
        meta_ok = all(k in meta and meta[k] for k in ("model", "session", "date", "agent"))

        certs = dict(convex_grid_pass=conv_ok, min_second_diff=d2min,
                     convex_tol=tol,
                     grid_kind=pc["grid_kind"], grid_n=pc["grid_n"],
                     grid_min_spacing_in_run_p1_p99=min_spacing,
                     run_s_p1=float(p1), run_s_p99=float(p99),
                     jensen_signs=[bool(x) for x in jensen],
                     jensen_all_pass=bool(jensen.all()),
                     rv_dispersion=disp, rv_dispersion_pass=disp_ok,
                     run_id_unique=True, metadata_present=meta_ok)
        varz_degenerate = bool(VarZ.std() == 0.0 or not np.isfinite(VarZ).all())
        valid = (conv_ok and bool(jensen.all()) and disp_ok and meta_ok
                 and not varz_degenerate)

        if varz_degenerate:
            pr = sr = None
        else:
            pr = stats.pearsonr(VarZ, RV)
            sr = stats.spearmanr(VarZ, RV)
        res = dict(run_id=rid, z_level=zl, valid=bool(valid),
                   corr_pearson=float(pr.statistic) if pr else None,
                   corr_pearson_p=float(pr.pvalue) if pr else None,
                   corr_spearman=float(sr.statistic) if sr else None,
                   varz_degenerate=varz_degenerate,
                   rv_mean=float(RV.mean()), rv_std=float(RV.std(ddof=1)),
                   rv_dispersion=disp,
                   varz_mean=float(VarZ.mean()), varz_std=float(VarZ.std(ddof=1)),
                   s_min=float(s.min()), s_max=float(s.max()),
                   s_mean=float(s.mean()),
                   s0=d["s0"],
                   median_s_over_s0=float(np.median(s)),
                   frac_s_above_s_star=(float((s[:, 1:] > pc["s_star"]).mean())
                                        if zl == "worker_income" else None),
                   clip_j_frac=d["clip_j"], clip_a_frac=d["clip_a"],
                   n_paths=K.N_PATHS, w_levels=K.W_LEVELS,
                   w_increments=K.W_INCREMENTS)

        rd = os.path.join(BRANCH_DIRS[zl], "runs", rid)
        os.makedirs(rd, exist_ok=True)
        pj, pa = cal["series"][d["jn"]], cal["series"][d["an"]]
        meta.update(run_id=rid, z_level=zl, j_series=d["jn"], a_series=d["an"],
                    j_source=cal["j_source"], j_source_status=cal["j_source_status"],
                    j_params={k: pj[k] for k in ("mu", "theta", "kappa", "xi", "v0", "tag")},
                    a_params={k: pa[k] for k in ("mu", "theta", "kappa", "xi", "v0", "tag", "a0")},
                    j_source_desc=pj.get("source"), a_source_desc=pa.get("source"),
                    flags=pj.get("flags", []) + pa.get("flags", []),
                    rho_ja=cal["pairs"][rid]["rho_ja"],
                    rho_ja_flag=cal["pairs"][rid]["rho_flag"],
                    rho_leverage=0.0, seed=d["seed"],
                    normalization="s_t/s_0 per run (Q1 approved 2026-12-10)",
                    s0=d["s0"],
                    model_params=cal["assumed_model_params"],
                    pooled_constants=pc,
                    headline_policy="simulation-only; valid runs only")
        json.dump(meta, open(os.path.join(rd, "metadata.json"), "w"), indent=2)
        json.dump(certs, open(os.path.join(rd, "certificates.json"), "w"), indent=2)
        json.dump(res, open(os.path.join(rd, "results.json"), "w"), indent=2)
        np.savez_compressed(os.path.join(rd, "paths.npz"),
                            j=d["J"], a=d["A"], j_clip=d["jc"], a_clip=d["ac"],
                            s=s, s_raw=d["s_raw"], Z=Z, RV=RV, VarZ=VarZ)
        if not valid:
            reasons = []
            if not conv_ok:
                reasons.append("convexity certificate failed (grid 2nd diff < -tol)")
            if not jensen.all():
                reasons.append("Jensen gap negative at some step")
            if not disp_ok:
                reasons.append(f"RV dispersion {disp:.4f} < 0.10 "
                               "(rv_nondegenerate gate, LAWS.bend)")
            if not meta_ok:
                reasons.append("metadata missing")
            if varz_degenerate:
                reasons.append("VarZ degenerate (Z flat over run support) — "
                               "corr(VarZ,RV) undefined"
                               + ("; worker V kink: run's normalized s never "
                                  "crosses s* (all at/below -> V==1)"
                                  if zl == "worker_income"
                                  and float(s.max()) <= pc["s_star"] else ""))
            json.dump(dict(run_id=rid, reasons=reasons, date=date),
                      open(os.path.join(rd, "REASON.json"), "w"), indent=2)
        else:
            # artifact hygiene (fix 2026-12-10): a VALID run must not carry a
            # stale REASON.json from an earlier INVALID pass (e.g. the
            # pre-grid-fix worker INVALIDs).  Remove it on re-run.
            rp = os.path.join(rd, "REASON.json")
            if os.path.exists(rp):
                os.remove(rp)
        with open(os.path.join(rd, "summary.md"), "w") as f:
            rtxt = (f"Pearson {res['corr_pearson']:.4f} "
                    f"(p={res['corr_pearson_p']:.3g}), Spearman {res['corr_spearman']:.4f}"
                    if pr else "UNDEFINED (VarZ degenerate)")
            f.write(f"# {rid} — {'VALID' if valid else 'INVALID'} "
                    f"({pilot_label})\n\n"
                    f"- normalization: s_t/s_0, s0={d['s0']:.6g} "
                    "(Q1 approved 2026-12-10)\n"
                    f"- Z-level: {zl}; j: {d['jn']}; a: {d['an']}\n"
                    f"- corr(Var Z, RV): {rtxt}\n"
                    f"- RV dispersion std/mean: {disp:.4f} "
                    f"({'PASS' if disp_ok else 'FAIL'} >= 0.10)\n"
                    f"- convexity grid ({pc['grid_kind']}, {pc['grid_n']} pts): "
                    f"{'PASS' if conv_ok else 'FAIL'}; "
                    f"min spacing in run [p1,p99]: {min_spacing:.3g}; "
                    f"Jensen {int(jensen.sum())}/{K.W_LEVELS}\n"
                    f"- clip fractions: j {d['clip_j']:.4f}, a {d['clip_a']:.4f}\n"
                    f"- seed {d['seed']}; N={K.N_PATHS}, "
                    f"{K.W_LEVELS} levels / {K.W_INCREMENTS} increments\n")
        results[rid] = res

    # ---- branch summaries (headline over VALID runs only) ----
    for zl, bdir in BRANCH_DIRS.items():
        rr = {r: results[r] for r in ids if sim[r]["zl"] == zl}
        valid = {r: v for r, v in rr.items() if v["valid"]}
        lines = [f"# {zl} / tasks_automation_reinstatement — branch summary",
                 "",
                 f"**{pilot_label}.**",
                 "User decisions 2026-12-10: Q1 per-run s_t/s_0 normalization",
                 "APPROVED (implemented); pool winsorized p99.5 for constants +",
                 "grid cap (ruling 4); Q2 a-side international index (BOTZ;",
                 "Colombian-exposure normalization pending A's shared series);",
                 "Q3 GEIH short history kept (AI recent, pre-2023 wage obs",
                 "uninformative); Q4 labour share = constructed wage-bill /",
                 "nominal PIB (A building; ASSUMED until published). Constants",
                 "below: own-branch pool, t=1..120, normalized, winsorized,",
                 "quantile grid. Final headline regenerated with UNION",
                 "constants over all 30 FINAL sims (coordinator sequence).",
                 "", f"Date: {date}  ·  agent: {AGENT}  ·  session: {SESSION}",
                 "", "Model: Acemoglu & Restrepo (2022), Econometrica 90(5), 1973-2016.",
                 "s = numeric MRS of the task-economy equilibrium (model.py, validated",
                 "ALL_PASS in validation.md).  Headline = corr(Var Z, RV) across N=1000",
                 "simulated paths, SIMULATION-ONLY, VALID runs only.",
                 "", "Pooled Z constants (grid_values omitted; full grid in "
                 "pooled_constants.json): `" + json.dumps(
                     {k: v for k, v in pooled[zl].items() if k != "grid_values"}) + "`", "",
                 "| run | valid | Pearson r | p | Spearman | RV disp | clip j/a |",
                 "|---|---|---|---|---|---|---|"]
        for r, v in rr.items():
            rtxt = f"{v['corr_pearson']:.4f}" if v["corr_pearson"] is not None else "undef"
            ptxt = f"{v['corr_pearson_p']:.3g}" if v["corr_pearson_p"] is not None else "—"
            stxt = f"{v['corr_spearman']:.4f}" if v["corr_spearman"] is not None else "undef"
            lines.append(f"| {r} | {'✅' if v['valid'] else '❌ INVALID'} | "
                         f"{rtxt} | {ptxt} | {stxt} | {v['rv_dispersion']:.4f} | "
                         f"{v['clip_j_frac']:.3f}/{v['clip_a_frac']:.3f} |")
        if valid:
            rs = [v["corr_pearson"] for v in valid.values()]
            lines += ["", f"Headline over {len(valid)} valid runs: "
                      f"mean Pearson r = {np.mean(rs):.4f}, "
                      f"range [{min(rs):.4f}, {max(rs):.4f}]."]
        inv = [r for r, v in rr.items() if not v["valid"]]
        if inv:
            lines += ["", "INVALID (excluded from headline, REASON.json in run dir): "
                      + ", ".join(inv)]
        lines += ["", "j-source: " + cal["j_source"] + " (" + cal["j_source_status"] + ").",
                  "Real data used ONLY for calibration + validation envelope; no",
                  "real-data corr (multipath strategy gated, TASKS.md R3 Q3)."]
        with open(os.path.join(bdir, "summary.md"), "w") as f:
            f.write("\n".join(lines) + "\n")

    print(json.dumps({r: dict(valid=v["valid"],
                              r=round(v["corr_pearson"], 4) if v["corr_pearson"] is not None else None,
                              disp=round(v["rv_dispersion"], 4))
                      for r, v in results.items()}, indent=2))
    return results


if __name__ == "__main__":
    main()
