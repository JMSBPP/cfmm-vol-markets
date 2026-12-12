"""
kernel.py — joint Heston stochastic-volatility kernel on the (j, a) pair.

Spec (z_convex_in_s/DESCRIPTION.md):
    dx  = mu * x dt + sqrt(v) * x dW_x
    dv  = kappa * (theta - v) dt + xi * sqrt(v) dW_v
applied to BOTH series of the correlated (j, a) pair. N = 1000 paths,
W = 120 monthly steps (dt = 1/12), i.e. 121 recorded levels / 120 increments.

Brownian correlation structure (4 drivers, order [Wj_x, Wa_x, Wj_v, Wa_v]):
    corr(Wj_x, Wa_x) = rho_ja   — cross-series price correlation (calibrated
                                   from real log-increments when both sides
                                   are real; otherwise ASSUMED, documented)
    corr(Wx, Wv)     = rho_lev  — within-series leverage, assumed -0.5
    vol drivers independent across series (assumed).
If the correlation matrix is not PSD, rho_ja is shrunk toward 0 until it is
(shrinkage recorded in the calibration artifact).

Discretization:
    x: log-Euler (exact for constant v, positivity-preserving):
       x_{t+1} = x_t * exp((mu - v_t/2) dt + sqrt(v_t dt) dW_x)
    v: MOMENT-MATCHED CIR step (B's fix, coordinator 2026-12-10): exact
       conditional mean m = theta + (v-theta) e^{-kappa dt}, diffusion scale
       sqrt((1-e^{-2 kappa dt})/(2 kappa)) (-> sqrt(dt) as kappa dt -> 0),
       full-truncation floor v >= 0. Naive Euler drift goes unstable for
       large estimated kappa (~45); this scheme is stable for any kappa dt.

This fixes archive defect #1: s = MRS(j_t, a_t) is computed per path per step
from these SIMULATED states (see mrs.py); nothing else feeds s.
"""
import numpy as np

N_PATHS = 1000   # LAWS.paths_m
W_STEPS = 120    # LAWS.window_len
DT = 1.0 / 12.0


def _corr_chol(rho_ja: float, rho_lev: float):
    """Cholesky of the 4x4 driver correlation; shrink rho_ja if not PSD."""
    shrink = 0.0
    r = float(rho_ja)
    while True:
        C = np.array([
            [1.0, r,    rho_lev, 0.0],
            [r,   1.0,  0.0,     rho_lev],
            [rho_lev, 0.0, 1.0,  0.0],
            [0.0, rho_lev, 0.0,  1.0],
        ])
        try:
            L = np.linalg.cholesky(C)
            return L, r, shrink
        except np.linalg.LinAlgError:
            shrink += 0.05
            r = rho_ja * max(0.0, 1.0 - shrink)
            if shrink > 1.0:
                raise RuntimeError("correlation matrix not PSD even at rho_ja=0")


def simulate_pair(pj: dict, pa: dict, rho_ja: float, rho_lev: float = -0.5,
                  n: int = N_PATHS, w: int = W_STEPS, dt: float = DT,
                  seed: int = 42):
    """Simulate the (j, a) pair jointly. Returns dict of (n, w+1) arrays.

    pj / pa keys: mu, kappa, theta, xi, v0, x0 (all annualized except x0).
    """
    L, rho_used, shrink = _corr_chol(rho_ja, rho_lev)
    rng = np.random.default_rng(seed)
    sqrt_dt = np.sqrt(dt)

    # moment-matched CIR coefficients (exact conditional mean / variance
    # factor of the CIR transition; stable for any kappa*dt)
    def _cir_coeffs(p):
        k = float(p["kappa"])
        e1 = np.exp(-k * dt)
        e2 = np.exp(-2.0 * k * dt)
        return e1, float(np.sqrt((1.0 - e2) / (2.0 * k)))
    ej, qj = _cir_coeffs(pj)
    ea, qa = _cir_coeffs(pa)

    j = np.empty((n, w + 1)); a = np.empty((n, w + 1))
    vj = np.empty((n, w + 1)); va = np.empty((n, w + 1))
    xj = np.full(n, float(pj["x0"])); xa = np.full(n, float(pa["x0"]))
    vj_t = np.full(n, float(pj["v0"])); va_t = np.full(n, float(pa["v0"]))

    for t in range(w + 1):
        j[:, t] = xj; a[:, t] = xa
        vj[:, t] = vj_t; va[:, t] = va_t
        if t == w:
            break
        dW = rng.standard_normal((n, 4)) @ L.T
        sj = np.sqrt(np.maximum(vj_t, 0.0))
        sa = np.sqrt(np.maximum(va_t, 0.0))
        xj = xj * np.exp((pj["mu"] - 0.5 * vj_t) * dt + sj * sqrt_dt * dW[:, 0])
        xa = xa * np.exp((pa["mu"] - 0.5 * va_t) * dt + sa * sqrt_dt * dW[:, 1])
        vj_t = np.maximum(pj["theta"] + (vj_t - pj["theta"]) * ej
                          + pj["xi"] * sj * qj * dW[:, 2], 0.0)
        va_t = np.maximum(pa["theta"] + (va_t - pa["theta"]) * ea
                          + pa["xi"] * sa * qa * dW[:, 3], 0.0)

    return {"j": j, "a": a, "vj": vj, "va": va,
            "rho_ja_used": rho_used, "rho_ja_shrink": shrink}
