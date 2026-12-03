"""
models.py — Hendry taxonomy model fitting for PERFECT_WORLD_SCENARIO TASK ONE

Fits one of:
  Static | DifferencedData | LeadingIndicator | FDL | HECK | GECK

Returns: { R2, AIC, BIC, extras }
"""
import numpy as np
from typing import Dict, Any


def _ols_stats(y: np.ndarray, X: np.ndarray) -> Dict[str, Any]:
    """OLS via numpy, returns R2, AIC, BIC."""
    n, k = X.shape
    beta, res, _, _ = np.linalg.lstsq(X, y, rcond=None)
    y_hat = X @ beta
    ss_res = np.sum((y - y_hat) ** 2)
    ss_tot = np.sum((y - np.mean(y)) ** 2)
    r2 = float(1 - ss_res / ss_tot) if ss_tot > 0 else 0.0
    r2 = max(0.0, min(1.0, r2))          # clamp [0,1] — LAWS.r2_nonneg, r2_lte_one
    sigma2 = ss_res / max(n - k, 1)
    log_lik = -0.5 * n * (np.log(2 * np.pi * sigma2) + 1)
    aic = float(-2 * log_lik + 2 * k)
    bic = float(-2 * log_lik + k * np.log(n))
    return {"R2": r2, "AIC": aic, "BIC": bic, "beta": beta}  # keep as ndarray for callers


def fit_model(
    env_type: str,
    Z: np.ndarray,
    s_ja: np.ndarray,
    lag_order: int = 3,
    lead_k: int = 1,
) -> Dict[str, Any]:
    """
    Fit a Hendry taxonomy model of Z on s_ja.

    Args:
        env_type  : one of Static | DifferencedData | LeadingIndicator |
                    CommonFactor | FDL | HECK | GECK
        Z         : (W,) array — optimization target
        s_ja      : (W,) array — substitution rate proxy
        lag_order : K for FDL/HECK/GECK
        lead_k    : k for LeadingIndicator

    Returns:
        { R2, AIC, BIC, extras }
    """
    n = len(Z)
    ones = np.ones(n)

    if env_type == "Static":
        X = np.column_stack([ones, s_ja])
        stats = _ols_stats(Z, X)
        return {**stats, "extras": {}}

    elif env_type == "DifferencedData":
        dZ = np.diff(Z)
        ds = np.diff(s_ja)
        X = np.column_stack([ones[1:], ds])
        stats = _ols_stats(dZ, X)
        return {**stats, "extras": {}}

    elif env_type == "LeadingIndicator":
        k = min(lead_k, n - 1)
        y = Z[k:]
        X = np.column_stack([ones[k:], s_ja[: n - k]])
        stats = _ols_stats(y, X)
        return {**stats, "extras": {"lead_k": k}}

    elif env_type == "FDL":
        K = min(lag_order, n - 2)
        y = Z[K:]
        cols = [ones[K:]]
        for lag in range(K + 1):
            cols.append(s_ja[K - lag : n - lag])
        X = np.column_stack(cols)
        stats = _ols_stats(y, X)
        beta = stats.pop("beta")
        return {**stats, "extras": {"beta_profile": beta[1:].tolist(), "beta0": float(beta[0])}}

    elif env_type in ("HECK", "GECK"):
        K = min(lag_order, n - 2)
        dZ = np.diff(Z)
        ds = np.diff(s_ja)
        # ECM: ΔZ_t = α*(Z_{t-1} - γ*s_{t-1}) + β*Δs_t + ε
        ecm_term = Z[K : n - 1] - s_ja[K : n - 1]   # homogeneous (HECK: γ=1)
        n_obs = n - 1 - K
        y = dZ[K:]
        intercept = np.ones(n_obs)
        ecm_col = ecm_term[:n_obs]
        ds_col = ds[K:K + n_obs]
        cols = [intercept, ecm_col, ds_col]
        for lag in range(1, K + 1):
            lag_col = dZ[K - lag: K - lag + n_obs]
            cols.append(lag_col)
        X = np.column_stack(cols)
        stats = _ols_stats(y, X)
        beta = stats.pop("beta")
        alpha = float(beta[1])
        if env_type == "GECK":
            gamma = float(np.cov(Z[1:], s_ja[1:])[0, 1] / np.var(s_ja[1:]))
            return {**stats, "extras": {"alpha": alpha, "coint_rank": 1, "gamma": gamma}}
        return {**stats, "extras": {"alpha": alpha, "coint_rank": 1}}

    elif env_type == "CommonFactor":
        # Factor: common AR(1) latent factor extracted by average
        factor = (Z + s_ja) / 2
        X = np.column_stack([ones, factor])
        stats = _ols_stats(Z, X)
        beta = stats.pop("beta")
        return {**stats, "extras": {"loadings": beta[1:].tolist()}}

    else:
        raise ValueError(f"Unknown env_type: {env_type}")
