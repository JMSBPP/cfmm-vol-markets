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
- [ ] Resolve TBD series before real-data runs of those pairs: STAN ICT
      capital share (K_ai/K), AEI time-series construction (w24196 weights ×
      employment-by-occupation). Until then those pairs are simulation-only.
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