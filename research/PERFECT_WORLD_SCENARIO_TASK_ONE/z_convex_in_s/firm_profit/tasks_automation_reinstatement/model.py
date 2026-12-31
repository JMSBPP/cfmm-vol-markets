"""AR(2022)-style task economy: numeric equilibrium + numeric MRS.

Acemoglu, D. & Restrepo, P. (2022). "Tasks, Automation, and the Rise in US Wage
Inequality." Econometrica 90(5), 1973-2016.  (Task-content framework; see also
Acemoglu & Restrepo 2018, AER 108(6), 1488-1542, for the comparative-advantage
task allocation this solver implements.)

Model (per DESCRIPTION.md in this directory)
--------------------------------------------
Tasks x in [N-1, N], unit measure.  CES aggregator over tasks with elasticity
sigma:  Y = ( int y(x)^((sigma-1)/sigma) dx )^(sigma/(sigma-1)).

  * Reinstatement margin:   N(a)   = 1 + nu*a          (new tasks at the top)
  * Automation frontier:    theta(a) = (N-1) + phi*a   (tasks [N-1, theta]
    technically automatable; a in (0,1) ~ automation intensity / share)
  * Comparative advantage:  psi_L(x) = 1,
    psi_K(x) = gamma(x) = gamma0 * exp(-lambda*x),  lambda > 0, anchored at
    x=0 (NOT at N-1): the window [N-1, N] slides along a fixed gamma(.) as N
    rises, so reinstatement brings in labor-intensive tasks at the top and
    drops capital-intensive tasks at the bottom (AR2018/2022 structure).
    Anchoring gamma at N-1 would make reinstatement a pure translation with
    zero factor content (caught by validation V5).
  * Capital rental R exogenous (small open economy in capital); wage W
    endogenous from labor-market clearing L = j (mapping documented per pair).
  * Cost-minimizing allocation: task x produced by capital iff
    R/gamma(x) < W, i.e. x < x~(W) = N-1 + ln(gamma0*W/R)/lambda,
    clipped to [N-1, theta(a)]  (automation constraint).
  * Task prices p(x) = R/gamma(x) for x < x~, else W.  Expenditure E = 1
    (numeraire): price index P^(1-sigma) = int p(x)^(1-sigma) dx, real output
    U(j,a) = Y = 1/P.  Labor demand Ld(W) = (N-x~) / (W^sigma * P^(1-sigma)).
  * Equilibrium wage: root of Ld(W) = j  (strictly decreasing in W -> unique;
    bracketed bisection on ln W, vectorized over paths).

s = MRS = U_j / U_a by central finite differences of the numerically solved
U (no closed form for the constrained task economy).  All solves are
vectorized over the path dimension with numpy.

Limit used for validation (see validate.py): lambda -> 0 with the automation
measure b = phi*a fixed collapses the economy to TWO BLOCKS (capital block of
measure b at unit cost c_K = R/gamma0, labor block of measure 1-b at cost W)
-> a standard two-factor CES equilibrium in (L, effective capital) with
elasticity sigma and shares (b, 1-b), which has a closed form for sigma=0.5
(quadratic in sqrt(W)) and sigma=1 (Cobb-Douglas).
"""
from __future__ import annotations

import numpy as np

# --- baseline structural parameters (ASSUMED where flagged in DESCRIPTION) ---
SIGMA = 0.5     # task elasticity; assumed, motivated by K-L elasticity lit 0.4-0.6
LAMBDA = 0.5    # comparative-advantage slope (assumed; tuned so the automation
                # constraint binds across the whole support box -> U_a > 0)
GAMMA0 = 4.0    # capital productivity at x=0 (assumed; same tuning)
RENTAL = 1.0    # exogenous capital rental R (assumed numeraire)
PHI = 1.0       # displacement intensity: automatable measure = phi*a (assumed)
NU = 0.5        # reinstatement intensity: N = 1 + nu*a (assumed)
A_CLIP = (1e-3, 0.98)   # keep automatable measure phi*a inside (0,1)

