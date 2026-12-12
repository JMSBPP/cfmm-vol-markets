# TASKS — z_convex_in_s

Pending work after the grill session of 2026-12-03. Spec: DESCRIPTION.md.
Tracking: issue #201, PR #202.

## Implementation (next session)

- [ ] **Subagent split (grill R3 Q2):**
  - **A — closed-form pairs:** ces + cobb_douglas under both Z candidates;
        20 runs (Π: 2U × 6 pairs; worker: 2U × 4 pairs). Calibration from
        monthly log-increment moments; runners; certificates; summaries.
  - **B — AR model:** tasks_automation_reinstatement under both Z candidates;
        numerical MRS solver (no closed form), own calibration phase; 10 runs.
        **[x] B 2026-12-10 (subagent-B):** solver validated ALL_PASS (V1–V6,
        validation.md); ANBERD corrected to ANNUAL 2014–2023 (CSV), ξ=6√θ
        scale-aware. **USER estimand COLOMBIA via Croma** — US-j pilot
        SUPERSEDED. Colombia WIRED to A's manifest @ d189994e via
        `croma_raw.py` (RAW-only, zero network); envelope ALL 7 PASS (v0
        head-seeding fix); BOTZ NOMINAL per manifest (ann-vol 0.2461 ≈ 0.247
        anchor). **USER Q1–Q4 ALL APPROVED 2026-12-10:** per-run s_t/s_0
        normalization IMPLEMENTED (B re-leveled, A s0=1 identity); pool
        winsorized p99.5 constants/grid-cap only; a-side international index
        (Q2 exposure normalization pending A); GEIH 43-mo short history kept
        (Q3); labour share constructed wage-bill/PIB pending A (Q4, ASSUMED
        interim). Cert-grid min-relative-spacing fix (winsorize-cap
        near-duplicate → divided-diff noise; tol unchanged). **10/10
        COLOMBIA normalized runs VALID** (firm r +0.19..+0.56, worker
        −0.08..+0.31; PROVISIONAL own-branch constants). Union preview:
        firm c=2.3466 s*=0.9184; worker c=14.8565 s*=0.9291 — all 10 B runs
        non-degenerate. FINAL union re-pool awaits A's FINAL 20 s-arrays
        (coordinator relays SHA).
- [x] **Resolve TBD series (A2, 2026-12-10):** `K_ai/K` = PIM v2
      DERIVED-PARTIAL (m_AI=0.02 ASSUMED-anchored, never FITS; `runner/pim_v2.py`,
      `6ffc3c42`); `AEI(t)` = AIOE×GEIH fex 2-digit ISCO-08 (`runner/aei_2digit.py`),
      **57 DERIVED** (2022-01..2026-09, DANE-direct head + Q16a tail) + **63 ASSUMED**
      (2016-10..2021-12 CNO SENA 1970 unmappable, Q15b) + 0 PENDING. Those pairs
      now run PROVISIONAL with tagged ASSUMED slots (coverage table per run).
- [ ] Deflator fetch wired into `infra/data/fetch_data.py` (stub added:
      `fetch_fred_deflator` for CPIAUCSL / GDPDEF / PCEPI).
- [ ] ρ/α sensitivity iteration (follow-up, not baseline).
- [ ] Tradable-proxy phase: start looking for tradable proxies **from the
      analysis of the obtained results** (grill R2 Q3) — downstream of runs.

## ⚠️ REMINDER (grill R3 Q3 — do not skip)

**Once any result is derived from real data, we must design strategies for
multiple-paths tests on real data.** One observed trajectory per (j,a) pair
cannot support per-path Var(Z) / cross-path RV dispersion. Candidate
strategies to evaluate before any real-data corr claim: moving-block
bootstrap of log-increments, rolling-window ensembles, surrogate/phase-
randomized ensembles, cross-country panel as pseudo-paths. Define and gate
the strategy FIRST; until then real data is calibration + validation anchor
only, and every corr headline is simulation-only and labeled.

