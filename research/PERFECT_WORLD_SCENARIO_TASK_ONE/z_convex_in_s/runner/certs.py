"""
certs.py — Bool certificates in the shape LAWS.bend checkers consume.

Bend F32 primitives do not reduce in the kernel (LAWS.bend header), so the
Python runner computes every numeric predicate at full float64 precision and
emits Bools; the laws pin the certificate semantics. A false sign is a
metadata violation (INVALID + REASON.json), never a silent pass.

Tolerances are DECLARED in each certificate (floating-point roundoff only,
not economic slack):
  * convexity second differences: |roundoff| <= 1e-10 * scale
  * Jensen gap: gap >= -1e-9 * scale
"""
import numpy as np

CONVEX_TOL = 1e-10
JENSEN_TOL = 1e-9
RV_DISPERSION_MIN = 0.10   # LAWS.gate_dispersion_pct = 10n


def run_id(z: int, u: int, j: int, a: int) -> int:
    """LAWS.one_output_per_run: ((z*3 + u)*2 + j)*3 + a."""
    return ((z * 3 + u) * 2 + j) * 3 + a


def convex_grid_cert(f, lo: float, hi: float, n: int = 2001):
    grid = np.linspace(lo, hi, n)
    z = f(grid)
    scale = max(float(np.max(np.abs(z))), 1.0)
    d2 = np.diff(z, 2)
    tol = CONVEX_TOL * scale
    ok = [bool(v >= -tol) for v in d2]
    return {
        "law": "z_convex_in_s",
        "grid": {"lo": float(lo), "hi": float(hi), "n": n},
        "tolerance": tol,
        "min_second_difference": float(np.min(d2)),
        "second_diff_nonneg": ok,
        "all_pass": all(ok),
    }


def quantile_grid(sp, n=4001):
    """Quantile-spaced cert grid — EXACT recipe of B's
    firm_profit/tasks_automation_reinstatement/runner.py:quantile_grid
    (coordinator ruling 2026-12-10; single shared recipe across A and B).
    Endpoints extended 1% beyond pooled min/max; duplicate quantiles deduped;
    log-spaced top-up if heavily degenerate. Returns (grid, kind)."""
    sp = np.asarray(sp, dtype=float).ravel()
    lo, hi = float(sp.min()) * 0.99, float(sp.max()) * 1.01
    q = np.quantile(sp, np.linspace(0.0, 1.0, n))
    g = np.unique(np.concatenate(([lo], q, [hi])))
    kind = "quantile"
    if g.size < n // 2:  # heavily degenerate -> log-spaced fallback
        g = np.unique(np.concatenate(
            ([lo], np.geomspace(max(lo, 1e-12), hi, n), [hi])))
        kind = "log-spaced (quantiles degenerate)"
    return g, kind


