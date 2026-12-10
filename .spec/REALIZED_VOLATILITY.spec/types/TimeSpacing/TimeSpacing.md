# [TYPE:: TIME_SPACING](https://github.com/JMSBPP/cfmm-vol-markets/issues/117)

\[
\begin{aligned}
\mathrm{TimeSpacing}
&\leftarrow
\bar{dt}
:=
\{dt \in \mathrm{u8} \mid 1 \leq dt \leq 10\}
\\[1em]
\mathrm{intro}
&::
\mathrm{u8} \to \mathrm{TimeSpacing} + \bot
\\
\mathrm{intro}(dt)
&=
\begin{cases}
\bar{dt} & \text{if } dt \in \mathrm{TimeSpacing} \\
\bot & \text{if } dt \notin \mathrm{TimeSpacing}
\end{cases}
\end{aligned}
\]

## Induced time grid ([WINDOW](../WINDOW/WINDOW.md))

A spacing \(\bar{dt}\) induces the observation grid and the forge step count:

\[
\begin{aligned}
\mathrm{Window} &= 24\times 60\times 60 = 86400
\\
t &= t_0 + n_t\,\bar{dt},
\qquad t_0 \in \mathrm{u32},\; n_t \in \mathrm{u24}
\\
N &= \frac{\mathrm{Window}}{\bar{dt}}
\end{aligned}
\]

<!-- Lean: .spec/REALIZED_VOLATILITY.lean/d9917276-397c-415e-bc84-ed728ad72ce5_aristotle/RequestProject/TickGSpaceControl.lean — `GParams` (L72) takes fixed `d̄t > 0` (L83) and `N = Window / d̄t ≥ 1` (L81); `exampleParams` (L362) shows the hypotheses are jointly satisfiable. The bounds 1 ≤ dt ≤ 10 (u8), n_t ∈ u24 and Window = 86400 are spec/oracle refinements of the Lean hypotheses d̄t > 0, N ≥ 1 (Window constant: VolatilityOracle.sol `WINDOW = 1 days`). Sorry-free, axiom-clean. -->
<!-- TODO(plank, post-proof): Plank citation of the grid laws (and the Window-on-type refactor, src/Variance/RealizedVariance.plk:27 TODO) only AFTER the pending proofs requested in .spec/Variance.spec/FloatingLeg.spec/FloatingLegProofRequest.md; no .plk refactor now. -->
