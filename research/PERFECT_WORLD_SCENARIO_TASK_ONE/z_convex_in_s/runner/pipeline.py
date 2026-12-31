"""
pipeline.py — one run = one (Z, U, j, a) combination, one output directory.

Artifact contract (firm_profit/ces/DESCRIPTION.md):
  runner.py (thin, per-run) + config.json + calibration.json + stats.json
  + certificates.json + z_paths.npz + summary.md (+ REASON.json iff INVALID,
  + limit_check.json for cobb_douglas runs).

Headline corr(Var Z, RV(s)) is SIMULATION-ONLY in every artifact. Real data
anchors appear only in calibration.json / the validation envelope.

j-source modes (decision WITH THE USER, coordinator 2026-12-10):
  global_assumed — documented assumed params (ILO WLD aggregates removed).
  us_fred        — US FRED real j-side; fetch failure fails LOUDLY into
                   calibration.json + REASON.json (run INVALID). Never a
                   silent synthetic fallback.

Z(s) forms are the CANONICAL coordinator-approved ones (z_funcs.py); the
constants (c = p95 pooled s, s* = median pooled s, b = 0.8) arrive via
config["z_constants"], piloted by subagent B and relayed verbatim.
"""
import json
import time
from pathlib import Path

import numpy as np

import calibrate as cal
import certs
import kernel
import mrs
import z_funcs

META_BASE = {
    "model": "Anthropic Claude (subagent A; exact model id not exposed to subagent)",
    "session": "OptChat parent chat — issue #201 / PR #202 (research/perfect-world-scenario-impl)",
    "agent": "subagent-A (closed-form CES + Cobb-Douglas branches)",
}


