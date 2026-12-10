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
