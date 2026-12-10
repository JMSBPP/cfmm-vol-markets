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

## Automation (a-series) gap — NO silent substitution

**No Colombian ANBERD / robot-stock equivalent exists in the catalog.**
Options for a3 (I_ai/I) and the a-mapping, **user/coordinator decision required**:

1. **Keep US ANBERD share (and/or BOTZ) as a GLOBAL TECHNOLOGY proxy** with an
   explicit geographic-mismatch caveat (coordinator already approved BOTZ as
   tradable a-proxy with caveat; ANBERD-as-global-tech is the analogous option).
2. **ENTIC household AI-use (`IV10R30C1`)** — Colombian, but household-level
   and annual (interpolation to monthly would be ASSUMED and flagged).
3. **EMICRON `ict` module** — Colombian micro-business adoption; coverage
   limited to microenterprises.
4. **sim-only a** (fully ASSUMED dynamics, labeled).

STAN K_ai/L and K_ai/K remain TBD → firm a1 stays sim-only (labeled).

## Wiring contract (B side)

`calibrate.py` default `J_SOURCE="COLOMBIA_CROMA"` (user decision 2026-12-10).
It **fails loudly** (`RuntimeError`) until A publishes a Croma manifest at one
of: `infra/data/croma/manifest.json`, `infra/data/raw/zconvex/croma_manifest.json`,
`infra/data/raw/croma/manifest.json` (schema to be confirmed when A publishes;
then `NotImplementedError` until the series mapping is wired). `US_FRED`
remains as an env-overridable (`J_SOURCE=US_FRED`) **SUPERSEDED pilot** mode;
`GLOBAL_ASSUMED` unchanged. Colombian CPI replaces CPIAUCSL/GDPDEF; anything
not estimable from Colombian sources stays explicitly ASSUMED.
