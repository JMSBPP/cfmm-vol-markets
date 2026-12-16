import Base

# =============================================================================
# LAWS.bend — PERFECT_WORLD_SCENARIO / TASK ONE
# Humans write this. AI must not modify it.
# Proven in PROOF.bend via `def Laws.<name>`.
# Gate: `bend PROOF.bend` must print ALL PROOFS CHECK before committing.
# =============================================================================

# Constants
def window_len() -> Nat: 120n   # W = 10yr × 12mo
def delta_t_num() -> Nat: 1n    # Δt = 1/12 year (numerator)
def delta_t_den() -> Nat: 12n   # Δt = 1/12 year (denominator)

# -----------------------------------------------------------------------------
# Category 1 — Data constraints
# -----------------------------------------------------------------------------

# LAW: window is exactly 120 observations (10 years × 12 months)
law window_is_120:
  {window_len() == 120n : Nat}

# LAW: input series length is at least W
law series_covers_window:
  for n: Nat
  {Nat.is_ge(n, window_len()) == True{} : Bool}

# LAW: time step is monthly (1/12 year)
law delta_t_num_is_1:
  {delta_t_num() == 1n : Nat}

law delta_t_den_is_12:
  {delta_t_den() == 12n : Nat}

# -----------------------------------------------------------------------------
# Category 2 — Model mathematical invariants
# -----------------------------------------------------------------------------

# LAW: local variance is non-negative
law sigma_local_nonneg:
  for sigma: F32
  {F32.is_ge(sigma, 0.0) == True{} : Bool}

# LAW: substitution rate is strictly positive
law s_ja_pos:
  for s: F32
  {F32.is_gt(s, 0.0) == True{} : Bool}

# LAW: mean reversion speed kappa is strictly positive (guarantees convergence)
law kappa_pos:
  for kappa: F32
  {F32.is_gt(kappa, 0.0) == True{} : Bool}

# LAW: Z is convex in s_{j/a}
# Jensen: E[Z(s)] >= Z(E[s]) => hedging demand is strictly positive under uncertainty
law z_convex_in_s:
  ?TODO

# -----------------------------------------------------------------------------
# Category 3 — Experimental guarantees
# -----------------------------------------------------------------------------

# LAW: Var(Z) rises monotonically with sigma_RV — the core experimental claim
law var_z_monotone_in_sigma_rv:
  ?TODO

# LAW: parallel iterations are independent (no shared mutable state)
law iterations_independent:
  ?TODO

# LAW: each (Z, j, a, env_type) combination produces exactly one output
law one_output_per_combination:
  ?TODO

# -----------------------------------------------------------------------------
# Category 4 — Output correctness
# -----------------------------------------------------------------------------

# LAW: R2 is non-negative
law r2_nonneg:
  for r2: F32
  {F32.is_ge(r2, 0.0) == True{} : Bool}

# LAW: R2 is at most 1
law r2_lte_one:
  for r2: F32
  {F32.is_le(r2, 1.0) == True{} : Bool}

# LAW: sigma_rv series has length W
law sigma_rv_length:
  for sigma_rv: List<&1, F32>
  {Nat.is_eq(List.length(&1, F32, sigma_rv), window_len()) == True{} : Bool}

# LAW: var_Z series has length W
law var_z_length:
  for var_z: List<&1, F32>
  {Nat.is_eq(List.length(&1, F32, var_z), window_len()) == True{} : Bool}