def _a_side(cfg):
    """Return (params, provenance, real_values_or_None, real_periods)."""
    if cfg.get("j_mode") == "colombia_committed":
        return _a_side_committed(cfg)
    src = cfg["a_source"]
    if src == "assumed_tbd":
        p = cal.assumed_params("tbd")
        return p, {"source": "assumed", "reason":
                   "TBD series (STAN K_ai/L, K_ai/K or AEI time-series) — "
                   "sim-only per settled design; no TBD series enters the runner"}, None, None
    if src == "botz":
        rec = cal.fetch_botz()
        label = "BOTZ ETF monthly close (tradable AI-capital proxy)"
    elif src == "msti":
        rec = cal.fetch_msti_rd_share()
        label = "OECD MSTI BERD/GERD ratio (I_ai/I proxy; global-j consistency)"
    elif src == "anberd_us":
        rec = cal.fetch_anberd_us_ict()
        label = "OECD ANBERDi4 USA (C26+J)/_T BERD share (I_ai/I proxy; US-j consistency)"
    elif src == "wb_rd":
        import croma
        rec = croma.fetch_wb_rd_col()
        label = "World Bank R&D %GDP COL (I_ai/I proxy; Colombian, NOT AI-specific)"
    elif src == "wb_patents":
        import croma
        rec = croma.fetch_wb_patents_col()
        label = "World Bank resident patents COL (I_ai/I proxy; Colombian, NOT AI-specific)"
    elif src == "secop_ai":
        import croma
        rec = croma.fetch_secop_ai()
        label = "SECOP AI public-procurement value (I_ai/I proxy; Colombian, AI-specific, PROCUREMENT-ONLY)"
    else:
        raise ValueError(src)
    if rec["source"] != "real":
        p = cal.assumed_params("tbd")
        return p, {"source": "assumed", "reason":
                   f"live fetch failed ({rec.get('error', '')}); assumed fallback "
                   "(a-side only; j-side never falls back silently)"}, None, None
    vals = np.asarray(rec["values"], dtype=float)
    periods = rec["periods"]
    notes = [rec["provider"]]
    if rec.get("note"):
        notes.append(rec["note"])
    vol_under = False
    co_prov = None
    n_obs = len(vals)
    if rec.get("freq") == "A":
        vals, periods, note, n_obs = cal.annual_to_monthly(rec)
        notes.append(note)
        vol_under = True
    defl = cfg.get("deflator")
    if defl:
        drec = cal.fetch_fred(defl)
        if drec["source"] == "real":
            d = _align(drec, periods)
            vals = vals / d * d[0]
            notes.append(f"deflated by FRED {defl} (j-side deflator rule)")
        else:
            notes.append(f"deflator {defl} unavailable — nominal values used, flagged")
    if cfg.get("j_mode") == "colombia_croma":
        # Q2 (user 2026-12-10): REQUIRED Colombian-exposure normalization
        # a_t = (X_t/X_0) * (PIB_CO_real_t/PIB_CO_real_0), Banrep REAL 15152,
        # both rebased at window start (first common covered month when X is
        # shorter than the window). Moments recalibrated on the NORMALIZED
        # series below. No silent fallback if the factor is unavailable.
        import pandas as pd
        fac, fprov = cal.co_exposure_factor()
        if fac is None:
            return None, fprov, None, None
        idx = pd.PeriodIndex(periods, freq="M")
        vs = pd.Series(vals, index=idx)
        fs = fac.reindex(idx)
        common = idx[vs.notna().values & fs.notna().values]
        if len(common) < 24:
            return None, {"source": "fetch_failed",
                          "error": f"CO-factor/X overlap only {len(common)} months (<24)",
                          "policy": "loud failure — no silent fallback"}, None, None
        vc = vs.reindex(common)
        fc = fs.reindex(common)
        vals = (vc / float(vc.iloc[0]) * (fc / float(fc.iloc[0]))).values
        periods = [str(p) for p in common]
        n_obs = min(n_obs, len(common))
        co_prov = dict(fprov, x_series=label, x_base_period=periods[0],
                       x_rebase=("window start" if periods[0] == cal.WINDOW_START
                                 else "first common covered month (X shorter than window)"),
                       n_common_months=int(len(common)))
        notes.append("Q2 CO-exposure normalization: a_t=(X_t/X_0)*(PIB_real_t/"
                     "PIB_real_0), Banrep 15152, rebased at " + periods[0])
    vals = vals / vals[0]  # normalize x0 = 1 (ratio estimand; s0 = 1)
    p = cal.heston_moments(vals[:n_obs])  # calibrate on real-covered span only
    p["source"] = "real-calibrated"
    if vol_under:
        # B's fix (coordinator 2026-12-10): annual->monthly interpolation makes
        # the variance-proxy autocorrelation an interpolation artifact, so
        # estimated kappa/xi are unreliable -> ASSUMED, flagged; mu/theta/v0
        # stay data-moment-calibrated. xi is scale-aware: XI_REL * sqrt(theta)
        # with XI_REL = 6 = xi/sqrt(theta) of the assumed-TBD calibration
        # (0.3/sqrt(0.0025)); an absolute xi=0.3 would swamp an interpolated
        # series with theta ~ 1e-6 and spuriously violate the envelope.
        est_k, est_x = p["kappa"], p["xi"]
        p["kappa"] = cal.ASSUMED_A_TBD["kappa"]
        p["xi"] = float(6.0 * np.sqrt(p["theta"]))
        p["diagnostics"]["kappa_xi_assumed"] = True
        p["diagnostics"]["xi_assumed_rule"] = "6.0 * sqrt(theta) (scale-aware)"
        p["diagnostics"]["kappa_estimated_unused"] = est_k
        p["diagnostics"]["xi_estimated_unused"] = est_x
        notes.append("kappa/xi ASSUMED (annual interpolation artifact; B's fix; "
                     "xi = 6*sqrt(theta), scale-aware); mu/theta/v0 from real moments")
    prov = {"source": "real-calibrated", "series": label,
            "notes": notes, "vol_understatement": vol_under,
            "months_used": len(vals), "n_observed_months": n_obs,
            "window": [periods[0], periods[-1]],
            "raw_record": {k: rec.get(k) for k in ("provider", "fetched_at")}}
    if co_prov is not None:
        prov["co_exposure"] = co_prov
    if src == "botz" and cfg.get("j_mode") == "colombia_croma":
        prov["geo_mismatch_caveat"] = (
            "GEO + CURRENCY MISMATCH: Colombian j-side x BOTZ (US-listed, "
            "USD-denominated global AI/robotics ETF). BOTZ is a tradable "
            "AI-capital proxy, NOT a Colombian series; no Colombian "
            "AI-capital equivalent exists in Croma. NOT deflated by a US "
            "deflator for this estimand (US deflator policy retired).")
        prov["notes"].append("Colombian estimand x US-listed BOTZ — "
                             "geo/currency mismatch caveat")
    if src == "botz":
        # B's sanity anchor: BOTZ annualized vol ~24.7%
        rv = cal.realized_rv_log(vals)
        ann_vol = float(np.sqrt(rv["rv_available_window"] * 12.0
                                / max(rv["n_increments"], 1)))
        prov["sanity_anchor"] = {
            "botz_ann_vol_realized": ann_vol, "expected_approx": 0.247,
            "within_30pct": bool(abs(ann_vol - 0.247) / 0.247 <= 0.30),
            "note": "B-provided sanity anchor; flag only, not a certificate"}
    return p, prov, vals, periods


