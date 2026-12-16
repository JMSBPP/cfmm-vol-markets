"""
z_funcs.py — CANONICAL convex Z(s) maps (coordinator-approved, shared A/B).

Adopted IDENTICALLY by subagents A and B so certificates are comparable:

firm_profit:  Pi(s) = max_{x in [0,1]} { s*x - (c/2) x^2 }
    Closed form: x* = min(s/c, 1) (x* = 0 for s <= 0), so
        Pi(s) = s^2 / (2c)   for 0 <= s <= c
        Pi(s) = s - c/2      for s > c
    Convex (quadratic joined C^1 to affine), U-agnostic.
    c = p95 of the POOLED simulated s for that Z (pooling across that Z's
    U-variants and j/a pairs, simulated paths only). Constant is piloted by
    subagent B and relayed verbatim by the coordinator — A does not
    independently re-pilot for final runs.

worker_income: V(s) = max{ 1, 1 - b*s* + b*s }
    Fixed slope b = 0.8; s* = median of the pooled simulated s for that Z.
    Kink at s* BY CONSTRUCTION (the rejected hard-coded-kink variant is not
    used). stay(s) = 1, switch(s) = 1 - b s* + b s. Convex (max of affine).

Constants live in each run's config.json ("z_constants") and in the Z-level
calibration doc; they are simulation-derived, never real-data fitted.
"""
import numpy as np

B_SLOPE = 0.8  # canonical fixed slope for worker V


def make_profit(c: float):
    c = float(c)
    if c <= 0:
        raise ValueError("c must be positive")

    def profit(s):
        s = np.asarray(s, dtype=np.float64)
        xstar = np.clip(s / c, 0.0, 1.0)
        return s * xstar - 0.5 * c * xstar ** 2

    return profit


def make_worker(s_star: float, b: float = B_SLOPE):
    s_star = float(s_star)
    intercept = 1.0 - b * s_star

    def worker(s):
        s = np.asarray(s, dtype=np.float64)
        return np.maximum(1.0, intercept + b * s)

    return worker


def make_z(z: str, constants: dict):
    """constants: {"c": ..., "s_star": ..., "b": 0.8, "source": ...}"""
    if z == "firm_profit":
        return make_profit(constants["c"])
    if z == "worker_income":
        return make_worker(constants["s_star"], constants.get("b", B_SLOPE))
    raise ValueError(z)