## Infra / gates

- [x] `bend PROOF.bend` → ALL PROOFS CHECK (2026-12-03, six laws, no ?TODO).
- [ ] `bend PROOF.bend --verdict` unavailable: needs Lean toolchain
      `leanprover/lean4:v4.34.0` (installed elan has v4.36.0). Standard gate
      is green; install the pinned toolchain when kernel verdicts are wanted.
- [x] Watch PR #202 CI after the rebase onto fresh develop — **all green**
      on head `f12d06b` (2026-12-04): approve, build, forge, plank,
      submodule-gates, gate all SUCCESS. Stale-base reds confirmed fixed by
      the rebase. PR #202 ready for merge into `develop`.
- [ ] Full 36-key run-id injectivity check in runner before committing outputs.

## Subagent A status (2026-12-10)

- [x] A runner infra: `z_convex_in_s/runner/` (kernel, MRS, canonical Z(s),
      Bool certs, parameterized j-mode calibration, pipeline, run_all).
- [x] A 20-run scratch verification BOTH j-modes: 20/20 VALID, envelopes ok,
      CD ρ→0 limit passes, run-id injectivity asserted (20 keys), standalone
      per-run launchers reproduce batch results; loud-failure path tested.
- [x] B's fixes adopted (coordinator relay 2026-12-10): moment-matched CIR
      v-step; FRED observation_date rename; ANBERDi4 July-anchor interp,
      NO tail-fill, κ/ξ ASSUMED (scale-aware ξ=6√θ); BOTZ 0.247 ann-vol
      sanity anchor recorded (realized 0.2462 ✓).
- [x] s-array persistence for B's UNION pooling: per-run `s_paths.npz`
      (float64, (1000,121), unclipped closed-form s) + `s_manifest.json`.
- [x] j-source findings: ILO WLD aggregates gone (rplumber probe); OECD SDMX
      wd-JSON truncates observations → csv fetches; provenance snapshot in
      `infra/data/raw/zconvex/` (runtime `cache/` is gitignored).
- [x] **A FINAL-ELIGIBLE 20 Colombian s-arrays (user Q1–Q4 implemented,
      2026-12-10):** per-run s_t/s_0 normalization (identity, s0=1);
      CO-exposure a-side `a=(X/X0)*(PIB_real/PIB_real_0)` on ALL 12 BOTZ
      cells (Banrep 15152, base 2016-10, 120/120 months, ZERO coverage
      delta); constructed labour share j1 = mean(INGLABO)×employed/PIB
      nominal (43 mo, level ≈ 0.293, κ/ξ ASSUMED flagged); GEIH short
      history kept (Q3); 8 TBD cells (K_ai/K, AEI) ASSUMED sim-only;
      winsorize p99.5 for constants/grid-cap ONLY. 20/20 VALID,
      CD ρ→0 limit 10/10 pass, envelopes 12 ok / 8 n-a. s_paths.npz +
      s_manifest.json committed in-repo for B's READ-ONLY union pool
      (A12 firm + A8 worker; slice [:,1:]). Z constants/certs/corr were
      PROVISIONAL (A-only pilot) at that commit — superseded by the FINAL
      regeneration below.
- [x] **A FINAL 20 certs + corr + summaries (2026-12-10):** regenerated on
      B's relayed UNION constants (A20+B10; union_pooled_constants.json
      sha256 3b6f43f5ea4140cc2b97c10d4ec9306b545dbc9a93dcfa18b7c55360848f78f5,
      manifest_commit e05ece88): firm c=3.1850059780728475,
      s*=0.9273332153357632; worker c=17.912610675442092,
      s*=0.9677008680278897; b=0.8; winsor caps 15.768419486706557 /
      888.8584688771838; quantile grids (3974/3967 pts) used EXACTLY as
      relayed. 20/20 VALID, CD limit 10/10, envelopes 12 ok / 8 n-a;
      s arrays byte-identical to 5eb6e3c7. Full artifacts in run dirs;
      push gated on B committing the same pooled-constants bytes
      (coordinator snapshot protocol).