def _a_side_committed(cfg):
    """a-side from COMMITTED snapshots (milestone 8; ZERO network, zero Croma).

    Sources: botz (K_ai/L proxy), kaik (K_ai/K PIM v2 x m_AI=.02), iaii
    (I_ai/I SECOP II / FBKF), aei (AEI(t) AIOE x GEIH shares).
    co_exposure (x CO real PIB 15152) ONLY for botz (international index);
    kaik/iaii/aei are already Colombian -> x0=1 normalize only.
    kappa/xi: monthly-REAL (BOTZ, AEI DERIVED span) data-calibrated;
    interpolated / DERIVED-PARTIAL (kaik PIM anchors, iaii quarterly FBKF
    denom) ASSUMED scale-aware (B's fix: kappa=2, xi=6*sqrt(theta)).
    Q18 APPROVED (user 2026-12-10): aei a_t = exp(AEI_t - AEI_0) on the
    57 DERIVED months only; log-increments = delta AEI exactly; tag
    aei_exp_transform_ASSUMED RETAINED (modeling assumption about levels,
    now user-sanctioned). ASSUMED months (AEI 63 CNO-70, SECOP 43 zeros)
    are EXCLUDED from the calibration span — never backfilled.
    """
    import committed_data as cdata
    src = cfg["a_source"]
    if src == "botz":
        rec = cdata.botz()
        label = "BOTZ ETF monthly close (committed; tradable AI-capital proxy)"
    elif src == "kaik":
        rec = cdata.kaik()
        label = ("K_ai/K = (K_ICT/K)_PIM v2 x m_AI=0.02 (committed, "
                 "DERIVED-PARTIAL, never FITS)")
    elif src == "iaii":
        rec = cdata.iaii()
        label = "I_ai/I = SECOP II AI procurement / FBKF (committed, Q5 PRIMARY)"
    elif src == "aei":
        rec = cdata.aei()
        label = "AEI(t) = AIOE x GEIH fex 2-digit ISCO-08 shares (committed, Q13a)"
    else:
        raise ValueError(src)
    vals = np.asarray(rec["values"], dtype=float)
    periods = list(rec["periods"])
    n_obs = len(vals)
    notes = [rec["provider"]]
    if rec.get("note"):
        notes.append(rec["note"])
    flags = []
    excluded_assumed = list(rec.get("assumed_months", []))
    excluded_zeros = list(rec.get("zero_months", []))
    co_prov = None
    if src == "aei":
        # Q18 APPROVED exp transform (user 2026-12-10; tag retained — it
        # remains a modeling assumption about levels, now user-sanctioned).
        # AEI is NEGATIVE (standardized exposure index) -> np.log undefined.
        # a_t = exp(AEI_t - AEI_0): monotone, log-increments = delta AEI
        # exactly, no arbitrary shift. 57 DERIVED months only.
        vals = np.exp(vals - vals[0])
        flags += ["aei_exp_transform_ASSUMED", "q18_user_approved",
                  "aei_crosswalk_averaged",
                  "aei_cno_sena1970_unmappable_ASSUMED"]
        notes.append("Q18 APPROVED (user) a_t = exp(AEI_t - AEI_0) on the 57 "
                     "DERIVED months (2022-01..2026-09); log-increments = "
                     "delta AEI exactly; tag aei_exp_transform_ASSUMED kept "
                     "(level modeling assumption, user-sanctioned; no affine "
                     "shift)")
        notes.append(f"{len(excluded_assumed)} ASSUMED CNO-70 months "
                     "2016-10..2021-12 EXCLUDED from calibration span "
                     "(Q15b hunt exhausted; never backfilled)")
    if src == "kaik":
        flags += ["m_AI_0.02_ASSUMED_anchored", "DERIVED_PARTIAL_never_FITS",
                  "pim_v2_quarterly_annual_interp"]
        notes.append("m_AI=0.02 ASSUMED-anchored (Q10a; never FITS); constant "
                     "m_AI cancels in a_t/a0 + Heston log-increments; Q11 "
                     "m_AI sweep POST-FINAL sensitivity (TASKS.md)")
    if src == "iaii":
        flags += ["secop_prehistory_zero", "fbkf_quarterly_denom_interp"]
        notes.append(f"{len(excluded_zeros)} zero months (26 pre-history "
                     "secop_prehistory_zero + 17 in-window zero-procurement) "
                     "are TRUE zeros, EXCLUDED from log-calibration span; "
                     "increments across excluded months span >1 month "
                     "(documented gap caveat)")
    if src == "botz":
        # Q2 CO-exposure normalization — committed PIB real 15152 (zero network)
        import pandas as pd
        d = cdata.pib_real_monthly()
        fac = pd.Series(d["values"], index=pd.PeriodIndex(d["periods"], freq="M"))
        fac = fac / float(fac.iloc[0])
        idx = pd.PeriodIndex(periods, freq="M")
        vs = pd.Series(vals, index=idx)
        fs = fac.reindex(idx)
        common = idx[vs.notna().values & fs.notna().values]
        if len(common) < 24:
            return None, {"source": "fetch_failed",
                          "error": f"CO-factor/X overlap only {len(common)} months (<24)",
                          "policy": "loud failure — no silent fallback"}, None, None
        vc = vs.reindex(common)
        fc = fs.reindex(common)
        vals = (vc / float(vc.iloc[0]) * (fc / float(fc.iloc[0]))).values
        periods = [str(p) for p in common]
        n_obs = min(n_obs, len(common))
        co_prov = {"source": "real-committed",
                   "formula": "a_t = (X_t/X_0) * (PIB_CO_real_t/PIB_CO_real_0)",
                   "pib_series": "Banrep 15152 REAL (committed snapshot, "
                                 "quarterly->monthly inside-interp)",
                   "x_series": label, "x_base_period": periods[0],
                   "x_rebase": "window start",
                   "n_common_months": int(len(common)),
                   "user_decision": "Q2 2026-12-10: CO-exposure normalization "
                                    "REQUIRED for the international index"}
        notes.append("Q2 CO-exposure normalization: a_t=(X_t/X_0)*(PIB_real_t/"
                     "PIB_real_0), Banrep 15152 committed, rebased at " + periods[0])
        flags += ["botz_legacy_automation_not_genAI", "geo_currency_mismatch"]
    vals = vals / vals[0]  # normalize x0 = 1 (ratio estimand; s0 = 1)
    p = cal.heston_moments(vals[:n_obs])
    p["source"] = "real-calibrated"
    kx = "real-calibrated"
    if rec.get("interpolated"):
        # B's fix (same rule as the annual a-side): interpolation makes the
        # variance-proxy autocorrelation an artifact -> kappa/xi ASSUMED,
        # scale-aware xi = 6*sqrt(theta); mu/theta/v0 stay data-calibrated.
        est_k, est_x = p["kappa"], p["xi"]
        p["kappa"] = cal.ASSUMED_A_TBD["kappa"]
        p["xi"] = float(6.0 * np.sqrt(p["theta"]))
        p["diagnostics"]["kappa_xi_assumed"] = True
        p["diagnostics"]["xi_assumed_rule"] = "6.0 * sqrt(theta) (scale-aware)"
        p["diagnostics"]["kappa_estimated_unused"] = est_k
        p["diagnostics"]["xi_estimated_unused"] = est_x
        kx = "ASSUMED-scale-aware"
        notes.append("kappa/xi ASSUMED (interpolation artifact; B's fix; "
                     "xi = 6*sqrt(theta), scale-aware); mu/theta/v0 from real moments")
    status = ("DERIVED-PARTIAL" if src == "kaik" else
              "DERIVED" if src == "aei" else "REAL")
    prov = {"source": "real-calibrated", "series": label,
            "notes": notes, "vol_understatement": bool(rec.get("interpolated")),
            "months_used": len(vals), "n_observed_months": n_obs,
            "window": [periods[0], periods[-1]],
            "coverage": {"status": status, "n_months": n_obs,
                         "span": [periods[0], periods[-1]],
                         "excluded_assumed_months": excluded_assumed,
                         "excluded_zero_months": excluded_zeros,
                         "kappa_xi": kx, "flags": flags},
            "raw_record": {"provider": rec.get("provider"),
                           "committed_snapshot": True}}
    if co_prov is not None:
        prov["co_exposure"] = co_prov
    if src == "botz":
        prov["geo_mismatch_caveat"] = (
            "GEO + CURRENCY MISMATCH: Colombian j-side x BOTZ (US-listed, "
            "USD-denominated global AI/robotics ETF). BOTZ is a tradable "
            "AI-capital proxy, NOT a Colombian series; no Colombian "
            "AI-capital equivalent exists. NOT deflated by a US deflator "
            "for this estimand (US deflator policy retired).")
        prov["proxy_validity_caveat"] = (
            "BOTZ = legacy automation/robotics, NOT generative AI "
            "(research_notes/LITERATURE_AI_LABOUR.md: Bonilla BIS WP1048 "
            "vacancies -0.35pp/SD; Kugler EER2026; UNAL AIOE wage .181***; "
            "Acemoglu TFP<=0.71%/10yr)")
        prov["notes"].append("Colombian estimand x US-listed BOTZ — "
                             "geo/currency mismatch caveat")
        rv = cal.realized_rv_log(vals)
        ann_vol = float(np.sqrt(rv["rv_available_window"] * 12.0
                                / max(rv["n_increments"], 1)))
        prov["sanity_anchor"] = {
            "botz_ann_vol_realized": ann_vol, "expected_approx": 0.247,
            "within_30pct": bool(abs(ann_vol - 0.247) / 0.247 <= 0.30),
            "note": "B-provided sanity anchor; flag only, not a certificate"}
    return p, prov, vals, periods


