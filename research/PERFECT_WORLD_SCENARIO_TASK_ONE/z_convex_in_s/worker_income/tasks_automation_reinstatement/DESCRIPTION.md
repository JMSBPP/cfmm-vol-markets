# tasks_automation_reinstatement — worker_income (Z = V)

**Naming decision (grill R3 Q1):** named after its three mechanisms — task
content of production, automation, reinstatement.

## References (verified via Crossref, 2026-12-10)

- Acemoglu, D. & Restrepo, P. (2022). *Tasks, Automation, and the Rise in
  U.S. Wage Inequality*. **Econometrica 90(5), 1973–2016**.
  DOI: [10.3982/ECTA19815](https://doi.org/10.3982/ECTA19815).
- Acemoglu, D. & Restrepo, P. (2018). *The Race between Man and Machine*.
  **AER 108(6), 1488–1542**.
  DOI: [10.1257/aer.20160696](https://doi.org/10.1257/aer.20160696).
- Kambourov, G. & Manovskii, I. (2009). *Occupational Mobility and Wage
  Inequality*. **Review of Economic Studies 76(2), 731–759** (stay/switch
  value structure motivating the kinked V).
  DOI: [10.1111/j.1467-937X.2009.00535.x](https://doi.org/10.1111/j.1467-937X.2009.00535.x).

## Shared engine (single codebase)

Model, solver, validation, calibration, kernel and runner live in
`../../firm_profit/tasks_automation_reinstatement/` — read that
DESCRIPTION.md for the FULL spec (model equations, assumed baseline
σ=0.5/λ=0.5/γ0=4/φ=1/ν=0.5, automation-regime support box
j∈[0.6,1.4], a∈[0.05,0.5], validation ALL_PASS V1–V6, calibration sources
and flags, ANBERD **ANNUAL 2014–2023** rules (CSV; ξ=6√θ scale-aware),
Heston MoM + moment-matched CIR step, validation envelope ALL 8 PASS).
`runner.py` HERE is a thin shim importing that engine; artifacts land in
THIS directory's `runs/`.

**ESTIMAND DECISION (USER, 2026-12-10): COLOMBIA via Croma — NOT US FRED.**
The US-j pilot below is SUPERSEDED (kept reproducible via `J_SOURCE=US_FRED`).
Default `J_SOURCE=COLOMBIA_CROMA` fails loudly until A's Croma fetcher /
manifest lands (A owns Croma access; B probe in firm dir `croma_probe.md`).
Colombian candidates: GEIH `employment_rate`/`unemployment_rate` → j1; GEIH
`INGLABO` deflated by Banrep CPI (code 15000) → j2. ANBERD has no Colombia
coverage — a2 options are WITH THE USER (no silent substitution).

## Worker-specific

- Z-level: worker lifetime income `V(s) = max{1, 1 + b·(s − s*)}`, b=0.8
  fixed; kink at s* = median(pooled s) BY CONSTRUCTION (locally affine ⇒
  convex). Cert grid = QUANTILE-SPACED over pooled s (coordinator ruling
  2026-12-10; uniform-over-support rejected).
- **PROVISIONAL own-branch s* = 0.567928** (pilot, pre-union; pool =
  stochastic levels t=1..120, deterministic t=0 excluded). FINAL constants
  = UNION pool over all 30 runs' FINAL COLOMBIAN sims (user Q1 answered
  2026-12-10: COLOMBIA via Croma). Own post-clip s arrays (1000×121) in
  `s_arrays.npz` + manifest for independent verification.
- **Union dry-run caveat:** union s*≈0.83–0.88 sits above almost all B worker
  s (max 0.902; frac>0.84 ≤ 0.001) → V nearly flat → near-degenerate VarZ.
  Winsorization vs per-run s/s0 normalization vs per-U constants is HELD for
  the user; diagnostics in firm dir `dryrun_s_diagnostics.md`. A's s0≡1.0
  exactly (closed-form), so s/s0 normalization is identity on A and only
  re-levels B (A relay 2026-12-10); UNIMPLEMENTED pending approval.
- Runs (4): `z1xu3xj1xa1`, `z1xu3xj1xa2`, `z1xu3xj2xa1`, `z1xu3xj2xa2`.
  N=1000 × 121 levels t=0..120 = W=120 increments (coordinator ruling
  2026-12-10; LAWS window_len()=120 counts increments).
  - j1 = employment L = 1−UNRATE/100 (FRED US, SUPERSEDED pilot; final:
    Colombian GEIH); j2 = real consumption wage CES0500000003/CPIAUCSL×100
    (FRED US, SUPERSEDED; final: GEIH INGLABO / Colombian CPI).
  - a1 = AEI(t): NO time series exists (AR2018 w24196 cross-section only) →
    BOTZ/CPIAUCSL PROXY, labeled, a0=0.10 assumed (BOTZ tradable proxy with
    geo-mismatch caveat coordinator-approved); a2 = ANBERD USA ICT R&D
    share ×0.5 (assumed map), μ/θ estimated from ANNUAL 2014–2023, κ=2 and
    ξ=6√θ=0.1226 SCALE-AWARE ASSUMED.
- Deflator: CPIAUCSL in the superseded pilot → Colombian CPI (Banrep 15000)
  in the final; ratios/rates none.
- Pilot 2026-12-10 (PILOT RECORD, SUPERSEDED US-j, pre-union-constants,
  t=1..120 pool, quantile grid): 4/4 VALID; convexity PASS, Jensen 121/121,
  RV dispersion 0.19–0.80.
  corr(Var V, RV): j1×a1 −0.035, j1×a2 +0.248, j2×a1 +0.061, j2×a2 +0.155
  (weak — V is flat below the kink for most of the support, so Var V is
  small and dominated by kink-crossing paths). Simulation-only headline;
  real data = calibration + validation envelope only.
