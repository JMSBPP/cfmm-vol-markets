# New Task

- STATUS: CLOSED
- PRIORITY: 90
- TAGS: dev_ops,ai

Sync d2p/cfmm-vol-markets

  - Create uhi11 branch and sync it with JMSBPP/cfmm-vol-markets develop branch current state
  - Identify main deliverable feature
  - Leave only branches on d2p-finance bee main uhi11, reactive-buildathon_2026_12_03 all synced with develop


## Main deliverable feature (identified 2026-12-02, from develop `ee15cc3` + merged PRs #172–#198)

Realized-variance pipeline on the typed tick lattice:
- `TickRealizedVariance` / `TickRealizedVolatility` (PRs #175, #177, #186) with Algebra oracle differential tests (Seaport differential template, #188/#189/#191)
- `InputVolatility` entry point (#198) and the realized-variance refactor (#195/#196)
- ExecFrame `setWindow` execution frame (#193) and LiquidityKernel → ProtocolSync/Controllers/Exposure/Token migration (#185)
- Local `just RunApp` compile-and-deploy path (#172)

## Decisions (2026-12-02)

- Syncs reach d2p-finance via PR only (fork → upstream), never direct push.
- `uhi11` and `reactive-buildathon_2026_12_03` = copies of fork `origin/develop` (`ee15cc3`).
- `main` synced via PR.
- Old upstream branches (`develop`, `master`, `uhi10`, `vol-position`, `feat/plank`, `exp/mev_tax_model_one`) to be deleted. Their upstream-only commits are old PR merge commits, except `feat/plank` (139) and `exp/mev_tax_model_one` (156).