def _align(drec, periods):
    import pandas as pd
    s = pd.Series(drec["values"], index=pd.PeriodIndex(drec["periods"], freq="M"))
    return s.reindex(pd.PeriodIndex(periods, freq="M")).interpolate("linear").values


def _j_side(cfg):
    mode = cfg["j_mode"]
    if mode == "colombia_committed":
        return cal.j_side_colombia_committed(cfg["j_kind"])
    if mode == "colombia_croma":
        return cal.j_side_colombia(cfg["j_kind"],
                                   cfg.get("labour_share_mode", "tbd"))
    if mode == "global_assumed":
        p = cal.assumed_params(cfg["j_kind"])
        return p, {"source": "assumed", "reason":
                   "SUPERSEDED by the Colombia/Croma estimand (user decision "
                   "2026-12-10); retained for reference. ILO WLD world "
                   "aggregates removed from ILOSTAT API (2026-12-10 probe)."}, None, None
    if mode == "us_fred":
        return cal.j_side_us_fred(cfg["j_kind"])
    raise ValueError(mode)


def _loud_failure(cfg, outdir, meta, j_prov, side="j_side"):
    """fetch failed (j-side, or a-side CO-exposure factor): record loudly,
    INVALID, no simulation."""
    rid = meta["run_id"]
    (outdir / "calibration.json").write_text(json.dumps(
        {side: {"params": None, "provenance": j_prov},
         "status": "FETCH_FAILED — no silent fallback (coordinator policy)"},
        indent=1))
    (outdir / "REASON.json").write_text(json.dumps(
        {"run_id": rid, "status": "INVALID",
         "failed_certificates": [f"{side.split('_')[0]}_fetch_failed"],
         "detail": j_prov, "excluded_from_headline": True, "meta": meta}, indent=1))
    (outdir / "summary.md").write_text(
        f"# Run {rid} — INVALID ({side} fetch failed)\n\n"
        f"- model: {meta['model']}\n- session: {meta['session']}\n"
        f"- date: {meta['date']}\n- agent: {meta['agent']}\n\n"
        f"fetch failed loudly: {j_prov.get('series', j_prov.get('formula', side))}: "
        f"{j_prov.get('error')}\n"
        "No synthetic fallback. See calibration.json / REASON.json.\n")
    return {"run_id": rid, "dir": str(outdir), "valid": False, "corr": None,
            "rv_dispersion": None, "envelope": "fetch_failed",
            "a_source": None, "limit_pass": None}


