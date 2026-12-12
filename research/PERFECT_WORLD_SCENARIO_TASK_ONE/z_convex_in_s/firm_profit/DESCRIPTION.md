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

## Real-data mapping (legacy global — SUPERSEDED for the selected estimand)

| j | a | status |
|---|---|---|
| ILO real wage (WLD, GDPDEF-deflated) | BOTZ (deflated) | ready |
| ILO labour share (WLD, ratio — no deflator) | ANBERD AI R&D intensity | ready |
| — | K_ai/L, K_ai/K (STAN) | **TBD — simulation-only** |

## COLOMBIA estimand (SELECTED; user Q1–Q4, 2026-12-10)

j-mode `colombia_croma` (Croma API; contract `../../infra/data/croma/manifest.json`):

| j | a | source / status |
|---|---|---|
| real product wage = GEIH mean INGLABO / GDP deflator (Banrep 15151/15152) | K_ai/L | **BOTZ × CO-exposure factor** (Q2) |
| labour share **CONSTRUCTED** (Q4) = mean(INGLABO)×employed / PIB nominal | K_ai/K | **TBD — ASSUMED sim-only** |
| 43-month GEIH span kept (Q3); κ/ξ ASSUMED flagged | I_ai/I | **BOTZ × CO-exposure factor** (Q2; wb_rd/wb_patents/secop_ai SHELVED robustness) |

**Q2 CO-exposure normalization (REQUIRED, applied before calibration):**
`a_t = (X_t/X_0) * (PIB_CO_real_t/PIB_CO_real_0)` — X = BOTZ monthly close,
PIB = Banrep **REAL 15152**; both rebased at window start 2016-10 (short-span
X rebases at first common covered month). Factor covers 120/120 months ⇒
zero coverage delta. BOTZ keeps its **GEO+CURRENCY caveat** (US-listed USD
vs COP estimand). Factor fetch failure ⇒ loud INVALID (`a_fetch_failed`).
Later sensitivities (shelved): NVDA; nominal-15151 factor; intensity form
`a=(X/X0)/(PIB/PIB0)`. Q1: per-run `s_t/s_0` (identity here); winsorize
p99.5 for constants/grid-cap ONLY. Details: `../runner/README.md`,
`../../infra/data/SERIES_IDS.md`.

## Subdirs

- `ces/` — 2 j × 3 a, closed-form MRS.
- `cobb_douglas/` — 2 j × 3 a, ρ→0 consistency check.
- `tasks_automation_reinstatement/` — 2 j × 3 a, numerical MRS (subagent B).

Gates, kernel, data policy: `../DESCRIPTION.md`. Laws: `../LAWS.bend`.