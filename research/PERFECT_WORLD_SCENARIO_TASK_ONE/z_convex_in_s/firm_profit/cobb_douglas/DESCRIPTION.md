# Cobb-Douglas utility — ρ→0 limit of CES

`U(j,a) = j^α a^(1−α)`, baseline **α = 0.5**.

`s = MRS = (α/(1−α)) · (a/j)` → at α = 0.5, `s = a/j`. Computed **per path**
from simulated (j_t, a_t). Doubles as the free consistency check on the CES
implementation (ρ→0 limit).

Sub-runs: Π → 2 j × 3 a = 6; worker → 2 j × 2 a = 4. Same artifact contract
as `../ces/DESCRIPTION.md`.