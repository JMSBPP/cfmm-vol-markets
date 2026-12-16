"""
mrs.py — closed-form marginal rate of substitution s(j, a).

CES:  U(j,a) = [alpha j^rho + (1-alpha) a^rho]^(1/rho)
      s = MRS = (alpha/(1-alpha)) * (j/a)^(rho-1)
      baseline alpha = 0.5; one literature-calibrated rho = -1
      (sigma = 1/(1-rho) = 0.5; see calibrate.RHO_CES for the calibration note).

Cobb-Douglas (rho -> 0 limit of CES):
      U(j,a) = j^alpha a^(1-alpha)
      s = (alpha/(1-alpha)) * (a/j)  ->  a/j at alpha = 0.5.

Law s_from_simulated_j_a: s is computed ONLY from the simulated (j_t, a_t)
states, per path per step. CD additionally exposes the Ratio{num=a, den=j}
representation consumed by the LAWS.bend checker.
"""
import numpy as np

ALPHA = 0.5


def ces_s(j: np.ndarray, a: np.ndarray, rho: float, alpha: float = ALPHA):
    return (alpha / (1.0 - alpha)) * np.power(j / a, rho - 1.0)


def cd_s(j: np.ndarray, a: np.ndarray, alpha: float = ALPHA):
    return (alpha / (1.0 - alpha)) * (a / j)


def cd_ratio(j: np.ndarray, a: np.ndarray):
    """Ratio{num, den} form for the LAWS.s_from_simulated_j_a checker."""
    return {"num": "a", "den": "j", "value": a / j}