def _real_s_envelope(cfg, j_real, j_periods, a_real, a_periods, s_sim, rv_s):
    """Both sides real: realized s = MRS on aligned, re-normalized months."""
    import pandas as pd
    js = pd.Series(j_real, index=pd.PeriodIndex(j_periods, freq="M"))
    as_ = pd.Series(a_real, index=pd.PeriodIndex(a_periods, freq="M"))
    common = js.index.intersection(as_.index)
    if len(common) < 24:
        return {"status": "insufficient-overlap", "n_common": len(common)}
    jv = js.reindex(common).values; av = as_.reindex(common).values
    jv = jv / jv[0]; av = av / av[0]
    s_real = (mrs.ces_s(jv, av, rho=cal.RHO_CES) if cfg["u"] == "ces"
              else mrs.cd_s(jv, av))
    rv_real = cal.realized_rv_log(s_real)
    n_real = len(common) - 1
    dlog_s_sim = np.diff(np.log(s_sim), axis=1)
    rv_like = np.sum(dlog_s_sim[:, :n_real] ** 2, axis=1)
    inside_rv = bool(rv_like.min() <= rv_real["rv_available_window"]
                     <= rv_like.max())
    inside_range = bool(s_sim.min() <= s_real.min() and s_real.max() <= s_sim.max())
    return {"status": "ok" if (inside_rv and inside_range) else "VIOLATION",
            "n_common_months": len(common),
            "realized_s": rv_real,
            "realized_s_range": [float(s_real.min()), float(s_real.max())],
            "sim_rv_s_range": [float(rv_like.min()), float(rv_like.max())],
            "sim_s_range": [float(s_sim.min()), float(s_sim.max())],
            "rv_contains_realized": [inside_rv],
            "s_range_contains_realized": [inside_range],
            "note": "like-for-like window (first n_common-1 increments), no scaling"}


def rho_ja_for(cfg, j_real, j_periods, a_real, a_periods):
    """rho_ja: real-calibrated from aligned log-increments when BOTH sides
    are real; else ASSUMED. Shared by run_one and the pilot pooler."""
    if j_real is None or a_real is None:
        return cal.ASSUMED_RHO_JA, {"value": cal.ASSUMED_RHO_JA,
                                    "source": "assumed",
                                    "note": "at least one side assumed -> "
                                            "not empirically identified"}
    import pandas as pd
    js = pd.Series(j_real, index=pd.PeriodIndex(j_periods, freq="M"))
    as_ = pd.Series(a_real, index=pd.PeriodIndex(a_periods, freq="M"))
    common = js.index.intersection(as_.index)
    yj = np.diff(np.log(js.reindex(common).values))
    ya = np.diff(np.log(as_.reindex(common).values))
    rho = float(np.clip(np.corrcoef(yj, ya)[0, 1], -0.95, 0.95))
    return rho, {"value": rho, "source": "real-calibrated",
                 "n_common_increments": len(yj)}


