# Proof request — FloatingLeg window laws (realized variance re-basing)

Formalize and prove the following in Lean 4 + Mathlib. All theorems must be
`sorry`-free and axiom-clean (only `propext`, `Classical.choice`, `Quot.sound`).
This request extends the existing project
`.spec/REALIZED_VOLATILITY.lean/d9917276-397c-415e-bc84-ed728ad72ce5_aristotle/`
(run d9917276, modules `TickDualMapping`, `TickChangeOfVariable`,
`TickGSpaceControl`): reuse its `tickMap`, `vol`, `tickMap_separable`,
`xPath_lag_identity`, `xPath_closed_form`, `stepVol_of_gGain` where relevant,
but the window laws below are new and must stand on their own — the rolling
mean `i_μ` does not appear anywhere in the existing Lean.

Canonical spec: `.spec/Variance.spec/FloatingLeg.spec/FloatingLeg.md`
(formulas there are authoritative; Lean overrides prose if they conflict).

## Setup

- A tick path is `i : ℤ → ℝ` (integer seconds; values real for the idealized
  laws, integer/floored variants for the truncation laws).
- `W_day : ℕ := 86400`.
- Rolling mean, floored (deployed convention, Algebra volatility-oracle-plugin
  v2.2.0, `avgTick`):
  `i_μ(t) = ⌊(1 / W_day) * ∑_{s = t - W_day + 1}^{t} i(s)⌋`
  (real-valued mean `μ(t)` is the same expression without the floor).
- Prefix deviation sum over a half-open range `(a, b]`, `a < b`:
  `V(i; a, b) = ∑_{t = a+1}^{b} (i(t) - i_μ(t))^2`.
- Realized variance on window `W = (W_T, W_0)`, `W_0 < W_T`:
  `σ_rv(i, W) = V(i; W_0, W_T) / (W_T - W_0)`.
  Key structural fact: the summand depends on the timepoint `t` only, never on
  the window — `i_μ(t)` is window-independent.
- Warm-up divisor convention (state as a lemma about the definition, no Bessel
  correction): divisor is `W_day` when mature, `max(1, age - 1)` during warm-up.

## Theorem group 1 — half-open split exactness

For `W_0 < W_1 < W_T`, with `W = (W_T, W_0)`, `W' = (W_T, W_1)`:

1. `V(i; W_0, W_T) = V(i; W_0, W_1) + V(i; W_1, W_T)` (exact, no error term,
   because the summand is window-independent).
2. Weighted form:
   `(W_T - W_0) * σ_rv(i, W) = (W_1 - W_0) * σ_rv(i, (W_1, W_0)) + (W_T - W_1) * σ_rv(i, W')`.
3. The split fails for a window-frozen mean: exhibit `i`, `W_0 < W_1 < W_T` and
   a frozen-mean variant `σ_rv^frozen` (mean evaluated once at `W_T`) for which
   the weighted identity does NOT hold (counterexample theorem).

## Theorem group 2 — re-basing map and its under-determination

1. Solved map:
   `σ_rv(i, W') = ((W_T - W_0) * σ_rv(i, W) - V(i; W_0, W_1)) / (W_T - W_1)`.
2. Under-determination from scalars: there exist two paths `i, i'` and windows
   `W_0 < W_1 < W_T` with `σ_rv(i, W) = σ_rv(i', W)` (and equal tick cumulatives
   `∑_{t=W_0+1}^{W_T} i(t) = ∑ i'(t)`) but `σ_rv(i, W') ≠ σ_rv(i', W')`.
   Hence the map `(σ_rv(i, W), σ_K) ↦ σ_rv(i, W')` is not a function of the
   scalar pair; the prefix sum `V(i; W_0, W_1)` is necessary data.
3. Position-instance link: for the instance started at zero at position init
   `W_1`, `σ_rv(i, (t, W_1)) = V(i; W_1, t) / (t - W_1)`, and it is
   deterministically linked to the global one through shared summands:
   `V(i; W_0, t) = V(i; W_0, W_1) + (t - W_1) * σ_rv(i, (t, W_1))` for `t > W_1`.
4. Exact Chan–Golub–LeVeque transport is impossible from deployed oracle state:
   the oracle stores only `C(b) - C(a) = ∑ i(t)·dt` and
   `∑ (i(t) - i_μ(t))²·dt` with rolling `i_μ`; formalize that `∑ i(t)²` is not
   recoverable — e.g. two paths with identical stored cumulatives over a window
   but different `∑ i(t)²` (the cross-moment `∑ i(t)·i_μ(t)` is not stored).

## Theorem group 3 — truncation error bounds (deployed arithmetic)

On-chain the identities hold only up to bounded truncation: floored `i_μ`,
floored range sums, divide-before-multiply interpolation. Prove explicit bounds:

1. Mean floor: `0 ≤ μ(t) - i_μ(t) < 1`, hence per-summand deviation
   `|(i(t) - i_μ(t))² - (i(t) - μ(t))²| ≤ 2·|i(t) - μ(t)| + 1`.
2. Window aggregate: with `D = max_{t ∈ (W_0, W_T]} |i(t) - μ(t)|`,
   `|V_floor(i; W_0, W_T) - V_real(i; W_0, W_T)| ≤ (W_T - W_0)·(2D + 1)`,
   and the corresponding bound on `|σ_rv_floor - σ_rv_real| ≤ 2D + 1`.
3. Re-basing error propagation: the error of the solved map for `σ_rv(i, W')`
   computed from floored quantities is bounded by
   `((W_T - W_0)·ε_W + (W_1 - W_0)·ε_prefix) / (W_T - W_1)` where `ε_W`,
   `ε_prefix` are the per-window aggregate errors from (2); in particular the
   bound degrades as `W_T - W_1 → 0` (short remaining window amplifies error).
4. No snapshots are stored at `W_1` (design decision Q2(a)): the map is an
   approximation with the bounds above, not an equality — state this as the
   conjunction of group 2.2 (exact impossibility from scalars) and the bound.

## Deliverables

- New module(s) in `RequestProject/` (suggested: `FloatingLegWindow.lean`,
  `FloatingLegRebase.lean`, `FloatingLegTruncation.lean`), building cleanly.
- `ARISTOTLE_SUMMARY.md` listing every theorem, its statement in words, and
  confirming sorry-free / axiom-clean status.
- A Properties table update mapping each proved theorem to the LaTeX law in
  `FloatingLeg.md` it certifies (for later Plank citation).
