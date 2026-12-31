# Design rationale — retired κ*/IVT control layer (run ad1c3b4c)

Appendix to the Aristotle runs in this directory. The κ layer of run
`ad1c3b4c-d1bc-49d4-b32a-a568e6d09a44` (`RequestProject/TickControlLayer.lean`) is
**superseded** by the constructive g-space control of run
`d9917276-397c-415e-bc84-ed728ad72ce5` (`RequestProject/TickGSpaceControl.lean`).
Nothing downstream should cite the κ layer for the forge schedule; the rigidity /
no-go theorems below remain load-bearing as *design rationale*.

## What the κ layer proved (ad1c3b4c, sorry-free but nonconstructive)

All paths relative to `ad1c3b4c-d1bc-49d4-b32a-a568e6d09a44_aristotle/RequestProject/TickControlLayer.lean`:

- `tickRec D S ε i0 κ` — diffusion-shaped Euler scheme
  `i_j = i_{j-1} + κ·D(i_{j-1}) + S(i_{j-1})·ε_j`, with a single scalar κ
  multiplying the drift; the shock coefficient stays exactly `σ(i_{j-1})·√d̄t`
  (`tickRec_diffusion_profile`, `forgePath_diffusion_coeff`).
- `exists_kappa_of_bounds` (L169) — for any fixed shock stream, if the drift
  increment is bounded below by `d₀ > 0` and the diffusion increment by `Sm`,
  some κ in the explicit bracket `[kappaLower, kappaUpper]` (L154/L158,
  closed-form in the shock stream) hits the terminal tick. The root comes from
  the **intermediate value theorem** (`tickRec_continuous` + two-sided bounds
  `tickRec_lower_bound`/`tickRec_upper_bound`); the bracket makes bisection
  possible, but the witness itself is extracted with **`Classical.choose`**
  (`kappaStar`, L515: `(P.exists_kappa ε).choose`).
- `exists_kappa_model` (L421) — instantiation to the md coefficients on the tick
  bucket `[i_l, i_u]`, under β>0, d̄t>0, N≥1 and flow-drift-dominates-convexity
  at the lower tick.
- `tickRec_endpoint_strictMono` (L238) / `kappa_unique` (L276) — κ ↦ i_N(κ)
  strictly increasing under a step-size monotonicity condition, so κ* is unique.
- `forgePath_vol_terminal` (L535), `forgeEvaluationOrder_spec` (L608) — the
  emitted history realizes σ̄, with consumer order ε → solve κ* → emit {i_j}.

## Why it was retired

1. **Nonconstructive witness.** κ* exists by IVT and is *selected* by
   `Classical.choose`; there is no closed-form expression for it. An on-chain /
   cron consumer cannot evaluate it in one pass — it would need a numerical
   root-find (bisection on the bracket) per shock stream, with iteration-count
   and convergence side conditions that were never proved.
2. **Extra hypotheses.** Existence needs a positive lower bound on the drift
   increment and (for the model instantiation) flow drift dominating the
   convexity correction at the lower tick; uniqueness needs a step-size
   condition. The g-space construction needs only β>0, d̄t>0, σ̄>0, N≥1
   (`GParams`, TickGSpaceControl.lean L72; jointly satisfiable by
   `exampleParams`, L362).
3. **Superseded by a closed form.** In the transformed variable
   `x = g(i) = exp(β i)` the terminal pin is solved *algebraically*:
   `A = exp(lnGainA)` with
   `lnGainA = ((α − ln σ̄ − β i₀) − Σ_{j=1}^{N} b_j ε_j)/N`
   (`lnGainA`, TickGSpaceControl.lean L118), `B_j(u) = exp(b_j·u)` (L128),
   `x_j = A·x_{j-1}·B_j(ε_j)`. The shock stream enters only through the finite
   sum `shockSum` (L108) — plain arithmetic in `(α, β, σ̄, i₀, N, b, ε)`,
   cron-computable in one pass, no root-finding, no `Classical.choose` anywhere
   in the module.
4. **Stronger, per-stream guarantee.** The terminal pin holds for **every**
   realized shock stream, in all four forms: `xPath_terminal` (L209,
   x_N = e^α/σ̄), `yOut_terminal` (L305, y_N = ln σ̄), `vol_terminal` (L311,
   σ(i_N) = σ̄), `iPath_terminal` (L316, i_N = (α − ln σ̄)/β); plus the closed
   form `xPath_closed_form` (L166) and the algebraic characterisation
   `gainA_pow_spec` (L189, A^N·x₀·exp(Σ b ε) = e^α/σ̄). Forge order is
   ε → (A,B) → {x_j} → {i_j} (`forgeEvaluationOrder_spec`, L342).

Both runs are sorry-free and axiom-clean in the Lean sense (only `propext`,
`Classical.choice`, `Quot.sound`); "nonconstructive" here means the κ witness
is a `Classical.choose` extraction with no evaluatable closed form, not an
axiom violation.

## What stays: rigidity / no-go theorems as design rationale

These justify why the **multiplicative** composition (quotients of √p) was
*necessary*, not merely convenient. Canonical statements live in
`d9917276-397c-415e-bc84-ed728ad72ce5_aristotle/RequestProject/TickDualMapping.lean`
(original run: `725ab343-f4a2-4e07-9c48-2f88146bf985`):

- `affineComposition_rigidity` (L53) — a non-constant g with
  `g(x−y) = c₁·g(x) + c₂·g(y) + c₃` forces `c₁=1, c₂=−1, c₃=g(0)` and g
  additive: inside the affine class of inner compositions there is no genuine
  change of variable at all (`ln` was never going to work there).
- `affineComposition_forces_affine` (L93) — under continuity, such a g must be
  affine.
- `tickMap_no_affineComposition` (L227) — `exp(β·)` admits **no** affine inner
  composition for β ≠ 0: leaving the affine class was necessary.
- `dualSolution_unique` (L176) — any positive solution of the dual
  requirements equals `exp(β·)`; `isDualSolution_op_eq_div` (L184) — its
  composition is forced to be division; `mulSeparable_unique` (L195) — even
  separability alone forces an exponential among positive continuous g.

Together: the multiplicative g-space recursion is the *unique* separable
change of variable, and the closed-form g-space control is its constructive
realization. The κ/IVT layer is kept in the archive only as the historical
first attempt; do not migrate its formulas into the specs.

<!-- Migration of the surviving laws into LaTeX: .spec/REALIZED_VOLATILITY.md (g, separability, lag identity, lnGainA, closed form), .spec/REALIZED_VOLATILITY.spec/types/CEVLocalTickVolatility/CEVLocalTickVolatility.md (Lamperti b_j), WINDOW/TimeSpacing (time grid). Plank citation/refactor happens only AFTER the pending proofs requested in .spec/Variance.spec/FloatingLeg.spec/FloatingLegProofRequest.md. -->
