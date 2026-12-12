# z_convex_in_s FINAL pool completion — PAUSED

- STATUS: PAUSED (user, credit conservation, 2026-12-10)
- PRIORITY: 100
- TAGS: ai,spec,impl,plan
- ISSUE: #205 (pause marker) · design #201 · PR #202 (branch `research/perfect-world-scenario-impl`)
- RESUME HEAD: `cef9163f` (PR #202 OPEN, CI + `bend PROOF.bend` ALL PROOFS CHECK, tree clean)

Durable copy of the volatile `/tmp/zconvex_p2/HANDOFF*.md` state. Work dir:
`research/PERFECT_WORLD_SCENARIO_TASK_ONE/z_convex_in_s/`.

## Landed chain (all bend-green, pushed to PR #202)

| SHA | milestone |
|---|---|
| 746325aa | K_ai/K practitioner retry verdict + m_AI anchor |
| d7edcb35 | GEIH 78/78 monthly aggregates 2016-10..2023-03 (nested-zip + Stata fixes) |
| f7b65c9b | P6500 employee-wage fields 78mo, cov≥.85; thousands-comma fix 2021-11 only |
| 6ffc3c42 | PIM v2 K_ICT/K (4 DANE annexes sha-gated; CPC450100 included; goldens 3.05/2.76/2.83%) |
| 28ca89c4 | j1 = D1/PIB labour share (Q2a), 120mo, nowcast_tail 2026-07..09 ASSUMED |
| 0057f50c | a2 = I_ai/I SECOP jbjy-vk9h 887 contracts / FBKF (Q5), pre-2018-12 zeros flagged |
| b9312ef0 | wage j = employee P6500 real (Q14a), 120mo REAL; DBL_MAX sentinel guarded |
| 806a495b | AEI 57 DERIVED (2-digit Q13a) + 63 ASSUMED (CNO-70, Q15b); tail 42/42 DANE-direct (Q16a, zero Croma) |
| 39d6e5c1 | m8 `runner/committed_data.py` zero-network loaders, 12/12 evidence |
| 2edf387c | Q17 wage tail Croma→DANE swap, full 120mo single-source (seam .135%) |
| fdc2a494 | m9 colombia_committed wiring + Q18 exp(AEI−AEI₀) + 20 PROVISIONAL + coverage |
| 60445370 | pool-prep: 12 VALID unclipped s_paths float64(1000,121) + s_manifest sha256/prov |
| cef9163f | docs: Q19a ruling, 22-run FINAL plan, post-FINAL sens items |

## Settled decisions (do NOT re-ask)

Q1 Colombia/Croma→DANE-direct · Q2a j1=D1/PIB ((D1+B3)/PIB sens) · Q3 interp+nowcast_tail ·
Q4 crosswalk full-window · Q5 SECOP jbjy-vk9h COP/FBKF · Q7a/Q13a AEI 2-digit averaging ·
Q10a K_ai/K = PIM×m_AI=.02 (DERIVED-PARTIAL, never FITS) · Q11 m_AI sweep post-FINAL ·
Q12a NVDA/HS6-847950 sens only · Q14a employee P6500 estimand (INGLABO sens, 5mo pandemic gap never interpolated) ·
Q15b CNO-70 hunt failed → 63mo ASSUMED sim-only · Q16a DANE-direct tail ·
Q17 wage single-source DANE · Q18 a_t=exp(AEI_t−AEI₀) on 57 DERIVED mo (tag `aei_exp_transform_ASSUMED`) ·
Q19a exclude 8 SECOP INVALID cells (ids 2,5,8,11,19,22,25,28), quarterly-SECOP sens POST-FINAL.

## Remaining work (resume order)

1. **B2 — AR2022 rewire + 10 PROVISIONAL** (`{firm_profit,worker_income}/tasks_automation_reinstatement/`):
   rewire runners/calibrate to `runner/committed_data.py` (colombia_committed, same j/a as A;
   ANBERD retired → kaik). Mirror A cells: firm 2j×{botz,kaik,iaii}=6, worker 2j×{aei,iaii}=4
   (`run_all.py _resolve_a_source` authoritative). σ from AR2022 (DOI 10.3982/ECTA19815),
   κ/ξ real-calibrated, ASSUMED mo excluded from log-calib. Run all 10; **certs decide** —
   B's SECOP cells may fail rv_disp like A's (lumpy θ~80); INVALID keep REASON.json,
   no clip/floor/proxy rescue; pool shrinks to ~18 (A12+B6) if so — report deviation loudly.
   POST-CLIP s_arrays.npz. Commit rewire BEFORE runs; commit per milestone.
2. **Re-pool** (`union_pool.py --final`, reads A `s_manifest.json`): A12 + B-VALID,
   pool s[:,1:] t=1..120, winsor p99.5 grid-only, c=p95(s), s*=median(s), b=0.8,
   quantile grid 4001 dedup 1e-5; frac(s>s*)>0 else STOP. Freeze
   `union_pooled_constants.json` + report its **sha256** (gates A FINAL).
   Supersedes pilot consts (firm c4.9688/s*.7051, worker c6.9694/s*.0925) and old FINAL30 union.
3. **A FINAL 12** on pooled constants (sha match else STOP; `run_all.py` exits 1 if <20 VALID —
   expected under Q19a, read verdicts from summary/manifest). Certs: 2nd-diff ≥ −1e-10,
   Jensen ≥ 0, rv_disp ≥ .1, degeneracy guard. Corr **SIM-ONLY** (N=1000, W=120).
4. **B FINAL 10** same constants → certs + sim-only corr → `final_union_report.json` (22 or ~18).
5. **Sens (TASKS.md, post-FINAL)**: Q11 m_AI {.01,.05,.10,.25,.50,1} invariance cert
   (constant m_AI cancels in s_t/s0 — expect invariance, else curve + anchor .10);
   Q12a NVDA + HS6-847950; quarterly-SECOP; uniform-ξ; INGLABO wage sens.
6. Coverage footer + union table → CI green → **user merges PR #202** (merge is user's call;
   #201 close-with-table vs open also user's call).

## Guardrails

- Live-fetch only for new data; committed snapshots are golden (sha256 mismatch = STOP).
  Croma budget ~51/100 per 24h, key in gitignored `.env`, never print. DANE-direct preferred (free).
- `bend PROOF.bend` → ALL PROOFS CHECK before every commit. LAWS.bend human-only.
- Own paths per agent; never edit LAWS/PROOF.bend/other agent's dirs; no force-push; no merge.
- Subagent context discipline: A/A2/B died repeatedly at >600k-char transcripts — spawn fresh
  with this file as handoff, commit EARLY per milestone, resume small-context only.
- Scratch (volatile): `/tmp/zconvex_p2/` — aggregates/, pim/, labour/, secop/, wage/,
  parse_geih.py, rerun_emp.py, tail_download.py, HANDOFF.md, HANDOFF_B2.md, B2_PAUSE_STATE.md.
  Rebuild from committed evidence JSONs if wiped.

## Scratch persisted 2026-12-10 (pause completeness)
- `/tmp/zconvex_p2` handoffs → this dir (`HANDOFF.md`, `HANDOFF_B2.md`); helper scripts (`tail_download.py`, `extend_manifest.py`, `fix_2017q4.py`, `probe_p6500.py`) → `z_convex_in_s/runner/`; run logs + status/prefix JSON → `infra/data/raw/zconvex/logs/`; probe snapshots incl. CNO-hunt CUOC2026/CNO2020 PDFs + BLS/AIOE crosswalk originals → `infra/data/raw/zconvex/probes/`; 5 DANE annex xlsx goldens (sha-gated, live-fetch still authoritative) → `infra/data/raw/zconvex/annexes/`.
- NOT committed: `downloads/` 4.2G GEIH microdata ZIPs (Ley 79 redistribution + size; committed `geih_agg_*.json` aggregates are the sanctioned form, re-fetchable via `download_all.py` + NADA ids in GEIH_MANIFEST); `scratch_committed/` (superseded pilot snapshot, m9 runs are authoritative); `__pycache__`.