# Economic domain ("automation regime"): the support box on which the
# automation constraint binds everywhere (d = phi*a), so U_a > 0 and
# s = MRS > 0.  Outside it the cost-minimizing margin is interior and
# reinstatement dominates (U_a <= 0); runs clip (j,a) into this box and
# report the clipped fraction.  See validate.py V5.
SUPPORT_J = (0.6, 1.4)
SUPPORT_A = (0.05, 0.5)

_BISECT_ITERS = 50
_U_LO, _U_HI = -18.0, 18.0   # bracket on ln W


def _price_index_pow(u: np.ndarray, d: np.ndarray, n0: np.ndarray,
                     sigma: float, gamma0: float, lam: float, rental: float):
    """P^(1-sigma) given ln W = u, automated measure d = x~-(N-1), n0 = N-1.

    int_{n0}^{n0+d} (R/gamma0)^(1-sigma) e^{lambda(1-sigma) x} dx
      + W^(1-sigma) * (1 - d)
    """
    if abs(sigma - 1.0) < 1e-12:
        # sigma = 1: ln P = d*ln(R/gamma0) + lam*((n0+d)^2 - n0^2)/2 + (1-d)*u
        lnp = (d * np.log(rental / gamma0)
               + lam * ((n0 + d) ** 2 - n0 ** 2) / 2.0 + (1.0 - d) * u)
        return np.exp(lnp)  # P itself (1-sigma -> 0 branch)
    r = 1.0 - sigma
    if lam <= 0.0:
        ik = d * (rental / gamma0) ** r
    else:
        ik = ((rental / gamma0) ** r
              * (np.expm1(lam * r * (n0 + d)) - np.expm1(lam * r * n0))
              / (lam * r))
    return ik + np.exp(r * u) * (1.0 - d)


def solve_wage(j: np.ndarray, a: np.ndarray, sigma: float = SIGMA,
               lam: float = LAMBDA, gamma0: float = GAMMA0,
               rental: float = RENTAL, phi: float = PHI, nu: float = NU,
               iters: int = _BISECT_ITERS):
    """Vectorized bracketed bisection for the equilibrium ln W.

    j, a: broadcastable arrays (labor supply / automation intensity).
    Returns (u=ln W, d=automated measure at solution, residual |Ld-L|).
    """
    j = np.asarray(j, dtype=float)
    a = np.clip(np.asarray(a, dtype=float), *A_CLIP)
    b = phi * a                       # automatable measure
    n0 = nu * a                       # N-1 (window slides with reinstatement)
    lo = np.full_like(j, _U_LO)
    hi = np.full_like(j, _U_HI)

    def ld(u):
        # absolute margin x~ = ln(gamma0*W/R)/lam; d = clip(x~ - n0, 0, b)
        if lam <= 0.0:
            d = np.where(gamma0 * np.exp(u) > rental, b, 0.0)
        else:
            d = np.clip(np.log(gamma0 / rental) / lam + u / lam - n0, 0.0, b)
        ppow = _price_index_pow(u, d, n0, sigma, gamma0, lam, rental)
        if abs(sigma - 1.0) < 1e-12:
            # sigma=1: P^(sigma-1)=1, W^(-sigma)=1/W  -> Ld=(1-d)/W
            return (1.0 - d) / np.exp(u), d
        return (1.0 - d) / (np.exp(sigma * u) * ppow), d

    for _ in range(iters):
        mid = 0.5 * (lo + hi)
        val, _d = ld(mid)
        excess = val > j              # Ld > L -> wage too low -> raise lo
        lo = np.where(excess, mid, lo)
        hi = np.where(excess, hi, mid)
    u = 0.5 * (lo + hi)
    val, d = ld(u)
    return u, d, np.abs(val - j)


def output(j: np.ndarray, a: np.ndarray, **kw):
    """U(j,a) = equilibrium real output Y = 1/P (expenditure numeraire E=1)."""
    sigma = kw.get("sigma", SIGMA)
    nu = kw.get("nu", NU)
    u, d, _res = solve_wage(j, a, **kw)
    n0 = nu * np.clip(np.asarray(a, dtype=float), *A_CLIP)
    ppow = _price_index_pow(u, d, n0, sigma, kw.get("gamma0", GAMMA0),
                            kw.get("lam", LAMBDA), kw.get("rental", RENTAL))
    if abs(sigma - 1.0) < 1e-12:
        return 1.0 / ppow
    return ppow ** (-1.0 / (1.0 - sigma))


