"""Heston kernel for correlated (j, a) log-levels.

Per shared DESCRIPTION.md:
  dx = mu*x dt + sqrt(v)*x dW1   (here simulated in logs: dln x = (mu - v/2)dt
                                  + sqrt(v) dW1, x = exp(ln x) > 0)
  dv = kappa*(theta - v)dt + xi*sqrt(v) dW2

Discretization (monthly, dt = 1/12):
  * log-level: exact GBM step given v_t.
  * variance: moment-matched CIR step — conditional mean EXACT:
        E[v_{t+1}|v_t] = theta + (v_t - theta)*exp(-kappa*dt)
        Var[v_{t+1}|v_t] ~= v_t * xi^2 * (1 - exp(-2*kappa*dt)) / (2*kappa)
    full truncation v <- max(v, 0).  Stable for large kappa (estimated kappa
    reaches ~45/yr-month for FRED j series; naive Euler would overshoot).
  * corr(dW1_j, dW1_a) = rho_ja (calibrated); leverage rho_lev = 0 ASSUMED;
    vol shocks independent across series and of level shocks.

N paths x 121 monthly LEVELS t=0..120 = W=120 monthly INCREMENTS.
LAWS.bend window_len()=120 counts INCREMENTS (coordinator ruling 2026-12-10,
matching subagent A and the archived law sigma_rv_length==W).  RV sums 120
squared log-increments per path.
"""
from __future__ import annotations

import numpy as np

N_PATHS = 1000
W_INCREMENTS = 120            # LAWS.bend window_len()
W_LEVELS = W_INCREMENTS + 1   # 121 levels t=0..120 (t=0 deterministic initial)
DT = 1.0 / 12.0


def simulate_pair(pj: dict, pa: dict, rho_ja: float, seed: int,
                  n: int = N_PATHS, w: int = W_LEVELS, dt: float = DT):
    """Simulate (j, a) level paths.  j starts at 1.0 (normalized index);
    a starts at pa['a0'].  Returns (j, a) arrays (n, w)."""
    rng = np.random.default_rng(seed)
    lj = np.zeros(n)
    la = np.full(n, np.log(pa["a0"]))
    vj = np.full(n, pj["v0"])
    va = np.full(n, pa["v0"])
    J = np.empty((n, w)); A = np.empty((n, w))
    J[:, 0] = 1.0; A[:, 0] = pa["a0"]

    ej = np.exp(-pj["kappa"] * dt)
    ea = np.exp(-pa["kappa"] * dt)
    sj = np.sqrt((1.0 - ej * ej) / (2.0 * pj["kappa"])) * pj["xi"]
    sa = np.sqrt((1.0 - ea * ea) / (2.0 * pa["kappa"])) * pa["xi"]
    r = float(np.clip(rho_ja, -0.999, 0.999))
    rc = np.sqrt(1.0 - r * r)

    for t in range(1, w):
        z1j = rng.standard_normal(n)
        z1a = r * z1j + rc * rng.standard_normal(n)
        z2j = rng.standard_normal(n)
        z2a = rng.standard_normal(n)
        vjp = np.maximum(vj, 0.0)
        vap = np.maximum(va, 0.0)
        lj += (pj["mu"] - 0.5 * vjp) * dt + np.sqrt(vjp * dt) * z1j
        la += (pa["mu"] - 0.5 * vap) * dt + np.sqrt(vap * dt) * z1a
        vj = pj["theta"] + (vj - pj["theta"]) * ej + sj * np.sqrt(vjp) * z2j
        va = pa["theta"] + (va - pa["theta"]) * ea + sa * np.sqrt(vap) * z2a
        vj = np.maximum(vj, 0.0)
        va = np.maximum(va, 0.0)
        J[:, t] = np.exp(lj)
        A[:, t] = np.exp(la)
    return J, A
