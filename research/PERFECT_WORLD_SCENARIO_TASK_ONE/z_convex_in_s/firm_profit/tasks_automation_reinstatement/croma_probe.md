# Croma API read-only probe — AR(2022) branch series discovery (subagent-B)

Date: 2026-12-10 · agent: subagent-B · session: pr202-research-perfect-world
Status: PROBE ONLY (read-only). **Subagent A owns the Croma fetcher + j/deflator
series discovery**; this document records B's AR-specific findings so A's
fetcher and the coordinator can use them. No parallel fetcher was built.
Credentials: `VOL_MARKETS_CROMA_API_KEY` + `VOL_MARKETS_CROMA_API_URL`
(= `https://api.croma.run`) from repo-root `.env` (gitignored; never
printed/committed).

## API surface (probed 2026-12-10)

- `GET /catalog` → 200 (public). `GET /openapi` public. `/`, `/v1`, `/v1/series`,
  `/docs`, `/openapi.json` → 404 `endpoint_not_found` ("See /catalog").
- All data endpoints are **POST + `Authorization: Bearer`**.
- Rate limit: typically **100 requests / 24h** per endpoint — budget probes.
- Endpoint schemas saved (scratch): `/tmp/croma_ar_endpoints.json`.

## AR-relevant endpoints and candidate series

| endpoint id | path | AR use |
|---|---|---|
| `dane-labour-market` | `/co/dane/labour-market/v1` | GEIH national monthly since 2001. `indicator_code` incl. `unemployment_rate` (TD), `employment_rate` (TO), `participation_rate`, `underemployment_rate`, `employed`, `labour_force`, `population`; filters `territory_code` (DIVIPOLA), `territory_level`, `period_type`, `domain`, `from_date`. **worker j1 = TO/100 (or 1−TD/100)** — direct Colombian replacement of FRED UNRATE. |
| `banrep-series-search` / `banrep-series` | `/co/banrep/series-search/v1`, `/co/banrep/series/v1` | ~850 central-bank series. **CPI code 15000** → Colombian consumption deflator (replaces CPIAUCSL); GDP series → product-wage deflator candidate (replaces GDPDEF). Search first, then read by `id`. |
| `dane-microdata-query` (+ `dane-microdata-variables`) | `/co/dane-microdata/query/v1`, `/co/dane-microdata/variables/v1` | GEIH microdata: **`INGLABO`** monthly labour income → wage level for firm j1 (real product wage) and worker j2 (real consumption wage) once deflated by Colombian CPI/GDP deflator. Occupation codes available → **AEI-style exposure weights feasible** (worker a1) but need an exposure crosswalk (ASSUMED unless sourced). Labour share (firm j2) needs a GDP denominator (quarterly; monthly interp flagged). |
| `dane-microdata-entic` | `/co/dane-microdata/entic/v1` | ENTIC Hogares **annual** household ICT survey. **`IV10R30C1` = "used AI tools via internet (1=yes)"** → Colombian AI-adoption proxy candidate. Caveats: HOUSEHOLD not firm automation; ANNUAL not monthly. |
| `dane-microdata-emicron` | `/co/dane-microdata/emicron/v1` | EMICRON microenterprises (`ict` module) — alternative Colombian technology-adoption source (micro-business, not economy-wide automation). |

Not relevant: Supersociedades, Rama Judicial, poverty/municipal endpoints.

## Automation (a-series) gap — RESOLVED (USER Q2, 2026-12-10)

**No Colombian ANBERD / robot-stock equivalent exists in the catalog.**
**USER Q2 RESOLVED 2026-12-10:** the a-side stays an INTERNATIONAL index —
BOTZ primary (NOMINAL USD per manifest `botz.deflator=NONE`, geo+currency
mismatch caveat), ANBERD retained as labeled proxy with geo-mismatch caveat.
Colombian-exposure normalization `a_t=(X_t/X_0)·(PIB_CO_t/PIB_CO_0)` (Banrep
REAL PIB 15152, rebased at window start) is **A's implementation**; B consumes
via the manifest when published — PROVISIONAL nominal until then. NVDA later
sensitivity; Anthropic private → no series. wb_patents/wb_rd/secop_ai SHELVED
as later robustness; intensity form (÷PIB) later sensitivity. **ENTIC RULED
OUT** (2024 cross-section, not a monthly series); EMICRON not used. STAN
K_ai/L and K_ai/K remain TBD → firm a1 stays sim-only (labeled).

## Wiring contract (B side) — LIVE @ manifest d189994e

`calibrate.py` default `J_SOURCE="COLOMBIA_CROMA"` (user decision 2026-12-10).
A's manifest is PUBLISHED at `infra/data/croma/manifest.json` @ **d189994e**
(44 sanitized RAW snapshots). B consumes it READ-ONLY via **`croma_raw.py`**:
monkey-patches `croma._post` to serve the committed RAW snapshots (matched by
request path+body, full `{request,status,response}`), reusing A's exact
parsers (`fetch_unemployment`, `fetch_geih_wage`, `fetch_ipc`,
`fetch_gdp_deflator`) — **zero network, zero quota, no forked mappings, no
writes into A's cache**. 20 snapshots consumed, all status 200.
`US_FRED` remains an env-overridable (`J_SOURCE=US_FRED`) **SUPERSEDED pilot**
mode; `GLOBAL_ASSUMED` unchanged. Colombian IPC 15000 / GDP deflator
(PIB 15151/15152) apply to the WAGE j-side ONLY; BOTZ stays NOMINAL per
manifest; anything not estimable from Colombian sources stays explicitly
ASSUMED (firm j2 labour share interim until A's Q4 constructed series).
Coverage GAPs flagged, zero backfill: GEIH wage 2023-01..2026-09 (43 mo,
15 real anchors); GDP deflator 2016-12..2026-09 (2-month leading gap).