def run_one(cfg, outdir):
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    rid = certs.run_id(cfg["z_idx"], cfg["u_idx"], cfg["j_idx"], cfg["a_idx"])
    meta = dict(META_BASE, date=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                run_id=rid, z=cfg["z"], u=cfg["u"],
                j=cfg["j_name"], a=cfg["a_name"], j_mode=cfg["j_mode"])

    pj, pj_prov, j_real, j_periods = _j_side(cfg)
    if pj is None:  # loud failure (us_fred mode only)
        return _loud_failure(cfg, outdir, meta, pj_prov)
    pa, pa_prov, a_real, a_periods = _a_side(cfg)
    if pa is None:  # loud failure (a-side CO-exposure factor unavailable)
        return _loud_failure(cfg, outdir, meta, pa_prov, side="a_side")

    both_real = (j_real is not None and a_real is not None)
    if both_real:
        # restrict a-side to its real-data-covered span (no ffill tail)
        n_obs_a = pa_prov.get("n_observed_months", len(a_real))
        a_real = a_real[:n_obs_a]
        a_periods = a_periods[:n_obs_a]
    rho_ja, rho_prov = rho_ja_for(cfg, j_real, j_periods, a_real, a_periods)

    sim = kernel.simulate_pair(pj, pa, rho_ja=rho_ja, rho_lev=cal.RHO_LEV,
                               seed=42 + rid)
    j, a = sim["j"], sim["a"]
    if cfg["u"] == "ces":
        s = mrs.ces_s(j, a, rho=cal.RHO_CES)
    else:
        s = mrs.cd_s(j, a)
    # Q1 ruling 4 (user 2026-12-10): per-run s_t/s0 normalization. IDENTITY
    # for the closed-form branch (j0=a0=1 => s0=1 exactly); implemented for
    # correctness. RV/corr below use this as-consumed normalized s — NO
    # winsorize here (winsorize p99.5 applies to constants pooling + grid
    # cap ONLY, per the same ruling).
    s = s / s[:, [0]]
    f = z_funcs.make_z(cfg["z"], cfg["z_constants"])
    Z = f(s)

    # persist post-clip per-path s (requirement, coordinator 2026-12-10): B
    # pools the UNION of all 30 runs' s arrays to recompute canonical
    # constants. Closed-form branch applies NO clip to s (s > 0 by log-Euler
    # construction; the only clip is x* = clip(s/c, 0, 1) INSIDE Pi).
    # float64 for exact pooling; shape (N, W+1) = (1000, 121) levels.
    np.savez_compressed(outdir / "s_paths.npz", s=s, run_id=np.int64(rid))

    dlog_s = np.diff(np.log(s), axis=1)
    rv_s = np.sum(dlog_s ** 2, axis=1)              # per-path RV over W steps
    var_z = np.var(Z, axis=1)                       # per-path Var(Z) over window
    corr = float(np.corrcoef(var_z, rv_s)[0, 1])

    # variance-swap-relevant statistics (simulation-only fair strike)
    K_var = float(np.mean(rv_s))
    payoff = rv_s - K_var
    skew = float(np.mean(((payoff - payoff.mean()) / max(payoff.std(), 1e-30)) ** 3))
    vswap = {"fair_strike_K_var": K_var,
             "payoff_mean": float(payoff.mean()),
             "payoff_std": float(payoff.std()),
             "payoff_skew": skew,
             "payoff_q05": float(np.quantile(payoff, 0.05)),
             "payoff_q95": float(np.quantile(payoff, 0.95)),
             "annualized_RV_mean": K_var / 10.0}

    # validation envelope
    if both_real:
        envelope = _real_s_envelope(cfg, j_real, j_periods, a_real, a_periods,
                                    s, rv_s)
    elif a_real is not None:
        # like-for-like over the REAL-DATA-COVERED span only (exclude any
        # forward-filled tail: flat ffill months carry no realized variance
        # and would spuriously violate the envelope).
        n_obs = pa_prov.get("n_observed_months", len(a_real))
        n_real = n_obs - 1
        dlog_a = np.diff(np.log(a), axis=1)
        rv_loga_sim = np.sum(dlog_a[:, :n_real] ** 2, axis=1)
        real = cal.realized_rv_log(a_real[:n_obs])
        inside = bool(rv_loga_sim.min() <= real["rv_available_window"]
                      <= rv_loga_sim.max())
        envelope = {"status": "ok" if inside else "VIOLATION",
                    "realized": real,
                    "comparison_window_increments": n_real,
                    "sim_rv_loga_min": float(rv_loga_sim.min()),
                    "sim_rv_loga_max": float(rv_loga_sim.max()),
                    "contains_realized": [inside],
                    "note": "a-side only; j-side assumed so no realized s exists; "
                            "like-for-like real-covered window, no scaling, "
                            "ffill tail excluded"}
    else:
        envelope = {"status": "not-applicable",
                    "note": "a-side assumed (TBD); no real anchor for this pair"}

    # certificates
    s_lo, s_hi = float(s.min()), float(s.max())
    # RULING 2026-12-10: quantile-spaced 4001-pt grid over the run's
    # STOCHASTIC s support (t=1..120; deterministic t=0 excluded), second
    # DIVIDED differences, per-run [p1,p99] resolution + min spacing.
    s_stoch = s[:, 1:].ravel()
    p1, p99 = np.quantile(s_stoch, [0.01, 0.99])
    cvx = certs.convex_grid_cert_quantile(
        f, s_stoch, run_supports=[(float(p1), float(p99))],
        grid=cfg.get("_cert_grid"))
    jen = certs.jensen_cert_with(f, s, batches=10)
    rvc = certs.rv_cert(rv_s)
    swc = certs.s_wiring_cert(cfg["u"])
    mdc = certs.metadata_cert(meta)
    cert_bundle = {"run_id": rid, "convexity": cvx, "jensen": jen,
                   "rv_dispersion": rvc, "s_wiring": swc, "metadata": mdc}

    limit = None
    if cfg["u"] == "cobb_douglas":
        s_lim = mrs.ces_s(j, a, rho=cal.RHO_LIMIT_CHECK)
        s_lim = s_lim / s_lim[:, [0]]  # same Q1 normalization (identity)
        rel = float(np.max(np.abs(s_lim - s) / s))
        limit = {"rho_probe": cal.RHO_LIMIT_CHECK,
                 "max_rel_deviation_vs_cd": rel,
                 "pass": bool(rel < 1e-6),
                 "note": "CES rho->0 must reproduce CD s=a/j (alpha=0.5)"}
        cert_bundle["cd_limit_check"] = limit

    valid = all(cert_bundle[k]["all_pass"] for k in
                ("convexity", "jensen", "rv_dispersion", "s_wiring", "metadata"))
    if limit is not None:
        valid = valid and limit["pass"]

    calibration = {"j_side": {"params": pj, "provenance": pj_prov},
                   "a_side": {"params": pa, "provenance": pa_prov},
                   "estimand": ("Colombia (committed snapshots, zero network)"
                                if cfg["j_mode"] == "colombia_committed" else
                                "Colombia (Croma API)" if cfg["j_mode"] == "colombia_croma"
                                else "SUPERSEDED non-Colombia mode (reference only)"),
                   "rho_ja": rho_prov,
                   "rho_leverage": cal.RHO_LEV,
                   "rho_ces": cal.RHO_CES if cfg["u"] == "ces" else None,
                   "rho_ces_note": cal.RHO_CES_NOTE if cfg["u"] == "ces" else None,
                   "z_constants": cfg["z_constants"],
                   "s_normalization": "per-path s_t/s0 (user Q1 ruling 4, "
                                      "2026-12-10); identity for closed-form "
                                      "(s0=1); RV/corr on as-consumed s",
                   "a_co_exposure": pa_prov.get("co_exposure"),
                   "kernel": "joint Heston, log-Euler x / moment-matched CIR v",
                   "N": kernel.N_PATHS, "W": kernel.W_STEPS, "dt": kernel.DT,
                   "seed": 42 + rid}
    stats = {"headline_corr_varZ_rvS": corr,
             "headline_label": "SIMULATION-ONLY (real-data multi-path strategy not gated)",
             "rv_s_mean": float(rv_s.mean()), "rv_s_std": float(rv_s.std()),
             "var_z_mean": float(var_z.mean()),
             "s_support": [s_lo, s_hi], "s_mean": float(s.mean()),
             "variance_swap": vswap, "validation_envelope": envelope,
             "rho_ja_used": sim["rho_ja_used"],
             "rho_ja_shrink": sim["rho_ja_shrink"]}

    (outdir / "calibration.json").write_text(json.dumps(calibration, indent=1))
    (outdir / "stats.json").write_text(json.dumps(stats, indent=1))
    (outdir / "certificates.json").write_text(json.dumps(cert_bundle, indent=1))
    np.savez_compressed(outdir / "z_paths.npz",
                        Z=Z.astype(np.float32), rv_s=rv_s, var_z=var_z)
    if limit is not None:
        (outdir / "limit_check.json").write_text(json.dumps(limit, indent=1))
    if not valid:
        reasons = [k for k in ("convexity", "jensen", "rv_dispersion",
                               "s_wiring", "metadata")
                   if not cert_bundle[k]["all_pass"]]
        if limit is not None and not limit["pass"]:
            reasons.append("cd_limit_check")
        (outdir / "REASON.json").write_text(json.dumps(
            {"run_id": rid, "status": "INVALID", "failed_certificates": reasons,
             "excluded_from_headline": True, "meta": meta}, indent=1))
    (outdir / "summary.md").write_text(_summary(cfg, meta, calibration, stats,
                                                cert_bundle, valid, limit))
    return {"run_id": rid, "dir": str(outdir), "valid": valid, "corr": corr,
            "rv_dispersion": rvc["dispersion_std_over_mean"],
            "envelope": envelope["status"],
            "a_source": pa_prov["source"],
            "limit_pass": None if limit is None else limit["pass"]}