- [ ] Later sensitivities (user-shelved 2026-12-10, parameterized):
      a-side intensity form `a=(X/X0)/(PIB/PIB0)`; nominal-PIB 15151
      CO factor; NVDA instead of BOTZ; `--ai-proxy wb_rd|wb_patents|secop_ai`
      Colombia robustness; `--labour-share proxy|tbd` legacy; uniform
      ξ=2.5√θ across interpolated j-kinds (vs current per-kind ASSUMED
      policy: labour_share 2.6667√θ, wage 2.5√θ — coordinator ruling
      2026-12-10: KEEP per-kind, documented in calibration diagnostics).
- [ ] (superseded planning note) A final 20 run outputs were HELD — user estimand COLOMBIA via Croma;
      A's Croma fetcher + manifest PUBLISHED @ d189994e (B wired read-only).
      Awaits A's FINAL 20 Colombian s-arrays committed in-repo (coordinator
      relays SHA) + Q2-exposure-normalized a-side + Q4-constructed labour
      share, then B UNION pool of all 30 runs' s arrays (t=1..120, per-run
      s_t/s_0 normalized, winsorized p99.5, quantile grid w/ min-spacing —
      coordinator rulings + user Q1 2026-12-10) → ONE pooled_constants.json
      per Z → coordinator relays FINAL constants (identical across 30 runs)
      → both regenerate certs + corr. Own-branch constants PROVISIONAL only.
      Normalization/winsorization APPROVED + IMPLEMENTED in B (Q1); preview
      diagnostics: dryrun_s_diagnostics.md / dryrun_union_report.json.
## Subagent A2 status (2026-12-10, replaces worker A `2f86101e`)

