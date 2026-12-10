# worker_income — lifetime income near s*, the worker's expected earnings

Z candidate 2 (Kambourov–Manovskii occupational mobility). j/a selection per
spec: **j ∈ {unemployment rate 1−L/N, real consumption wage W/P_c} ×
a ∈ {AEI(t), I_ai/I}** → 4 sub-runs per U form.

## Closed form / convexity argument (analytical sketch)

The worker's value over occupational choices near the mobility threshold s*:
`V(s) = max{ stay(s), switch(s) }` with each branch locally affine in s
(option value of mobility). Pointwise max of locally affine branches ⇒
**convex in s in a neighbourhood of s*** — the certificate grid must span the
simulated support around s*; convexity claims outside it are not made.
`Z(s) := E[∫ W dt | s]` from the mobility model; U-agnostic certificate.

## Certificate (U-agnostic — proved once here, reused by every U subdir)

Dense-grid second-difference signs of Z(s) on the neighbourhood of s*
covering the simulated s-support; all ≥ 0. Plus per-batch Jensen-gap signs.
False sign ⇒ metadata violation, run INVALID.

## Real-data mapping (verified series only; window 2016-10 → 2026-09)

| j | a | status |
|---|---|---|
| ILO unemployment rate (WLD, rate — no deflator) | BOTZ | ready |
| ILO real wage (WLD, CPI-deflated) | I_ai/I (ANBERD) | ready |
| OECD harmonised unemployment | AEI(t) × employment-by-occupation | **TBD construction — simulation-only** |

## Subdirs

- `ces/` — 2 j × 2 a, closed-form MRS.
- `cobb_douglas/` — 2 j × 2 a, ρ→0 consistency check.
- `tasks_automation_reinstatement/` — 2 j × 2 a, numerical MRS (subagent B).

Gates, kernel, data policy: `../DESCRIPTION.md`. Laws: `../LAWS.bend`.