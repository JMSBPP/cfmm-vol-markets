# REALIZED_VOLATILITY.lean — Aristotle runs

| Run | Module(s) | Status |
|---|---|---|
| `d9917276-397c-415e-bc84-ed728ad72ce5_aristotle/` | `TickGSpaceControl.lean` (+ `TickDualMapping.lean`) | **Canonical.** Constructive g-space control: closed-form `lnGainA`, gains A/B, terminal pin for every shock stream. Sorry-free, axiom-clean. |
| `725ab343-f4a2-4e07-9c48-2f88146bf985_aristotle/` | `TickDualMapping.lean` | Original dual-mapping run (separability, uniqueness, rigidity, Lamperti). Same statements carried in the canonical run. |
| `ad1c3b4c-d1bc-49d4-b32a-a568e6d09a44_aristotle/` | `TickControlLayer.lean` | **Superseded** κ*/IVT layer — nonconstructive (`Classical.choose`, bisection bracket). See [DESIGN_RATIONALE.md](DESIGN_RATIONALE.md) for why it was retired and which rigidity/no-go theorems stay as rationale. |
| `e7b3fa9a-7a77-49f9-9ca5-869a22745ecb_aristotle/` | *(none — no Lean produced)* | **No-op / wrong endpoint.** FloatingLeg window-law request (`FloatingLegProofRequest.md`, goals G1–G3) submitted via `aristotle formalize`; task `9828f9a1-c015-4f89-9849-b11249727274` went COMPLETE in ~34 s with summary “No Verilog, C or Rust source files were uploaded.” The `formalize` endpoint targets Verilog/C/Rust software/hardware verification, not Markdown Lean proof requests. Archive contains only the echoed request + boilerplate README/summary. **Nothing proved; G1/G2/G3 all still open.** Resubmit via `aristotle submit "<prompt>" --project-dir <dir>` (the route that produced the canonical runs), with the request md and the `d9917276` project as context. |
| `0a6fc409-0ab2-42b0-8209-6869d0ba20a4` | *(none)* | **Rejected.** Same G1–G3 request via `aristotle submit`; Aristotle: “Lean formalization projects aren't supported right now.” Nothing proved. G1–G3 marked *pending proof* in FloatingLeg.md; Plank citations deferred. |

LaTeX migration of the canonical laws lives in `.spec/REALIZED_VOLATILITY.md`,
`.spec/REALIZED_VOLATILITY.spec/types/CEVLocalTickVolatility/`, `.../WINDOW/`,
`.../TimeSpacing/` (each law carries an HTML-comment citation to the exact Lean
file + theorem). Window split/re-basing proofs are **pending**: requested in
`.spec/Variance.spec/FloatingLeg.spec/FloatingLegProofRequest.md`. First
submission attempt (`e7b3fa9a`, via `aristotle formalize`) was a no-op — see the
run table above; the `submit` retry (`0a6fc409`) was rejected — Aristotle Lean support suspended. Plank
citation/refactor happens only after those proofs.