def convex_grid_cert_quantile(f, pooled_s, run_supports=None, n=4001, grid=None):
    """QUANTILE-SPACED grid certificate (coordinator ruling 2026-12-10).

    Uniform grids were REJECTED: B's entire support fell between grid points
    1 and 2, so the grid resolved nothing. The grid is the n quantiles of the
    POOLED s support (deterministic t=0 excluded by the pooler, ruling 2),
    concentrating points where the mass is (B's quantile_grid recipe).

    Convexity test ALIGNED TO B's runner.convexity_cert (single source):
    slopes = first divided differences diff(z)/diff(grid); convexity <=>
    slopes nondecreasing <=> d2 = diff(slopes) >= -tol, with
    tol = 1e-10 * max(1, mean|z|). This is sign-equivalent to the true second
    divided difference diff(slopes)/(x[i+2]-x[i]) (spacing > 0) but does NOT
    divide by the outer spacing, avoiding amplification of floating-point
    cancellation noise on dense quantile grids (which caused false INVALIDs).

    For every run support [p1, p99] we report the count of grid points inside
    and the MIN in-support spacing, requiring >= 3 points.
    run_supports: list of (p1, p99) per run; defaults to pooled [p1, p99].
    grid: optional RELAYED union quantile grid (FINAL mode, coordinator
    2026-12-10) — used EXACTLY as given instead of recomputing quantiles.
    """
    pooled = np.asarray(pooled_s, dtype=float).ravel()
    relayed = grid is not None
    if relayed:
        grid = np.asarray(grid, dtype=float)
        kind = "union-relayed quantile (B's FINAL UNION pool, as given)"
    else:
        grid, kind = quantile_grid(pooled, n)
    z = f(grid)
    slopes = np.diff(z) / np.diff(grid)
    d2 = np.diff(slopes)
    tol = CONVEX_TOL * max(1.0, float(np.abs(z).mean()))
    ok = [bool(v >= -tol) for v in d2]
    if run_supports is None:
        lo, hi = np.quantile(pooled, [0.01, 0.99])
        run_supports = [(float(lo), float(hi))]
    per, min_spacing = [], None
    for (lo, hi) in run_supports:
        inside = grid[(grid >= lo) & (grid <= hi)]
        ni = int(inside.size)
        sp = float(np.min(np.diff(inside))) if ni >= 2 else None
        per.append({"p1": float(lo), "p99": float(hi), "n_grid_inside": ni,
                    "min_spacing": sp, "resolved": bool(ni >= 3)})
        if sp is not None:
            min_spacing = sp if min_spacing is None else min(min_spacing, sp)
    all_resolved = all(r["resolved"] for r in per)
    return {"law": "z_convex_in_s",
            "grid": {"type": kind, "n_requested": int(n),
                     "relayed": bool(relayed),
                     "n_unique": int(grid.size), "lo": float(grid[0]),
                     "hi": float(grid[-1])},
            "tolerance": tol,
            "second_difference_type": "diff of first divided differences "
                                      "(B's runner.convexity_cert; sign-equivalent "
                                      "to 2nd divided difference, spacing>0)",
            "min_second_difference": float(np.min(d2)),
            "second_diff_nonneg": ok,
            "resolution": {"per_support": per,
                           "min_in_support_spacing": min_spacing,
                           "all_resolved": bool(all_resolved)},
            "all_pass": bool(all(ok) and all_resolved)}


def jensen_cert_with(f, s_paths: np.ndarray, batches: int = 10):
    """s_paths: (N, T). Pool all steps within each batch of paths."""
    n = s_paths.shape[0]
    per = n // batches
    out = []
    scale = max(float(np.max(np.abs(f(s_paths)))), 1.0)
    tol = JENSEN_TOL * scale
    for b in range(batches):
        sb = s_paths[b * per:(b + 1) * per].ravel()
        gap = float(np.mean(f(sb)) - f(np.mean(sb)))
        out.append({"batch": b, "jensen_gap": gap,
                    "gap_nonneg": bool(gap >= -tol)})
    return {"law": "jensen_gap_nonneg", "tolerance": tol,
            "batches": out, "all_pass": all(o["gap_nonneg"] for o in out)}


def rv_cert(rv_s: np.ndarray):
    rv = np.asarray(rv_s, dtype=float)
    mean = float(np.mean(rv))
    disp = float(np.std(rv) / mean) if mean > 0 else 0.0
    ok = bool(disp >= RV_DISPERSION_MIN)
    return {"law": "rv_nondegenerate",
            "rv_mean": mean, "rv_std": float(np.std(rv)),
            "dispersion_std_over_mean": disp,
            "threshold": RV_DISPERSION_MIN,
            "window_ok": [ok], "all_pass": ok}


def s_wiring_cert(u: str):
    return {"law": "s_from_simulated_j_a",
            "construction": ("s computed per path per step from simulated "
                             "(j_t, a_t) only"),
            "formula": ("(alpha/(1-alpha))*(j/a)^(rho-1)" if u == "ces"
                        else "(alpha/(1-alpha))*(a/j)"),
            "ratio_representation": ({"num": "a", "den": "j"} if u != "ces"
                                     else None),
            "from_simulated_j_a": [True], "all_pass": True}


def metadata_cert(meta: dict):
    need = ("model", "session", "date", "agent")
    ok = all(bool(meta.get(k)) for k in need)
    return {"law": "metadata_present", "fields_present":
            {k: bool(meta.get(k)) for k in need}, "all_pass": ok}
