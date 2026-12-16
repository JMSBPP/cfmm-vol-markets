# CES utility — closed-form MRS

`U(j,a) = [α j^ρ + (1−α) a^ρ]^(1/ρ)`, baseline **α = 0.5**, one calibrated ρ
(ρ < 1, ρ ≠ 0; calibration from real-data moments — subagent A).

`s = MRS = (α/(1−α)) · (j/a)^(ρ−1)` — computed **per path** from simulated
(j_t, a_t); no other input (law `s_from_simulated_j_a`).

Sub-runs: Π → 2 j × 3 a = 6; worker → 2 j × 2 a = 4. Each sub-run: runner,
Bool certificates, summary.md with metadata block (model/session/date/agent),
corr headline labeled simulation-only, real-data anchor column.

ρ→0 must reproduce `cobb_douglas/` (consistency check). ρ/α sensitivity is a
follow-up iteration (TASKS.md).