def wage(j: np.ndarray, a: np.ndarray, **kw):
    u, _d, _r = solve_wage(j, a, **kw)
    return np.exp(u)


def labor_share(j: np.ndarray, a: np.ndarray, **kw):
    """Labor income share of nominal output: W*L/(P*Y) = W*L/E = W*j (E=1)."""
    u, _d, _res = solve_wage(j, a, **kw)
    return np.exp(u) * np.asarray(j, dtype=float)


def mrs(j: np.ndarray, a: np.ndarray, hj_rel: float = 1e-4,
        ha_rel: float = 1e-4, **kw):
    """s = U_j / U_a by central finite differences of the numeric equilibrium.

    j, a broadcastable; returns s with the broadcast shape.  Steps are
    relative (hj = hj_rel*j, ha = ha_rel*a) so accuracy is scale-free.
    """
    j = np.asarray(j, dtype=float)
    a = np.clip(np.asarray(a, dtype=float), *A_CLIP)
    hj = hj_rel * np.maximum(j, 1e-6)
    ha = ha_rel * np.maximum(a, 1e-6)
    uj = (output(j + hj, a, **kw) - output(j - hj, a, **kw)) / (2.0 * hj)
    ua = (output(j, a + ha, **kw) - output(j, a - ha, **kw)) / (2.0 * ha)
    return uj / ua


# ---------------- closed forms for the lambda=0 CES/CD limit ----------------

def ces_limit_output(j: np.ndarray, a: np.ndarray, sigma: float = SIGMA,
                     gamma0: float = GAMMA0, rental: float = RENTAL,
                     phi: float = PHI, nu: float = NU):
    """Closed-form U in the no-comparative-advantage limit lam=0.

    Two blocks: capital measure b=phi*a at unit cost cK=R/gamma0, labor
    measure m=1-b at cost W.  E=1:  L = m/(W^sigma * Q),  Q = P^(1-sigma)
    = b*cK^(1-sigma) + m*W^(1-sigma),  U = Q^(-1/(1-sigma)).
    Market clearing:  b*cK^(1-sigma)*W^sigma + m*W = m/L.
    sigma=0.5 -> quadratic in sqrt(W);  sigma=1 -> W = m/L (CD).
    """
    j = np.asarray(j, dtype=float)
    a = np.clip(np.asarray(a, dtype=float), *A_CLIP)
    b = phi * a
    m = 1.0 - b
    ck = rental / gamma0
    if abs(sigma - 1.0) < 1e-12:
        w = m / j
        p = ck ** b * w ** m
        return 1.0 / p
    r = 1.0 - sigma
    if abs(sigma - 0.5) < 1e-12:
        # m*w + b*sqrt(ck)*sqrt(w) - m/j = 0  in z=sqrt(w)
        aa = m
        bb = b * np.sqrt(ck)
        cc = -m / j
        z = (-bb + np.sqrt(bb * bb - 4.0 * aa * cc)) / (2.0 * aa)
        w = z * z
        q = b * np.sqrt(ck) + m * z
        return q ** (-2.0)
    # general sigma: still needs a root; used only via sigma in {0.5, 1} here
    raise ValueError("closed form implemented for sigma in {0.5, 1.0}")


def ces_limit_mrs(j: np.ndarray, a: np.ndarray, sigma: float = SIGMA,
                  gamma0: float = GAMMA0, rental: float = RENTAL,
                  phi: float = PHI, nu: float = NU, h: float = 1e-6):
    """FD MRS of the closed-form limit U (for cross-checking the pipeline)."""
    f = lambda jj, aa: ces_limit_output(jj, aa, sigma, gamma0, rental, phi, nu)
    hj, ha = h * np.maximum(j, 1e-6), h * np.maximum(a, 1e-6)
    return ((f(j + hj, a) - f(j - hj, a)) / (2 * hj)) / \
           ((f(j, a + ha) - f(j, a - ha)) / (2 * ha))
