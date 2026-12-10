import Base

# =============================================================================
# LAWS.bend — z_convex_in_s  (successor to corr_Var_Z_σ_RV, archived 2026-12-03)
# Roster dictated & approved by the maintainer in the grill session of
# 2026-12-03 (round 3, Q5). Humans write this. AI must not modify it.
# Proven in PROOF.bend via `def Laws.<name>`.
# Gate: `bend PROOF.bend` must print ALL PROOFS CHECK before committing
# any run output.
#
# SEMANTICS. Bend's F32 primitives do not reduce in the kernel, so numeric
# predicates (second differences >= 0, Jensen gap >= 0, std/mean >= 10%) are
# computed by the runner at full precision and EMITTED as Bool certificates.
# The laws below pin the certificate semantics: all-pass aggregation, boundary
# rejection, and the s-wiring. PROOF.bend discharges them by computation.
# Runner obligation: emit truthful certificates; a run whose certificate fails
# any checker is INVALID (REASON.json) and cannot enter summary.md's headline
# table. Emitting a false sign is a metadata violation.
# The archived monotonicity/independence ?TODO laws are formally dropped:
# they belonged to the dead architecture (see ../.archived/.../REASON.json).
# =============================================================================

# Constants (documentation for the runner; window 2016-10 .. 2026-09)
def window_len() -> Nat: 120n      # W: monthly, no backfill
def paths_m() -> Nat: 1000n        # N simulated paths per run
def gate_dispersion_pct() -> Nat: 10n  # cross-path std(RV)/mean(RV) >= 10%

# Boolean helpers
def bool_and(a: Bool, b: Bool) -> Bool:
  match a:
    case True{}: b
    case False{}: False{}

def bool_not(a: Bool) -> Bool:
  match a:
    case True{}: False{}
    case False{}: True{}

def all_true(xs: List<Bool>) -> Bool:
  match xs:
    case Nil{}: True{}
    case Con{h, t}: bool_and(h, all_true(t))

# (1) Convexity certificate: signs of Z's second differences on the s-grid.
#     U-agnostic: emitted once per Z, reused across every U form.
def convex_cert(d2_nonneg: List<Bool>) -> Bool:
  all_true(d2_nonneg)

# (2) Jensen certificate: per-path-batch signs of E[Z(s)] - Z(E[s]).
def jensen_cert(gap_nonneg: List<Bool>) -> Bool:
  all_true(gap_nonneg)

# (3) Dispersion certificate: per-window pass flags of std(RV)/mean(RV) >= 10%.
def rv_cert(window_ok: List<Bool>) -> Bool:
  all_true(window_ok)

# (4) s wiring: s is the MRS of simulated (j,a) — never an exogenous state.
#     Pinned at the Cobb-Douglas alpha=0.5 baseline: s = a/j, represented
#     exactly as the ratio (num=a, den=j). CES / tasks_automation_reinstatement
#     MRS formulas live in their DESCRIPTION.md; the runner must derive s
#     from simulated j,a pathwise, with no other input.
type Ratio is Data:
  Ratio{num: Nat, den: Nat}

def s_of(+j: Nat, +a: Nat) -> Ratio:
  Ratio{a, j}

# (5) One output per run: run keys encode to distinct output ids.
#     Mixed-radix key: z (2) x u (3) x j (2) x a (3).
def run_id(+z: Nat, +u: Nat, +j: Nat, +a: Nat) -> Nat:
  (((((z * 3n) + u) * 2n) + j) * 3n + a : Nat)

# (6) Metadata: every artifact carries model/session/date/agent presence flags.
type Meta is Data:
  Meta{model: Bool, session: Bool, date: Bool, agent: Bool}

def meta_ok(m: Meta) -> Bool:
  match m:
    case Meta{m1, s1, d1, a1}:
      bool_and(m1, bool_and(s1, bool_and(d1, a1)))

# -----------------------------------------------------------------------------
# The six laws
# -----------------------------------------------------------------------------

# LAW: the convexity checker accepts an all-nonneg grid and rejects one dip.
law z_convex_in_s:
  {bool_and(convex_cert([True{}, True{}, True{}]),
            bool_not(convex_cert([True{}, False{}, True{}]))) == True{} : Bool}

# LAW: the Jensen checker accepts all-nonneg gaps and rejects one negative gap.
law jensen_gap_nonneg:
  {bool_and(jensen_cert([True{}, True{}]),
            bool_not(jensen_cert([True{}, False{}]))) == True{} : Bool}

# LAW: the dispersion checker accepts all-pass windows and rejects one failure.
law rv_nondegenerate:
  {bool_and(rv_cert([True{}, True{}, True{}]),
            bool_not(rv_cert([True{}, True{}, False{}]))) == True{} : Bool}

# LAW: s is computed from (j,a) by the MRS formula — the archive-killer.
law s_from_simulated_j_a:
  for j: Nat
  for a: Nat
  {s_of(j, a) == Ratio{a, j} : Ratio}

# LAW: distinct run keys map to distinct output ids (adjacent-key separation;
#      full 36-key injectivity is a runner obligation checked before commit).
law one_output_per_run:
  {bool_and(bool_not(Nat.is_eq(run_id(0n, 0n, 0n, 0n), run_id(0n, 0n, 0n, 1n))),
            bool_not(Nat.is_eq(run_id(0n, 0n, 0n, 0n), run_id(1n, 0n, 0n, 0n)))) == True{} : Bool}

# LAW: metadata checker accepts a complete block and rejects a missing session.
law metadata_present:
  {bool_and(meta_ok(Meta{True{}, True{}, True{}, True{}}),
            bool_not(meta_ok(Meta{True{}, False{}, True{}, True{}}))) == True{} : Bool}