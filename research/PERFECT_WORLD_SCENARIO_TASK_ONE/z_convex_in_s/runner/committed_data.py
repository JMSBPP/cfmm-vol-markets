"""committed_data.py — ZERO-NETWORK loaders for the committed PROVISIONAL series.

Reads the committed RAW snapshots + monthly JSONs (infra/data/raw/zconvex/) and
returns record dicts {source:'real', provider, periods, values, freq:'M', ...}
compatible with pipeline._a_side / calibrate j-side. NO live requests, NO Croma
budget, NO /tmp dependency. Every series is the live-fetched, sha256-provenanced
artifact committed in milestones 1-7 (see SERIES_IDS.md + per-series evidence).

Coverage doctrine: REAL = directly observed; DERIVED = constructed from real
anchors (PIM, crosswalk, quarterly->monthly interp); ASSUMED = sim-only flagged
slots (AEI CNO-70 early window, m_AI, secop pre-history zeros, labour nowcast
tail). ASSUMED months are EXCLUDED from the calibration span (no backfill) and
listed in the run coverage table — never silently filled.
"""
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = Path(os.environ.get('ZCONVEX_RAW', HERE.parents[1] / 'infra' / 'data' / 'raw' / 'zconvex'))
WINDOW_START, WINDOW_END = '2016-10', '2026-09'


def _months():
    return pd.period_range(WINDOW_START, WINDOW_END, freq='M')


def _load(name):
    return json.loads((RAW / name).read_text())


def _snap(name):
    return _load(f'croma_{name}.json')['response']['data']


def _dane_labour(snap_prefix, indicator):
    rows = []
    for p in (1, 2):
        f = RAW / f'croma_{snap_prefix}_p{p}.json'
        if f.exists():
            rows += json.loads(f.read_text())['response']['data'].get('results', [])
    rows = [r for r in rows if r.get('value') is not None
            and r.get('indicator_code') == indicator]
    rows.sort(key=lambda r: r['period'])
    return {'source': 'real', 'freq': 'M',
            'periods': [r['period'][:7] for r in rows],
            'values': [float(r['value']) for r in rows], 'n_obs': len(rows)}


def unemployment():
    r = _dane_labour('dane_unemp', 'unemployment_rate')
    r['provider'] = 'DANE GEIH national monthly TD (committed snapshot croma_dane_unemp_p1/p2)'
    return r


def employed():
    r = _dane_labour('dane_employed', 'employed')
    r['provider'] = 'DANE GEIH national monthly employed count, thousands (committed)'
    r['unit'] = 'thousands_of_people'
    return r


def _banrep_obs(snap):
    obs = [o for o in _snap(snap).get('observations', []) if o.get('value') is not None]
    obs.sort(key=lambda o: o['date'])
    return obs


def _q_to_monthly(qs):
    """quarterly Series (index = quarter-end month) -> monthly inside-interp
    over the full anchor span, then slice the window (no backfill/tail-fill)."""
    full = pd.period_range(qs.index[0], _months()[-1], freq='M')
    ms = qs.reindex(full).interpolate('linear', limit_area='inside').reindex(_months())
    ok = ms.notna()
    ms = ms[ok]
    return [str(p) for p in ms.index], [float(v) for v in ms.values], int(ok.sum())


def pib_real_monthly():
    obs = _banrep_obs('banrep_pib_real')
    qs = pd.Series([float(o['value']) for o in obs],
                   index=pd.PeriodIndex([o['date'][:7] for o in obs], freq='M'))
    per, val, n = _q_to_monthly(qs)
    return {'source': 'real', 'freq': 'M', 'periods': per, 'values': val, 'n_obs': n,
            'provider': 'Banrep PIB real 15152 (quarterly->monthly inside-interp, committed)',
            'unit': 'billions COP (2015 prices)'}


def gdp_deflator_monthly():
    nom = {o['date'][:7]: float(o['value']) for o in _banrep_obs('banrep_pib_nom')}
    real = {o['date'][:7]: float(o['value']) for o in _banrep_obs('banrep_pib_real')}
    common = sorted(set(nom) & set(real))
    qs = pd.Series([nom[q] / real[q] * 100.0 for q in common],
                   index=pd.PeriodIndex(common, freq='M'))
    per, val, n = _q_to_monthly(qs)
    return {'source': 'real', 'freq': 'M', 'periods': per, 'values': val, 'n_obs': n,
            'provider': 'Banrep PIB 15151/15152 GDP deflator (quarterly->monthly, committed)'}


def ipc_monthly():
    obs = _banrep_obs('banrep_ipc')
    return {'source': 'real', 'freq': 'M',
            'periods': [str(pd.Period(o['date'][:7], 'M')) for o in obs],
            'values': [float(o['value']) for o in obs], 'n_obs': len(obs),
            'provider': 'Banrep IPC 15000 monthly dic/2018=100 (committed)'}


def botz():
    d = _load('botz.json')
    return {'source': 'real', 'freq': 'M', 'periods': d['periods'],
            'values': d['values'], 'n_obs': len(d['values']),
            'provider': 'yfinance BOTZ monthly close (committed botz.json)'}


