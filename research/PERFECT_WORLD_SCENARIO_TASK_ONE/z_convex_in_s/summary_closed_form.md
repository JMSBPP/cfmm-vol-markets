# Closed-form branches (subagent A) — summary

j_mode: colombia_croma (ai_proxy=botz, labour_share=constructed)
constants: {"firm_profit": {"c": 3.1850059780728475, "s_star": 0.9273332153357632, "b": 0.8}, "worker_income": {"c": 17.912610675442092, "s_star": 0.9677008680278897, "b": 0.8}}

| run_id | Z | U | dir | valid | corr (SIM-ONLY) | RV disp | envelope |
|---|---|---|---|---|---|---|---|
| 0 | firm_profit | ces | j0a0_wage_kail_botz | True | -0.0192 | 0.232 | ok |
| 6 | firm_profit | cobb_douglas | j0a0_wage_kail_botz | True | +0.0111 | 0.232 | ok |
| 1 | firm_profit | ces | j0a1_wage_kaik | True | -0.0588 | 0.276 | not-applicable |
| 7 | firm_profit | cobb_douglas | j0a1_wage_kaik | True | +0.0085 | 0.262 | not-applicable |
| 2 | firm_profit | ces | j0a2_wage_iaii | True | +0.0147 | 0.231 | ok |
| 8 | firm_profit | cobb_douglas | j0a2_wage_iaii | True | -0.0835 | 0.244 | ok |
| 3 | firm_profit | ces | j1a0_share_kail | True | +0.0089 | 0.228 | ok |
| 9 | firm_profit | cobb_douglas | j1a0_share_kail | True | -0.0094 | 0.236 | ok |
| 4 | firm_profit | ces | j1a1_share_kaik | True | +0.0183 | 0.248 | not-applicable |
| 10 | firm_profit | cobb_douglas | j1a1_share_kaik | True | -0.0156 | 0.256 | not-applicable |
| 5 | firm_profit | ces | j1a2_share_iaii_rd | True | -0.0204 | 0.220 | ok |
| 11 | firm_profit | cobb_douglas | j1a2_share_iaii_rd | True | -0.0161 | 0.230 | ok |
| 18 | worker_income | ces | j0a0_unemp_aei | True | +0.0936 | 0.185 | not-applicable |
| 24 | worker_income | cobb_douglas | j0a0_unemp_aei | True | +0.1228 | 0.175 | not-applicable |
| 19 | worker_income | ces | j0a1_unemp_iaii_botz | True | +0.0479 | 0.168 | ok |
| 25 | worker_income | cobb_douglas | j0a1_unemp_iaii_botz | True | +0.0754 | 0.171 | ok |
| 21 | worker_income | ces | j1a0_wage_aei | True | -0.0019 | 0.274 | not-applicable |
| 27 | worker_income | cobb_douglas | j1a0_wage_aei | True | +0.0019 | 0.278 | not-applicable |
| 22 | worker_income | ces | j1a1_wage_iaii_rd | True | -0.0478 | 0.242 | ok |
| 28 | worker_income | cobb_douglas | j1a1_wage_iaii_rd | True | -0.1023 | 0.231 | ok |

20/20 VALID; headline corr is simulation-only.
INVALID runs carry REASON.json and are excluded from any headline.

Constants FINAL — B's UNION pool (all 30 runs) relayed by the coordinator; cert grids used EXACTLY as relayed. s arrays unchanged (constants-independent): s_manifest.json + per-run s_paths.npz.
