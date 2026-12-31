# Runner — PERFECT_WORLD_SCENARIO TASK ONE

Implements the experiment described in `DESCRIPTION.md`.  
Gate: `bend PROOF.bend` must pass before running.

## Setup

```bash
pip install -r requirements.txt
```

## Run

```bash
cd runner/
python main.py
```

Outputs one JSON file per `(Z, j, a, env_type, source, sweep)` combination  
to `runner/output/`. Each file matches the `res` schema in `DESCRIPTION.md`.

## What runs

**4 parallel iterations** (Z × j pairs):

| Z | j | a |
|---|---|---|
| Profit Π | ILO mean wages W/P | BOTZ ETF |
| Profit Π | ILO mean wages W/P | AI investment share I_ai/I |
| Worker lifetime income | ILO unemployment (1-L/N) | BOTZ ETF |
| Worker lifetime income | ILO unemployment (1-L/N) | AI investment share I_ai/I |

Each iteration × **7 Hendry model types** × **3 sweep points** × **2 sources** (Synthetic + Empirical)  
= **168 total output files**.

## Parameters

| Param | Value | Law |
|---|---|---|
| W | 120 months | `LAWS.window_is_120` |
| Δt | 1/12 year | `LAWS.delta_t_*` |
| M | 1000 paths | — |
| seed | 42 | — |

## Sweep

Three `dynamics` parameter sets (σ_local^(μ), σ̄_local, σ_{σ_local}):

| kappa | sigma_bar | xi |
|---|---|---|
| 1.0 | 0.02 | 0.1 |
| 2.0 | 0.04 | 0.3 |
| 4.0 | 0.08 | 0.6 |

## Output schema

```json
{
  "env": {"Z": "Profit", "j": "ILOWages", "a": "BOTZ", "type": "GECK",
          "source": "Synthetic", "sweep": {...}},
  "output": {"tag": "A", "paths": [[...]], "var_Z": [...], "sigma_rv": [...]},
  "fit": {"R2": 0.0, "AIC": 0.0, "BIC": 0.0, "extras": {}}
}
```

## Data sources

Real data fetched from:
- **ILO ILOSTAT**: `https://sdmx.ilo.org/rest/` (unemployment, wages)  
- **BOTZ ETF**: via `yfinance`

Falls back to synthetic AR(1)/GBM data if APIs are unavailable.  
See `SERIES_IDS.md` for exact series identifiers.
