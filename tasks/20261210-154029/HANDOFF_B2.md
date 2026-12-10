# HANDOFF — subagent B2 (replaces B) — z_convex_in_s AR2022 re-run + re-pool of 22

You are B2 for the z_convex_in_s experiment (issue #201, PR #202). Work ONLY in this worktree:
`/home/jmsbpp/apps/vol-markets/.worktrees/research-perfect-world-impl`, branch
`research/perfect-world-scenario-impl`. All paths below relative to
`research/PERFECT_WORLD_SCENARIO_TASK_ONE/z_convex_in_s/`.

## Read FIRST (in this order)
1. `/tmp/zconvex_p2/HANDOFF.md` — A-side handoff, rulings Q1–Q18 (all settled, never re-ask).
2. `s_manifest.json` (repo root of z_convex_in_s) — pooling conventions (authoritative).
3. `runner/committed_data.py` — ZERO-NETWORK loaders of committed DANE/Banrep/BOTZ snapshots.
4. `firm_profit/tasks_automation_reinstatement/` — your predecessor's full AR runner
   (calibrate.py, model.py, kernel.py, runner.py, union_pool.py, validate.py, s_arrays.npz,
   union_pooled_constants.json, final_union_report.json). `worker_income/tasks_automation_reinstatement/`
   has runner.py + s_arrays.npz.

## Settled rulings that bind you
- Q1: Colombia. Q14a+Q17: wage j = employee P6500 (P6430∈{1,2,3}, fex-weighted, Cabecera+Resto),
  FULL 120mo single-source DANE-direct; consumption wage = /IPC 15000; product wage = /GDP deflator.
  INGLABO is sensitivity only (5mo pandemic gap, never interpolated into baseline).
- Q2a: labour share j1 = D1/PIB (DANE PIB Enfoque Ingreso), 117 DERIVED mo + 3 nowcast_tail ASSUMED
  (2026-07/08/09, excluded from calibration). (D1+B3)/PIB is sensitivity only.
- Q13a/Q15/Q18: AEI at 2-digit ISCO-08, 57 DERIVED mo (2022-01..2026-09), a_t = exp(AEI_t − AEI_0)
  (user-approved, tag `aei_exp_transform_ASSUMED` retained); 63 CNO-70 months ASSUMED sim-only,
  excluded from calibration.
- K_ai/K = (K_ICT/K)_PIM × m_AI=.02, DERIVED-PARTIAL, never FITS. BOTZ a-side gets CO-exposure
  ×CO real PIB (Banrep 15152); other a-sides do NOT.
- **Q19a (NEW, user-approved)**: the 8 SECOP I_ai/I cells in A's CES/CD branches are permanently
  excluded as INVALID data findings (lumpy procurement flow, θ≈80). **The FINAL pool is 22 runs:
  firm 14 = A8 + B6; worker 8 = A4 + B4.** Never pool 30 again.
- A3 is concurrently pushing an updated `s_manifest.json` + s_paths for its 12 VALID runs
  (pool-prep milestone). You never edit `s_manifest.json` or A's files — read-only.

## Why you exist
B's old FINAL (commit 0953b695) is STALE: nominal BOTZ without deflator, ANBERD×.5 proxy,
a-slot layout differing from A's. The AR/CES corr gap was confounded by wiring. You re-run all
10 AR2022 runs on the SAME `colombia_committed` wiring A3 used, then re-pool 22.

## Orders (commit EARLY at every milestone; report SHAs)
1. `git fetch && rebase` on origin HEAD first. Rewire the AR runners (both firm and worker
   tasks_automation_reinstatement) to `runner/committed_data.py` loaders — ZERO network.
   j/a definitions must match A's committed cells: firm j ∈ {product wage, D1/PIB share},
   worker j ∈ {TD unemployment, consumption wage}; a ∈ {botz (K_ai/L, ×CO PIB), kaik (K_ai/K PIM),
   aei (worker only, exp-transform)}. ANBERD is retired — its slot becomes kaik.
   AR model stays: numeric MRS root-find, σ calibrated to AR2022 (DOI 10.3982/ECTA19815,
   cite in calibration.json); κ/ξ real-calibrated from committed monthly series, ASSUMED months
   excluded, interpolation scale-aware + flagged ASSUMED. Regenerate calibration.json (old is stale).
   Re-run 10 PROVISIONAL; regenerate `s_arrays.npz` float64 (1000,121) POST-CLIP levels +
   `s_arrays_manifest.json` in BOTH dirs. Commit path-scoped, bend gate, push, report SHA.
2. Re-pool 22. Check `s_manifest.json`: it must show A3's 12-VALID pool-prep update (not the
   A-only 20-run pilot). If not landed yet, do NOT pool — finish order 1, report, and END
   (coordinator resumes you). If landed: union pool per the manifest conventions —
   t=1..120 only ([:,1:]), A UNCLIPPED / B POST-CLIP, winsor p99.5 for constants/grid cap ONLY,
   c=p95(s), s*=median(s), b=0.8, quantile grid 4001 pts deduped min relative spacing 1e-5,
   endpoints ±1%. Degeneracy guard: frac(s>s*)>0 for every run (≈0 = STOP, report).
   Write `union_pooled_constants.json` (both z) with status "FINAL UNION 22 (A12+B10)",
   manifest_commit, sha256 of inputs. Commit EARLY + push. Report the file's sha256 — A3's
   FINAL 12 is gated on that hash.
3. FINAL 10 AR runs against the frozen constants (re-hash gate: mismatch = STOP).
   Certificates per run: convexity divided-diff tol 1e-10*max(1,mean|Z|); Jensen gap ≥ 0 on all
   121 levels; rv_dispersion std/mean ≥ .1; degeneracy frac(s>s*) guard. corr(Z, σ_RV)
   SIMULATION-ONLY (N=1000, W=120) — label everywhere, real data calibrates only.
   INVALID runs get REASON.json, never silent flooring/clipping/backfill beyond the documented
   AR box clip. Update summary.md + validation.json. Commit + push. Report verdicts + corr.
4. END with a report: SHAs, 10 verdicts, constants sha256, corr values, STOPs. The 22-run
   final_union_report.json + Q11 m_AI sweep happen AFTER A3's FINAL 12 (coordinator orchestrates;
   do not wait or poll for them).

## Hard gates (every milestone)
- `bend PROOF.bend` → ALL PROOFS CHECK before every commit. LAWS.bend/PROOF.bend are human-only —
  NEVER edit them.
- Own paths only: the two `tasks_automation_reinstatement/` dirs (+ their pool files). Never touch
  A's ces/cobb_douglas dirs, `runner/` (read-only), `s_manifest.json`, ROOT.md, TASKS.md.
- Rebase before push; no force-push; NEVER merge PR #202 (user's call).
- Zero-network: committed loaders only. No Croma calls. Never print .env keys.
- ASSUMED/DERIVED tags everywhere; nothing labeled FITS unless genuinely fitted.
- Commit EARLY and per milestone — your predecessors died repeatedly with uncommitted work.
