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

## Real-data mapping (legacy global — SUPERSEDED for the selected estimand)

| j | a | status |
|---|---|---|
| ILO unemployment rate (WLD, rate — no deflator) | BOTZ | ready |
| ILO real wage (WLD, CPI-deflated) | I_ai/I (ANBERD) | ready |
| OECD harmonised unemployment | AEI(t) × employment-by-occupation | **TBD construction — simulation-only** |

## COLOMBIA estimand (SELECTED; user Q1–Q4, 2026-12-10)

j-mode `colombia_croma` (Croma API; contract `../../infra/data/croma/manifest.json`):

| j | a | source / status |
|---|---|---|
| unemployment = DANE labour-market TD (national monthly, FULL window) | I_ai/I | **BOTZ × CO-exposure factor** (Q2; wb_rd/wb_patents/secop_ai SHELVED robustness) |
| real consumption wage = GEIH mean INGLABO / IPC 15000 | AEI(t) | **TBD — ASSUMED sim-only** |
| 43-month GEIH span kept (Q3); κ=2, ξ=2.5√θ ASSUMED flagged | | |

**Q2 CO-exposure normalization (REQUIRED, applied before calibration):**
`a_t = (X_t/X_0) * (PIB_CO_real_t/PIB_CO_real_0)` — X = BOTZ monthly close,
PIB = Banrep **REAL 15152**; both rebased at window start 2016-10. Factor
covers 120/120 months ⇒ zero coverage delta. BOTZ keeps its **GEO+CURRENCY
caveat**. Factor fetch failure ⇒ loud INVALID (`a_fetch_failed`). Later
sensitivities (shelved): NVDA; nominal-15151 factor; intensity form
`a=(X/X0)/(PIB/PIB0)`. Q1: per-run `s_t/s_0` (identity here); winsorize
p99.5 for constants/grid-cap ONLY. Details: `../runner/README.md`,
`../../infra/data/SERIES_IDS.md`.

## Subdirs

- `ces/` — 2 j × 2 a, closed-form MRS.
- `cobb_douglas/` — 2 j × 2 a, ρ→0 consistency check.
- `tasks_automation_reinstatement/` — 2 j × 2 a, numerical MRS (subagent B).

Gates, kernel, data policy: `../DESCRIPTION.md`. Laws: `../LAWS.bend`.