def wage_consumption():
    rows = _load('wage_j_monthly.json')
    return {'source': 'real', 'freq': 'M',
            'periods': [r['month'] for r in rows],
            'values': [float(r['real_consumption_wage_cop_dic2018']) for r in rows],
            'n_obs': len(rows), 'n_observed_months': len(rows),
            'provider': 'Q14a employee P6500 real consumption wage (IPC15000, dic/2018=100), FULL 120mo REAL',
            'note': 'FULL 120mo SINGLE-SOURCE DANE-direct (Q17 APPROVED tail '
                    'swap: 42 Croma tail months replaced by committed '
                    'geih_agg_* p6500_wmean_emp; seam max 0.135% < 1% gate); '
                    'wage_j_evidence.json q17_tail_swap'}


def wage_product():
    """firm j0 real PRODUCT wage = employee P6500 nominal / GDP deflator
    (15151/15152 quarterly->monthly). Same Q14a employee estimand, product
    deflator. GDP deflator interpolated -> kappa/xi ASSUMED."""
    rows = _load('wage_j_monthly.json')
    w = pd.Series([float(r['p6500_nom_cop']) for r in rows],
                  index=pd.PeriodIndex([r['month'] for r in rows], freq='M'))
    d = gdp_deflator_monthly()
    ds = pd.Series(d['values'], index=pd.PeriodIndex(d['periods'], freq='M'))
    ds = ds.reindex(w.index).interpolate('linear', limit_area='inside')
    d0 = float(ds.dropna().iloc[0])
    real = (w / ds * d0).dropna()
    return {'source': 'real', 'freq': 'M',
            'periods': [str(p) for p in real.index],
            'values': [float(v) for v in real.values], 'n_obs': len(real),
            'n_observed_months': len(real), 'interpolated_deflator': True,
            'provider': 'Q14a employee P6500 real PRODUCT wage (GDP deflator 15151/15152)',
            'note': 'employee P6500 nominal / Colombian GDP deflator; quarterly deflator interp'}


def labour_share():
    d = _load('labour_share_monthly.json')
    rows = d['series']
    return {'source': 'real', 'freq': 'M',
            'periods': [r['month'] for r in rows],
            'values': [float(r['j1_D1_over_PIB']) for r in rows],
            'n_obs': len(rows), 'n_observed_months': len(rows),
            'flags': {r['month']: r['flags'] for r in rows if r['flags']},
            'provider': 'Q2a labour share j1 = D1/PIB (DANE PIB Enfoque Ingreso, committed)',
            'note': '117 REAL-anchored + 3 ASSUMED nowcast tail 2026-07/08/09; quarterly->monthly interp'}


def aei():
    rows = _load('aei_2digit_monthly.json')
    der = [r for r in rows if r['status'] == 'DERIVED' and r['aei'] is not None]
    assumed = [r['month'] for r in rows if r['status'] == 'ASSUMED']
    return {'source': 'real', 'freq': 'M',
            'periods': [r['month'] for r in der],
            'values': [float(r['aei']) for r in der],
            'n_obs': len(der), 'n_observed_months': len(der),
            'assumed_months': assumed, 'derived_months': len(der),
            'provider': 'Q13a AEI(t) = AIOE x GEIH fex 2-digit ISCO-08 shares (committed)',
            'note': f'{len(der)} DERIVED (2022-01..2026-09, DANE-direct head+Q16a tail); '
                    f'{len(assumed)} ASSUMED CNO-70 early window EXCLUDED from calibration span'}


def kaik():
    d = _load('kstock_pim_v2_monthly.json')
    rows = d['series']
    return {'source': 'real', 'freq': 'M',
            'periods': [r['month'] for r in rows],
            'values': [float(r['K_ai_over_K_mAI_0.02']) for r in rows],
            'n_obs': len(rows), 'n_observed_months': len(rows),
            'm_AI': d['m_AI'], 'interpolated': True,
            'provider': 'Q6/Q10a K_ai/K = (K_ICT/K)_PIM x m_AI=0.02 (PIM v2 DERIVED-PARTIAL, committed)',
            'note': 'K_ICT/K REAL-anchored PIM; m_AI=0.02 ASSUMED-anchored (never FITS); '
                    'PIM monthly via annual/quarterly anchors + interp -> kappa/xi ASSUMED'}


def iaii():
    d = _load('secop_ai_monthly.json')
    rows = d['series']
    nz = [r for r in rows if float(r['I_ai_over_I']) > 0]
    zeros = [r['month'] for r in rows if float(r['I_ai_over_I']) == 0]
    return {'source': 'real', 'freq': 'M',
            'periods': [r['month'] for r in nz],
            'values': [float(r['I_ai_over_I']) for r in nz],
            'n_obs': len(nz), 'n_observed_months': len(nz),
            'zero_months': zeros, 'interpolated': True,
            'provider': 'Q5 PRIMARY a2 I_ai/I = SECOP II AI procurement / FBKF (committed)',
            'note': f'{len(nz)} REAL-flow months (2018-12..2026-09); {len(zeros)} pre-history '
                    'true zeros EXCLUDED from log-calibration span; quarterly FBKF denom interp'}
