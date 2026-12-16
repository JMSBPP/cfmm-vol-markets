# GEIH aggregate manifest — caveats & parser guards

Companion to `GEIH_MANIFEST.json` (per-month provenance: sid/fid/url/zip_sha256/
bytes/format/factor_var + weighted aggregates). Ley 79/1993: **aggregates only**,
never microdata rows.

## ★ DBL_MAX missing-value sentinel (2017-Q4) — DO NOT REINTRODUCE

**Quirk:** DANE's **2017-09, 2017-10, 2017-11, 2017-12** GEIH CSV exports
(comma-delimited, quoted headers — unlike the usual semicolon/decimal-comma
files) encode **missing** `P6500` (wage) and `INGLABO` (labour income) as the
IEEE double maximum:

```
1.79769313486232e+308   (≈ DBL_MAX)
```

A naive parser treats this as a *positive* wage. Then `fex × value` overflows
to `Infinity`, the weighted mean becomes `Infinity`, and the missing-value
counter stays 0 → **bogus `emp_coverage_frac = 1.0`**. `json.dump` writes
non-standard `Infinity` literals that poison downstream JSON.

**Affected fields (per month):** `p6500_wmean_emp`, `wmean_inglabo_pos`,
`wmean_inglabo_nonneg`, `sum_fex_x_inglabo_pos`, `sum_fex_x_inglabo_nonneg`,
`emp_coverage_frac` (and the manifest mirror entries).

**Guard (in `runner/parse_geih.py`):**
- `_num()` returns `None` when `not math.isfinite(v)` **or** `abs(v) >= 1e30`.
- pandas path masks weight/income/wage columns with `.where(x.abs() < 1e30)`.
- `runner/rerun_emp.py` asserts **all float values finite** before writing.
- `runner/wage_j.py` raises `STOP` on any non-finite nominal wage.

**Repair (post-milestone-2 correction, commit `b9312ef0`):** the 4 aggregates
were re-parsed with the guard. Coverage fell from bogus 1.0 to real
**.8840–.9071**; P6500 weighted means became finite **1.12–1.22 M COP**
(healthy neighbour 2017-08: .9097 / 1.24 M). Hard gates (`employed_total`,
`n_employed`, `sum_fex_all`, `occ_shares`) were verified **unchanged**.
Diff evidence: `geih_sentinel_fix_diffs.json`. Pushed milestone-2 history
(`f7b65c9b`) was **not** rewritten.

**Rule for future parsers:** any GEIH numeric field with `|v| >= 1e30` or
non-finite ⇒ **MISSING**, never a value. Check every aggregate for
`Infinity`/`NaN` literals before committing.

## Other parser quirks (already guarded)

- **US-style thousands commas** in `P6500` (semicolon files, e.g. 2021-11):
  `_THOUS = ^[1-9]\d{0,2}(,\d{3})+(\.\d+)?$` → strip commas. Without this,
  "1,383,519.83" parses as 1.38 → coverage .5099 instead of .9495.
- **Nested ZIPs** (2022-05/-09/-10): outer zip contains
  `GEIH_*_Marco_2018/{CSV.zip|CSV 4.zip,DTA.zip,SAV.zip}`; inner CSV zip opened
  via `BytesIO`.
- **Malformed duplicate upload** (2021-09 fid 20676): replaced with clean Stata
  fid 20772 (catalog 701), parsed via `pandas.read_stata`.
- **Variable name drift:** weight `fex_c_2011` (≤2019) / `FEX_C`/`FEX_C18`
  (2020+); occupation `OFICIO` / `Oficio` (2020-03..07) / `OFICIO_C8` (2022+).
  Parser `.upper()`s and prefers `OFICIO_C8`.
- **Pandemic INGLABO gap:** 2020-03..07 ~90 % missing → INGLABO **NOT REAL**
  there (never interpolate into baseline); employee P6500 coverage stays
  .91–.96 (REAL).

## Committed-data consumption (milestone 8)

`z_convex_in_s/runner/committed_data.py` is the ZERO-NETWORK consumer of the
committed artifacts in this directory (GEIH aggregates, wage_j_monthly.json,
labour_share_monthly.json, aei_2digit_monthly.json, kstock_pim_v2_monthly.json,
secop_ai_monthly.json, botz.json, croma_* snapshots). Loader test evidence:
`committed_loaders_evidence.json` (12 loaders, all finite).

**Q17 APPROVED (user) — wage j tail single-source swap DONE:** the 42 Croma
tail months (2023-04..2026-09) of `wage_j_monthly.json` were replaced by the
committed DANE-direct GEIH aggregates (`geih_agg_<month>.json`,
`p6500_wmean_emp`, same employee P6500 estimand, same IPC 15000 deflator).
Wage j is now a FULL 120mo single-source DANE-direct series (per-month
`source=geih_dane_micro_aggregate`, flag `q17_dane_direct_tail_swap_APPROVED`).
Seam gate re-verified at swap time: max rel diff vs Croma **0.135% < 1%**
(42/42 months, `wage_tail_dane_vs_croma_seam.json`); head 78 months UNTOUCHED;
INGLABO sensitivity UNTOUCHED (pandemic 2020-03..07 gap stays documented,
never interpolated into baseline). Reproducible ZERO-network script:
`z_convex_in_s/runner/wage_q17_swap.py`; evidence block `q17_tail_swap` in
`wage_j_evidence.json` (historical Croma `tail_provenance` retained,
marked SUPERSEDED).

AEI loader returns the 57 DERIVED
months only (NEGATIVE values; Q18 provisional exp transform tagged
`aei_exp_transform_ASSUMED`); SECOP loader returns 77 nonzero months (43 zeros
excluded from log-calibration).

## Window

- Head 78 mo **2016-10..2023-03** (milestones 1–2, DANE-direct).
- Tail 42 mo **2023-04..2026-09** (Q16a extension, DANE-direct NADA catalogs
  782/819/853/900; `OFICIO_C8` ISCO-08 4-digit, coverage ~.98). See
  `geih_tail_availability_probe.json` + tail manifest entries.