Milestones committed + pushed on `research/perfect-world-scenario-impl` (PR #202):
- [x] **m1 `d7edcb35`** GEIH 78-mo head (2016-10..2023-03) DANE-direct aggregates
      + parser (nested-zip 2022-05/-09/-10, Stata 2021-09 fid 20772); Ley 79
      aggregates only; pandemic employed dip REAL, INGLABO ~90% missing NOT REAL.
- [x] **m2 `f7b65c9b`** employee-wage accumulators (P6430∈{1,2,3}, P6500 fex-mean)
      + thousands-comma fix (2021-11 cov .5099→.9495); 78/78 rerun ok.
- [x] **m3 `6ffc3c42`** PIM v2 `K_ai/K` DERIVED-PARTIAL (4 annexes live sha256
      MATCH; golden max diff 0.00483pp; m_AI=0.02 ASSUMED-anchored, never FITS).
- [x] **m4 `28ca89c4`** labour share j1 = D1/PIB (Q2a; 117 REAL-anchored + 3
      ASSUMED tail 2026-07/08/09, IIItrim2026 annex HTTP 404).
- [x] **m5 `0057f50c`** SECOP a2 I_ai/I (Q5 PRIMARY; 887 contracts/77 mo live ==
      snapshot; 26 pre-2018-12 true zeros; supersedes SHELVED a3).
- [x] **m6 `b9312ef0`** Q14a wage j = employee P6500 real consumption wage, FULL
      120 mo REAL; **DBL_MAX sentinel bug** fixed (2017-09..12, see below);
      seam head/tail 0.1296% <1%; INGLABO DEMOTED to flagged sensitivity.
- [x] **m7 (this commit)** AEI(t) Q13a + Q15b hunt + Q16a tail:
      `runner/aei_2digit.py` → **57 DERIVED** (2022-01..2026-09) + **63 ASSUMED**
      (2016-10..2021-12) + 0 PENDING; GEIH window extended 78→**120 mo**
      (Q16a DANE-direct tail, catalogs 782/819/853/900, 42/42 fetched, 0 Croma
      spend); wage tail DANE-direct vs Croma seam **max 0.135% <1%** ✓.

**★ CNO correction (research-note claim WRONG):** pre-2022 GEIH `OFICIO` =
**CNO SENA 1970** 2-digit subgrupos ocupacionales, NOT "CIUO-88 2-digit" as a
shared research note claimed. Live-verified DANE NADA `var_qstn_ivuinstr`
(catalogs 427 & 701). Shared `research_notes/` left UNTOUCHED; correction
recorded here + `raw/zconvex/cno_hunt_evidence.json` + AEI evidence.

**★ Q15(b) hunt verdict (ACCEPTED by coordinator):** bounded hunt (~20 req)
found the official DANE **CUOC-2026 ↔ CIUO-08 ↔ CNO SENA** `Equivalencias`
(Anexo 6, 1486 pairs, snapshot `cuoc2026_equivalencias_dane.json` sha
`5bb77bdc…`) — but it maps CNO **2020**, structurally different from CNO-**70**
(36/82 GEIH code overlap; 45/97/98 absent). No authoritative CNO-70→CIUO/ISCO
bridge ⇒ AEI 2016-10..2021-12 stays **ASSUMED sim-only** + flag
`aei_cno_sena1970_unmappable_ASSUMED`. Non-standard CNO 45/97/98 (mean fex
.1864) escalated, NOT improvised. Evidence: `cno_hunt_evidence.json`.

**★ DBL_MAX missing-value sentinel (2017-09..12):** DANE 2017-Q4 CSVs encode
missing P6500/INGLABO as `1.79769313486232e+308`; naive parse → Infinity +
bogus coverage 1.0. Guard `|v|>=1e30 ⇒ MISSING` in parse_geih/rerun_emp/wage_j.
Repaired `b9312ef0` (cov .884–.907). Caveats: `raw/zconvex/GEIH_MANIFEST.md` +
SERIES_IDS.md + `geih_sentinel_fix_diffs.json`. Future parsers MUST NOT regress.

- [ ] **FOLLOW-UP (out of bounded scope, NO more search budget):** DANE-2005
      "Tablas Correlativas CIUO-88 A.C. vs CNO-70 y SENA 2003" (referenced in
      CUOC-2026 manual line 665) may exist in DANE physical/legacy archives.
      If ever located, it could lift the 63 ASSUMED AEI months to DERIVED.
      Coordinator 2026-12-10: note only, do NOT hunt further now.
- [x] **NEXT (done by A3, see below):** 20 PROVISIONAL runs + coverage table
      (REAL/DERIVED/ASSUMED per j/a series) + TASKS Q11 m_AI sweep post-FINAL,
      Q12a NVDA/HS6 sensitivities. Runs stay PROVISIONAL until user declares
      FINAL; B reruns AR10 → one re-pool of 30 → FINAL certs/corr → CI → user
      decides PR #202 merge.

## Subagent A3 status (2026-12-10, replaces A2 which died at resume)

- [x] **m8 `39d6e5c1`** `runner/committed_data.py` ZERO-NETWORK loaders (12,
      all finite; evidence `raw/zconvex/committed_loaders_evidence.json`);
      runs read committed RAW snapshots only — no Croma budget, no /tmp.
      SERIES_IDS.md + GEIH_MANIFEST.md consumption sections.
- [x] **Q17 APPROVED (user) `2edf387c`** wage j tail swap Croma→DANE-direct:
      FULL 120mo SINGLE-SOURCE employee P6500 (2016-10..2026-09); seam max
      0.135% < 1% gate re-verified at swap (`wage_tail_dane_vs_croma_seam.json`,
      42/42); head 78 + INGLABO sensitivity UNTOUCHED (pandemic gap documented,
      never interpolated). Reproducible `runner/wage_q17_swap.py`; evidence
      block `q17_tail_swap` in wage_j_evidence.json.
- [x] **Q18 APPROVED (user)** `a_t = exp(AEI_t − AEI_0)` on the 57 DERIVED AEI
      months (2022-01..2026-09); log-increments = ΔAEI exactly, no affine
      shift. Tag `aei_exp_transform_ASSUMED` RETAINED (level modeling
      assumption, now user-sanctioned; flag `q18_user_approved`). 63 CNO-70
      months stay ASSUMED sim-only, excluded from calibration.
- [x] **m9 (this commit)** `colombia_committed` j/a wiring + 20 PROVISIONAL
      runs + coverage table. co_exposure (×CO real PIB 15152) BOTZ-only;
      κ/ξ real-calibrated on monthly-REAL spans, ASSUMED scale-aware where
      interpolated (κ=2; ξ: a 6√θ, wage 2.5√θ, share 2.6667√θ); ASSUMED/zero
      months EXCLUDED from calibration (AEI 63, SECOP 43 zeros, labour share
      3 nowcast_tail). `--ai-proxy` ignored in committed mode (Q5 PRIMARY).
      Legacy DIR_NAMES kept (LAWS.one_output_per_run); superseded
      colombia_croma runs overwritten in place; actual a_source in config.json.
      **Verdict: 12/20 VALID** (both Z certificates all_pass; envelopes ok on
      all 12). **8 INVALID = ALL SECOP II I_ai/I cells** (runs 2,5,8,11,19,22,
      25,28; rv_dispersion [+ cd_limit_check on CD]): lumpy procurement-flow
      share, 77 non-contiguous nonzero months, order-of-magnitude jumps →
      real-calibrated θ≈80 (ann. vol ≈894%) → closed-form log-Euler paths
      underflow to s=0 (log 0 → RV/corr nan) or explode; certificates fail
      LOUDLY, no silent flooring/backfill. **USER RULED Q19(a) APPROVED
      (2026-12-10): the 8 cells stay EXCLUDED as documented data findings**
      (REASON.json kept; no flooring/clipping/proxy substitution).
      Details: summary_closed_form.md coverage
      table + INVALID section; per-run REASON.json.
- [x] **Q19(a) APPROVED + GO FINAL (user 2026-12-10):** 8 SECOP I_ai/I
      INVALID cells stay EXCLUDED as documented data findings (REASON.json
      kept; no flooring/clipping/proxy substitution). FINAL pool shrinks to
      **22 = 12 A VALID + 10 B AR2022** (firm 8A+6B=14, worker 4A+4B=8);
      winsor p99.5 GRID-ONLY, c=p95(s), s*=median(s).
- [x] **pool-prep `60445370`** s_manifest.json: 12 VALID entries with
      run_id, j/a cell (+indices), utility, dir/s_path, **sha256 of each
      float64 (1000,121) UNCLIPPED levels npz**, array checks (finite,
      strictly positive, s0=1), j/a provenance; q19a_ruling.excluded_runs
      (8 ids + failed certs); final_pool_plan. npz byte-identical to
      fdc2a494. B pools t=1..120 via [:,1:] (same format as before).
- [ ] **FINAL 12 — GATED, not run yet:** must run against B2's frozen
      `union_pooled_constants.json` (22-run pool); coordinator relays the
      constants SHA; re-run gated on **sha256 match, mismatch = STOP**.
      Then FINAL certs/corr → CI → PR #202 merge (user's). No polling.
- [ ] **POST-FINAL sensitivities (never FITS; parameterized):**
      Q11 m_AI sweep {.01,.05,.10,.25,.50,1}; Q12a NVDA + HS6 847950;
      **quarterly-aggregated SECOP I_ai/I sensitivity (tests the
      monthly-resolution lumpiness hypothesis behind the 8 INVALID cells;
      Q19a user-ordered 2026-12-10)**.

