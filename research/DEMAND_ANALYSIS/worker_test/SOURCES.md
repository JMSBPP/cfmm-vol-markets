# Published work that already covers steps 1 and 2 (searched 2026-12-31)

Step 1: score jobs by AI exposure from the monthly US survey (CPS). Step 2: follow workers and measure who loses work.

| Study | What it does | Finding |
|---|---|---|
| [Cleveland Fed, Cline and Kaymak, Nov 2026](https://www.clevelandfed.org/publications/economic-commentary/2026/ec-202626-job-finding-and-unemployment-in-the-age-of-ai) (read in full) | Links the same workers month to month; ages 23-54; three exposure scores | Unemployment up about 1 point more in the most exposed jobs. **Job finding fell about 6 points more; job separation shows no robust link** |
| [human-vc/ai-exposure-unemployment](https://github.com/human-vc/ai-exposure-unemployment) (README and code read, not run) | Public code: CPS Jan 2015 - Sep 2026, Felten scores, 2010/2018 job codes, one-year links | Same-month comparison: gap between top and bottom fifths up 0.50 points (0.07 to 0.91) since 2022 |
| [Dominski, Boes and Lee, arXiv 2507.08244](https://arxiv.org/abs/2507.08244) (abstract) | Exposure by AI capability stage, CPS to June 2026 | No overall rise in unemployment; fewer workers under 30, "less entry rather than more layoffs" |
| [Frank, Ahn and Moro, arXiv 2308.02624](https://arxiv.org/abs/2308.02624) (abstract) | State unemployment-insurance data, 2010-2020 | Single exposure scores predict neither unemployment rates nor separations; a combination does. **Evidence against our approach** |
| [Boston College CRR, June 2026](https://crr.bc.edu/wp-content/uploads/2026/06/IB_26-13.pdf) (search excerpt) | Linked CPS, older workers | Exposed older workers somewhat more likely to leave work |

None of them relates these outcomes to AI *variance*. People looking for a first job have no last occupation, so none of these measures sees them.

## Consequences
1. **Reuse:** the public repo does the download, the exposure scores and the job-code bridge. It has no licence, so run it locally from its own checkout and cite it; do not copy its code here.
2. **The approved main outcome looks wrong.** We planned to test job *loss*. The Cleveland Fed finds the harm in slower job *finding*, and no robust evidence of more separations. Unemployment by exposure captures both and needs no linking of workers.
3. **Proposed main outcome (needs approval):** change over three months in the unemployment gap between the most and least exposed fifths. Decided from published work, before relating any worker outcome to AI variance.
4. **Outcome (2026-12-31):** approved, but a simulated power check then showed this survey is too noisy. See Amendment 2 of the design.
