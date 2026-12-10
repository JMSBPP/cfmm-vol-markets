# firm_profit — Π(s), the firm's profit as a function of the substitution rate

Z candidate 1. j/a selection per spec: **j ∈ {real product wage W/P, labour
share W/Y} × a ∈ {K_ai/L, K_ai/K, I_ai/I}** → 6 sub-runs per U form.

## Closed form / convexity argument (analytical sketch)

The firm takes (j, a) as given and optimizes its task/input allocation x
facing substitution rate s: `Π(s) = max_x { A(x) + s·B(x) }` (envelope
theorem: `Π'(s) = B(x*(s))`). Π is a **pointwise maximum of affine functions
of s ⇒ convex in s** — independent of the U form that produced s.

## Certificate (U-agnostic — proved once here, reused by every U subdir)

Runner emits dense-grid second-difference signs of Π(s) over the union of
simulated s-supports; all ≥ 0. Plus per-batch Jensen-gap signs
`E[Π(s)] − Π(E[s]) ≥ 0`. False sign ⇒ metadata violation, run INVALID.

## Real-data mapping (verified series only; window 2016-10 → 2026-09)

| j | a | status |
|---|---|---|
| ILO real wage (WLD, GDPDEF-deflated) | BOTZ (deflated) | ready |
| ILO labour share (WLD, ratio — no deflator) | ANBERD AI R&D intensity | ready |
| — | K_ai/L, K_ai/K (STAN) | **TBD — simulation-only** |

## Subdirs

- `ces/` — 2 j × 3 a, closed-form MRS.
- `cobb_douglas/` — 2 j × 3 a, ρ→0 consistency check.
- `tasks_automation_reinstatement/` — 2 j × 3 a, numerical MRS (subagent B).

Gates, kernel, data policy: `../DESCRIPTION.md`. Laws: `../LAWS.bend`.