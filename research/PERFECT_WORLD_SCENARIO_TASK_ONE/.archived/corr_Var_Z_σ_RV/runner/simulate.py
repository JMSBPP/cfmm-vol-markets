"""
simulate.py — Heston-type SDE simulation for PERFECT_WORLD_SCENARIO TASK ONE

Kernel (from DESCRIPTION.md):
  dZ           = i_mu(W) * Z dt + sqrt(sigma_local(s_ja)) * Z dW1
  d_sigma_local = sigma_local_mu * (sigma_local_bar - sigma_local) dt
                  + sigma_sigma_local * sqrt(sigma_local) dW2

Euler-Maruyama discretization, monthly steps (dt = 1/12).
"""
import numpy as np
from typing import Dict


def simulate_heston(
    Z0: float = 1.0,
    sigma0: float = 0.04,          # initial sigma_local (variance, not vol)
    mu: float = 0.0,               # i_mu(W): drift of Z (log-return average)
    sigma_local_mu: float = 2.0,   # kappa: mean-reversion speed
    sigma_local_bar: float = 0.04, # long-run sigma_local target
    sigma_sigma_local: float = 0.3,# vol-of-vol
    rho: float = -0.5,             # correlation W1, W2
    W: int = 120,                  # window length (months)
    M: int = 1000,                 # number of paths
    dt: float = 1 / 12,           # monthly time step
    seed: int = 42,
) -> Dict:
    """
    Returns:
        paths    : (M, W) array of Z paths
        var_Z    : (W,)  cross-sectional variance of Z across paths at each t
        sigma_rv : (W,)  realized variance of s_ja proxy = sigma_local path mean
    """
    rng = np.random.default_rng(seed)

    paths = np.zeros((M, W))
    sigma_paths = np.zeros((M, W))

    Z = np.full(M, Z0, dtype=np.float64)
    sigma = np.full(M, sigma0, dtype=np.float64)

    sqrt_dt = np.sqrt(dt)
    chol = np.array([[1.0, 0.0], [rho, np.sqrt(1 - rho**2)]])

    for t in range(W):
        paths[:, t] = Z
        sigma_paths[:, t] = sigma

        eps = rng.standard_normal((M, 2))
        corr = eps @ chol.T          # (M, 2) correlated normals
        dW1, dW2 = corr[:, 0], corr[:, 1]

        sigma_pos = np.maximum(sigma, 0.0)   # clamp: sigma_local >= 0 (LAWS.sigma_local_nonneg)
        sqrt_sigma = np.sqrt(sigma_pos)

        dZ = mu * Z * dt + sqrt_sigma * Z * sqrt_dt * dW1
        d_sigma = (sigma_local_mu * (sigma_local_bar - sigma) * dt
                   + sigma_sigma_local * sqrt_sigma * sqrt_dt * dW2)

        Z = Z + dZ
        sigma = np.maximum(sigma + d_sigma, 0.0)   # clamp

    var_Z = np.var(paths, axis=0)                       # (W,)
    sigma_rv = np.mean(sigma_paths, axis=0)             # (W,) mean realized vol

    return {
        "paths": paths.tolist(),
        "var_Z": var_Z.tolist(),
        "sigma_rv": sigma_rv.tolist(),
    }