def _summary(cfg, meta, calibration, stats, cert_bundle, valid, limit):
    cvx = cert_bundle["convexity"]
    jen = cert_bundle["jensen"]
    rvc = cert_bundle["rv_dispersion"]
    env = stats["validation_envelope"]
    zc = cfg["z_constants"]
    lines = [
        f"# Run {meta['run_id']} — {cfg['z']} / {cfg['u']} / {cfg['j_name']} x {cfg['a_name']}",
        "",
        "## Metadata",
        f"- model: {meta['model']}",
        f"- session: {meta['session']}",
        f"- date: {meta['date']}",
        f"- agent: {meta['agent']}",
        f"- run_id: {meta['run_id']} (scheme ((z*3+u)*2+j)*3+a)",
        f"- j_mode: {meta['j_mode']}",
        f"- seed: {calibration['seed']}, N={calibration['N']}, W={calibration['W']}, dt=1/12",
        "",
        "## Headline (SIMULATION-ONLY)",
        f"corr(Var Z, RV(s)) across {calibration['N']} paths = "
        f"**{stats['headline_corr_varZ_rvS']:+.4f}**",
        "",
        "Real-data multi-path strategy is not yet gated (grill R3 Q3); this "
        "number is a property of the simulated ensemble, not an empirical claim.",
        "",
        "## Canonical Z(s) (coordinator-approved, shared A/B)",
    ]
    if cfg["z"] == "firm_profit":
        lines.append(f"Pi(s) = max_{{x in [0,1]}} {{s x - (c/2) x^2}}, "
                     f"c = {zc['c']:.6f} (p95 pooled simulated s)")
    else:
        lines.append(f"V(s) = max{{1, 1 - b s* + b s}}, b = {zc.get('b', 0.8)}, "
                     f"s* = {zc['s_star']:.6f} (median pooled simulated s)")
    lines.append(f"constants source: {zc.get('source', 'unspecified')}")
    lines += [
        "",
        "## Calibration (real data = calibration + validation only)",
        f"- j ({cfg['j_name']}): {calibration['j_side']['provenance']['source']}",
    ]
    jp = calibration["j_side"]["provenance"]
    if "reason" in jp:
        lines.append(f"  - {jp['reason']}")
    for n in jp.get("notes", []):
        lines.append(f"  - {n}")
    lines.append(f"- a ({cfg['a_name']}): {calibration['a_side']['provenance']['source']}")
    for n in calibration["a_side"]["provenance"].get("notes", []):
        lines.append(f"  - {n}")
    pa = calibration["a_side"]["params"]
    pj = calibration["j_side"]["params"]
    lines += [
        "",
        "| side | mu | kappa | theta | xi | source |",
        "|---|---|---|---|---|---|",
        f"| j | {pj['mu']:.4f} | {pj['kappa']:.3f} | {pj['theta']:.6f} | {pj['xi']:.3f} | {pj['source']} |",
        f"| a | {pa['mu']:.4f} | {pa['kappa']:.3f} | {pa['theta']:.6f} | {pa['xi']:.3f} | {pa['source']} |",
        "",
        f"rho_ja = {calibration['rho_ja']['value']:.4f} "
        f"({calibration['rho_ja']['source']}), "
        f"rho_lev = {calibration['rho_leverage']} (assumed)",
    ]
    if cfg["u"] == "ces":
        lines.append(f"rho_CES = {calibration['rho_ces']} — {calibration['rho_ces_note']}")
    lines += [
        "",
        "## Certificates (Bool, LAWS.bend shape)",
        f"- z_convex_in_s: {cvx['grid'].get('type', 'uniform')} grid "
        f"[{cvx['grid']['lo']:.4f}, {cvx['grid']['hi']:.4f}] "
        f"n={cvx['grid'].get('n', cvx['grid'].get('n_unique'))}, "
        f"min d2={cvx['min_second_difference']:.3e}, "
        + (f"min in-support spacing={cvx['resolution']['min_in_support_spacing']:.3e}, "
           if cvx.get("resolution", {}).get("min_in_support_spacing") is not None else "")
        + f"all_pass={cvx['all_pass']}",
        f"- jensen_gap_nonneg: {sum(b['gap_nonneg'] for b in jen['batches'])}/10 "
        f"batches, all_pass={jen['all_pass']}",
        f"- rv_nondegenerate: std/mean={rvc['dispersion_std_over_mean']:.4f} "
        f"(>= {rvc['threshold']}), all_pass={rvc['all_pass']}",
        f"- s_from_simulated_j_a: {cert_bundle['s_wiring']['all_pass']}",
        f"- metadata_present: {cert_bundle['metadata']['all_pass']}",
    ]
    if limit is not None:
        lines.append(f"- CD/CES rho->0 limit: max rel dev "
                     f"{limit['max_rel_deviation_vs_cd']:.3e}, pass={limit['pass']}")
    lines += [
        "",
        "## Validation envelope (real anchor)",
        f"- status: {env['status']}" + (f" — {env['note']}" if "note" in env else ""),
    ]
    if "realized" in env:
        r = env["realized"]
        lines.append(
            f"- realized RV(log a) over {env['comparison_window_increments']} "
            f"increments = {r['rv_available_window']:.6f} "
            f"inside simulated [{env['sim_rv_loga_min']:.6f}, "
            f"{env['sim_rv_loga_max']:.6f}]: {env['contains_realized'][0]}")
    if "realized_s" in env:
        r = env["realized_s"]
        lines.append(
            f"- realized RV(s) over {env['n_common_months'] - 1} increments = "
            f"{r['rv_available_window']:.6f} "
            f"inside simulated [{env['sim_rv_s_range'][0]:.6f}, "
            f"{env['sim_rv_s_range'][1]:.6f}]: {env['rv_contains_realized'][0]}; "
            f"s-range containment: {env['s_range_contains_realized'][0]}")
    lines += [
        "",
        "## Variance-swap stats (simulation-only)",
        f"- fair strike K_var = {stats['variance_swap']['fair_strike_K_var']:.5f} "
        f"(annualized RV mean {stats['variance_swap']['annualized_RV_mean']:.5f})",
        f"- payoff std {stats['variance_swap']['payoff_std']:.5f}, "
        f"skew {stats['variance_swap']['payoff_skew']:+.3f}, "
        f"q05/q95 {stats['variance_swap']['payoff_q05']:+.5f}/"
        f"{stats['variance_swap']['payoff_q95']:+.5f}",
        "",
        f"## Status: {'VALID' if valid else 'INVALID — see REASON.json'}",
        "",
        "Artifacts: config.json, calibration.json, stats.json, certificates.json, "
        "z_paths.npz (Z float32, rv_s/var_z float64), s_paths.npz (s float64, "
        "(1000,121), no clip on closed-form s; for B's union pooling)"
        + (", limit_check.json" if limit is not None else "")
        + (", REASON.json" if not valid else ""),
    ]
    return "\n".join(lines) + "\n"
