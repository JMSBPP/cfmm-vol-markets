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
Heston MoM + moment-matched CIR step, COLOMBIA validation envelope ALL 7
PASS, cert-grid min-relative-spacing fix 2026-12-10).
`runner.py` HERE is a thin shim importing that engine; artifacts land in
THIS directory's `runs/`.

**ESTIMAND DECISION (USER, 2026-12-10): COLOMBIA via Croma — NOT US FRED.**
The US-j pilot below is SUPERSEDED (kept reproducible via `J_SOURCE=US_FRED`).
Default `J_SOURCE=COLOMBIA_CROMA` is WIRED to A's published manifest
(`infra/data/croma/manifest.json` @ d189994e) via `croma_raw.py` (RAW-only,
zero network, A's exact parsers). Colombian j-side: GEIH INGLABO mean
deflated by IPC 15000 → j2 real consumption wage; DANE TD → j1 employment
1−TD/100. **USER Q2 RESOLVED:** a-side stays an international index (BOTZ
primary, NOMINAL per manifest `botz.deflator=NONE`, geo+currency mismatch
caveat); Colombian-exposure normalization (real PIB 15152 scaling) is A's
implementation, B consumes via manifest when published — PROVISIONAL until
then. ANBERD has no Colombia coverage — retained as labeled proxy with
geo-mismatch caveat (ENTIC ruled out; wb_*/secop_ai shelved, Q2).

## Worker-specific

- Z-level: worker lifetime income `V(s) = max{1, 1 + b·(s − s*)}`, b=0.8
  fixed; kink at s* = median(pooled s) BY CONSTRUCTION (locally affine ⇒
  convex). Cert grid = QUANTILE-SPACED over pooled s (coordinator ruling
  2026-12-10; uniform-over-support rejected) with min RELATIVE spacing 1e-5
  (cert numerics fix 2026-12-10: winsorize-cap point mass created a 2.7e-7
  near-duplicate spacing → divided-diff float noise −1.63e-10 past tol
  −1.04e-10 at the cap TAIL, not the kink; fix drops 2 near-duplicates,
  d2.min → −5.9e-12, tol UNCHANGED).
- **PROVISIONAL own-branch s* = 0.905468** (Colombia normalized, pre-union;
  pool = per-run s_t/s_0, stochastic levels t=1..120, deterministic t=0
  excluded, winsorized p99.5 for constants/grid cap — user Q1 APPROVED
  2026-12-10). FINAL constants = UNION pool over all 30 runs' FINAL
  COLOMBIAN sims. Own normalized s arrays (1000×121) in `s_arrays.npz`
  (keys=run_id; `<rid>__raw` pre-normalization for audit) + manifest.
- **Union preview (PROVISIONAL Colombia, `dryrun_union_report.json` in firm
  dir):** union s*=0.929083, c=14.856484 (A8+B4, n=1,440,000, winsor
  p99.5=668.825). Q1 normalization RESOLVES the old near-degeneracy: B worker
  medians move to 0.78–1.00 and ALL 4 runs cross the kink (max 1.06–1.61 >
  s*; frac(s>s*) 0.14–0.81) → VarZ non-degenerate. A's s0≡1.0 exactly
  (closed-form), so s/s0 is identity on A and only re-levels B (A relay
  2026-12-10).
- Runs (4): `z1xu3xj1xa1`, `z1xu3xj1xa2`, `z1xu3xj2xa1`, `z1xu3xj2xa2`.
  N=1000 × 121 levels t=0..120 = W=120 increments (coordinator ruling
  2026-12-10; LAWS window_len()=120 counts increments).
  - j1 = employment L = 1−TD/100 (DANE via Croma, 120 mo, estimated);
    j2 = real consumption wage GEIH INGLABO mean / IPC 15000 (43 mo,
    estimated-interp, short_history flagged — USER Q3 APPROVED kept as-is).
    (Superseded pilot: FRED UNRATE / CES0500000003÷CPIAUCSL.)
  - a1 = AEI(t): NO time series exists (AR2018 w24196 cross-section only) →
    BOTZ NOMINAL PROXY, labeled, a0=0.10 assumed (geo+currency mismatch
    caveat; Q2 exposure normalization pending A); a2 = ANBERD USA ICT R&D
    share ×0.5 (assumed map), μ/θ estimated from ANNUAL 2014–2023, κ=2 and
    ξ=6√θ=0.1226 SCALE-AWARE ASSUMED.
- Deflator: IPC 15000 (Banrep via Croma) on the wage j-side ONLY; BOTZ stays
  NOMINAL per manifest; ratios/rates none.
- Pilot 2026-12-10 (PILOT RECORD, SUPERSEDED US-j, pre-union-constants,
  t=1..120 pool, quantile grid): 4/4 VALID; convexity PASS, Jensen 121/121,
  RV dispersion 0.19–0.80.
  corr(Var V, RV): j1×a1 −0.035, j1×a2 +0.248, j2×a1 +0.061, j2×a2 +0.155
  (weak — V is flat below the kink for most of the support, so Var V is
  small and dominated by kink-crossing paths). Simulation-only headline;
  real data = calibration + validation envelope only.
- **COLOMBIA normalized 2026-12-10 (PROVISIONAL own-branch constants,
  pre-union; Q1 normalization + p99.5 winsorize + grid fix): 4/4 VALID.**
  Convexity PASS (d2.min −5.9e-12 vs tol −1.04e-10), Jensen 121/121, RV
  dispersion 0.34–0.49. corr(Var V, RV): j1×a1 +0.048, j1×a2 +0.308,
  j2×a1 −0.077, j2×a2 +0.278. Simulation-only; NOT the finals (union
  constants await A's FINAL 20 arrays).
