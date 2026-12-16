# HANDOFF — z_convex_in_s subagent A3 (replaces A2, which died at resume)

## Mission
Implement + run the closed-form utility branches (CES + Cobb-Douglas) of the
z_convex_in_s experiment — issue #201, PR #202 — in worktree
`/home/jmsbpp/apps/vol-markets/.worktrees/research-perfect-world-impl`
(branch `research/perfect-world-scenario-impl`). Read this file in full first.

## State (verified 2026-12-10)
- PR202 OPEN, HEAD = `806a495b`, worktree clean EXCEPT one untracked file:
  `research/PERFECT_WORLD_SCENARIO_TASK_ONE/z_convex_in_s/runner/committed_data.py`
- Commit chain (all bend-green, all (#201)):
  - 746325aa K_ai/K practitioner retry + m_AI anchor
  - d7edcb35 m1 GEIH DANE-direct 78/78 monthly aggregates 2016-10..2023-03
    (nested-ZIP + Stata .dta parser fixes; 2021-09 fid20676→20772)
  - f7b65c9b m2 GEIH employee-wage P6500/P6430{1,2,3} fields 78mo,
    emp_cov ≥ .85 (min .8833 2018-02); thousands-comma fix 2021-11 ONLY
    (p6500_wmean_emp 753.46→1383519.83, cov .5099→.9495)
  - 6ffc3c42 m3 PIM v2 K_ICT/K: 4 DANE annexes sha256 MATCH goldens;
    recon goldens 2016 3.05 / 2020 2.76 / 2024 2.83% (max dev .0048pp);
    CPC450100 INCLUDED in s_IT baseline (450200-only = sens);
    K_ai/K = m_AI(.02) × K_ICT/K → .000546-.000617 monthly;
    ~35x level drop CANCELS in a_t/a0 + Heston log-increments
  - 28ca89c4 m4 j1 labour share = D1/PIB (Q2a), DANE PIB EnfoqueIngreso
    IItrim2026 sha f9d2d2a3 MATCH, 50q exact; 120mo quarter-anchored linear
    interp j1 .2922-.4377; (D1+B3)/PIB sens .5043-.6056; IIItrim2026 HTTP404
    → nowcast_tail 2026-07/08/09 hold 2026Q2 ASSUMED
  - 0057f50c m5 a2 = I_ai/I SECOP II Socrata jbjy-vk9h LIVE 887 contracts /
    77 active mo 2018-12..2026-09 EXACT vs golden; Banrep 15159/15160 FBKF
    nom/real, a2 = AI_nom/(FBKF_nom_q/3), range 0..6.94e-3;
    26 pre-2018-12 zeros flagged secop_prehistory_zero
  - b9312ef0 m6 wage j (Q14a) = employee P6500 fex-weighted real consumption
    wage / IPC15000, FULL 120mo REAL (78 GEIH DANE + 42 Croma tail, seam
    .1296%); INGLABO = sens only (pandemic 2020-03..07 90% missing, kept as
    documented gap, NEVER interpolated); DBL_MAX 1.797e308 sentinel
    2017-09..12 guarded (|v|>=1e30 → missing), cov .884-.907
  - 806a495b m7 AEI(t): 57 DERIVED mo 2022-01..2026-09 (2-digit ISCO-08,
    BLS xwalk simple-avg sha 0936c78c, AIOE × GEIH OFICIO_C8 fex shares,
    range [-.3314, -.2535]) + 63 ASSUMED sim-only mo 2016-10..2021-12
    (OFICIO = CNO SENA 1970, unmappable; Q15b hunt failed: CUOC2026 Anexo6
    maps CNO-2020 not CNO-70, 46 unmatched incl 45/97/98 = 18.6% emp weight;
    13 attempts evidence committed). Q16a tail 42/42 DANE-direct NADA
    (cat 782/819/853/900), ZERO Croma spend. GEIH now 120/120 mo,
    min emp_cov .8833. Wage DANE-vs-Croma tail diff max .135% < 1%.
- `runner/committed_data.py` (UNCOMMITTED, complete): zero-network loaders
  reading committed RAW snapshots + monthly JSONs from
  `infra/data/raw/zconvex/` (env override ZCONVEX_RAW). Returns record dicts
  {source:'real', provider, periods, values, freq:'M'} compatible with
  pipeline._a_side / calibrate j-side. A2's loader test PASSED all 12:
  unemp/employed/pib/deflator/ipc/botz/wages/labshare/kaik 120mo finite+pos;
  aei n=57 NEGATIVE; iaii n=77 nonzero (43 zeros = 26 pre-history + 17
  in-window zero-procurement months).

## Settled user decisions (do NOT re-ask)
- Q1 Colombian data; live-fetch ONLY (local files = golden sha256 checks).
- Q2a j1 = D1/PIB; (D1+B3)/PIB = sens. Q3 quarterly→monthly linear interp +
  nowcast_tail. Q4 full-window crosswalk. Q5 a2 = SECOP jbjy-vk9h COP/FBKF.
- Q10a K_ai/K = (K_ICT/K)_PIM × m_AI, baseline m_AI=.02, DERIVED-PARTIAL +
  m_AI ASSUMED-anchored, NEVER labelled FITS.
- Q11 m_AI sweep {.01,.05,.10,.25,.50,1.00} POST-FINAL sens (expect
  invariance of s/certs/corr; constant m_AI cancels in a_t/a0) → TASKS.md.
- Q12a NVDA + HS6 847950 = TASKS.md sens only; baseline BOTZ×CO-PIB + SECOP.
- Q13a AEI at 2-digit ISCO-08, BLS SOC→ISCO simple averaging
  (aei_crosswalk_averaged, rho .843@2d), AIOE × GEIH fex occ shares.
- Q14a wage j = employee P6500 (P6430∈{1,2,3}, Cabecera+Resto, fex) / IPC15000,
  120mo REAL; caveat: excludes ~55% self-employed/informal; INGLABO = sens.
- Q15b CNO-70 hunt exhausted → AEI 2016-10..2021-12 ASSUMED sim-only.
- Q16a tail via DANE-direct NADA, zero Croma. Croma budget ~51/100 per 24h.

## OPEN user decisions (do NOT act beyond provisional)
- Q17 wage tail Croma→DANE-direct single-source swap: UNANSWERED.
  Keep committed wage j as-is (b9312ef0). Do NOT swap.
- Q18 AEI negative → positive mapping: UNANSWERED. Implement PROVISIONAL
  a_t = exp(AEI_t − AEI_0) on the 57 DERIVED months only. Log-increments =
  ΔAEI exactly; monotone; no arbitrary shift. Tag
  `aei_exp_transform_ASSUMED` in calibration.json/provenance + SERIES_IDS
  caveat. NO affine shift, NO dropping AEI to sim-only. Final awaits user.

## Remaining work (in order, commit EARLY per milestone)
1. **m8**: commit `runner/committed_data.py` + re-run its loader test and
   commit the evidence JSON (12 loaders: shapes/spans/finite/pos) into
   `infra/data/raw/zconvex/`. Document in SERIES_IDS.md / GEIH_MANIFEST:
   (i) iaii 77 nonzero / 43 zeros (26 prehist + 17 in-window), zeros excluded
   from log-calibration; (ii) AEI NEGATIVE values + Q18 provisional transform.
2. **Wiring**: calibrate j_side `colombia_committed` + J_MODES / pipeline /
   run_all `colombia_committed` branches + `_a_side_committed`
   (botz/kaik/iaii/aei). co_exposure (×CO real PIB 15152) ONLY for
   botz_committed (international index); kaik/iaii/aei already Colombian →
   x0=1 normalize only. kappa/xi: monthly-REAL series (consumption wage,
   unemployment, AEI DERIVED span, BOTZ) data-calibrated heston_moments;
   interpolated / DERIVED-PARTIAL (labshare, K_ai/K PIM, I_ai/I quarterly
   FBKF denom, product wage GDP-deflator) kappa/xi ASSUMED scale-aware
   (xi wage 2.5√theta, labshare 2.6667√theta — keep per-kind).
   EXCLUDE ASSUMED months from calibration spans (AEI 63 CNO-70 mo, SECOP
   prehist zeros, nowcast tail). Keep ALL provenance flags (m_AI .02,
   secop_prehistory_zero, nowcast_tail, aei_cno_sena1970_unmappable_ASSUMED,
   aei_crosswalk_averaged, aei_exp_transform_ASSUMED).
3. **20 PROVISIONAL runs** (firm_profit 6 = j{product wage, labour share} ×
   a{K_ai/L, K_ai/K, I_ai/I} per U; worker_income 4 = j{unemp, real
   consumption wage} × a{AEI, I_ai/I} per U; ×{ces, cobb_douglas}) +
   coverage table (REAL/DERIVED/ASSUMED per j/a per cell) + TASKS.md ticks
   (Q11 sweep post-FINAL, Q12a sens). CD = rho→0 check. RV dispersion
   std/mean < 10% = INVALID. Certs: grid 2nd-diff + Jensen ≥ 0, tol 1e-10,
   grid dedupe min-spacing 1e-5. s unclipped; s_t/s0 + winsor p99.5
   grid-only. corr SIM-ONLY N=1000 W=120 (real data calibrates only).
4. Report SHAs / run verdicts / coverage table / STOPs. FINAL runs, B AR2022
   re-run, re-pool 30, m_AI sweep all HELD for user approval at coverage table.

## Hard rules
- Own paths ONLY: `z_convex_in_s/runner/`, `z_convex_in_s/{firm_profit,worker_income}/{ces,cobb_douglas}/`,
  `infra/data/raw/zconvex/`, SERIES_IDS.md, z_convex_in_s/TASKS.md.
- NEVER edit: tasks_automation_reinstatement (B's), LAWS.bend, PROOF.bend,
  pool/union files, ROOT.md ANSWER. No merge of PR202 (user's), no force-push.
- Rebase on origin PR202 head before each push. `bend PROOF.bend` must print
  ALL PROOFS CHECK before every commit.
- Live-fetch only for new data; committed snapshots are the source for runs
  (zero network). sha256 mismatch vs goldens = STOP + report.
- Never print .env keys (CROMA_API_KEY). Croma ≤100 req/24h, ~51 spent.
- Scratch dir `/tmp/zconvex_p2/` (aggregates/, wage/, secop/, pim/, labour/,
  downloads/, probes/ + scripts). /tmp may be cleaned — anything durable
  must be committed. Commit EARLY, per milestone; a death loses nothing.

## Key data facts
- AEI [-.3314, -.2535] NEGATIVE (standardized AIOE × shares) → Q18 exp map.
- K_ai/K .000546-.000617; level cancels in a_t/a0 + Heston log-increments.
- j1 labshare .2922-.4377 (gross D1; old net ~.293 was different estimand).
- Wage j 120mo REAL, pandemic cov .91-.96 as-is; INGLABO gap never in baseline.
- GEIH employed dip 2020-04..07 16-17.7M REAL (pandemic), not a parse bug.
- PIM ASSUMED flags: K2013 init I/(d+.03), 2025-26 ICT share hold 2024,
  2026 3q×4/3, K_total nowcast gK22-24, m_AI .02, CT-broad (470200).
- BOTZ = legacy automation not genAI → proxy_validity_caveat citing
  research_notes/LITERATURE_AI_LABOUR.md (Bonilla BIS WP1048 vacancies
  -0.35pp/SD; Kugler EER2026; UNAL AIOE wage .181***; Acemoglu TFP≤0.71%/10yr).
