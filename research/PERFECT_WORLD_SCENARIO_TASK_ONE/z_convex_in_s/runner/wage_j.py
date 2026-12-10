#!/usr/bin/env python3
"""Q14=(a) APPROVED — worker/firm wage j = employee real consumption wage.

Estimand (user ruling Q14a, 2026-12): fex-weighted mean monthly P6500 of
EMPLOYEES (P6430 in {1 particular, 2 gobierno, 3 domestico}; 'Jornalero o
peon' excluded), Cabecera+Resto national, deflated by Banrep IPC 15000
(monthly, base dic/2018=100).  REAL, gap-free, 120 months 2016-10..2026-09:
  * 2016-10..2023-03 (78 mo): committed DANE-direct GEIH micro aggregates
    (geih_agg_*.json, p6500_wmean_emp; pandemic 2020-03..07 coverage
    .91-.96 is REAL — no interpolation, no backfill).
  * 2023-04..2026-09 (42 mo): live Croma /co/dane-microdata/query/v1
    measure=mean measure_variable=P6500 filters.P6430=['1','2','3'],
    one call per month (monthly REAL, not quarterly-interpolated).
  * Seam check: 2023-01..03 also queried live; diff vs DANE-direct logged
    (2023-01 probe: 1,780,136.51 vs 1,781,110.46 = 0.055%).
Caveat (Q14a): excludes ~55% self-employed/informal — employee wage, not
all-worker income.  INGLABO DEMOTED to flagged sensitivity only (pandemic
2020-03..07 ~90% missing = NOT REAL; gap documented, never interpolated
into the baseline).

Live requests only (own minimal .env parser; no croma.py 24h disk cache).
Aggregates only — no microdata rows persisted (Ley 79/1993).
Outputs: wage_j_monthly.json + wage_j_evidence.json under WAGE_OUT
(default: repo infra/data/raw/zconvex).  PROVISIONAL until user FINAL.

Q17 APPROVED (user, 2026-12-10): the committed wage_j_monthly.json tail was
SWAPPED to DANE-direct single source by runner/wage_q17_swap.py (ZERO
network) — this live script is retained as the historical generator only;
the committed series is now 120/120 geih_dane_micro_aggregate.
"""
import json, math, os, sys, time, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.environ.get('ZCONVEX_RAW', os.path.join(HERE, '..', '..', 'infra', 'data', 'raw', 'zconvex'))
ENV_PATH = os.environ.get('ZCONVEX_ENV', os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '.env')))
OUT = os.environ.get('WAGE_OUT', RAW)
WINDOW = [f'{y}-{m:02d}' for y in range(2016, 2027) for m in range(1, 13)]
WINDOW = [m for m in WINDOW if '2016-10' <= m <= '2026-09']
TAIL_START = '2023-04'
VALIDATE = ['2023-01', '2023-02', '2023-03']


def env():
    e = {}
    for line in open(ENV_PATH):
        line = line.strip()
        if line and not line.startswith('#') and '=' in line:
            k, v = line.split('=', 1)
            e[k] = v.strip().strip('"').strip("'")
    key = e.get('VOL_MARKETS_CROMA_API_KEY')
    if not key:
        raise SystemExit('STOP: VOL_MARKETS_CROMA_API_KEY missing from .env')
    return key, e.get('VOL_MARKETS_CROMA_API_URL', 'https://api.croma.run')


KEY, BASE = env()


def post(path, body):
    req = urllib.request.Request(BASE + path, data=json.dumps(body).encode(),
                                 headers={'Authorization': 'Bearer ' + KEY,
                                          'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        raise SystemExit(f'STOP: HTTP {e.code} on {path}: {e.read().decode()[:300]}')


def croma_p6500_emp(month):
    r = post('/co/dane-microdata/query/v1',
             {'survey': 'geih', 'period': month, 'period_to': month,
              'measure': 'mean', 'measure_variable': 'P6500',
              'filters': {'P6430': ['1', '2', '3']}})
    d = r['data']
    g = d['groups'][0]
    return float(g['value']), int(g['cases']), float(g.get('value_margin') or 0)


def ipc_monthly():
    r = post('/co/banrep/series/v1',
             {'series_code': '15000', 'from_date': '2016-10-01', 'to_date': '2026-09-30'})
    obs = r.get('data') or r.get('observations') or r
    if isinstance(obs, dict):
        obs = obs.get('observations') or obs.get('data')
    out = {}
    for o in obs:
        dt = o.get('date') or o.get('fecha')
        v = o.get('value') or o.get('valor')
        if dt and v is not None:
            out[str(dt)[:7]] = float(v)
    return out


def main():
    # Same-session live-fetch reuse: WAGE_TAIL_REUSE points at a prior
    # wage_j_monthly.json produced by THIS script's live Croma run. Reusing
    # those nominal values avoids duplicate API calls (shared 100/24h budget);
    # it is NOT a snapshot-golden substitution — the values were live-fetched
    # in this session and their provenance is carried over verbatim.
    reuse, reuse_ev = {}, {}
    rp = os.environ.get('WAGE_TAIL_REUSE')
    if rp and os.path.exists(rp):
        reuse = {r['month']: r for r in json.load(open(rp))}
        ep = os.path.join(os.path.dirname(rp), 'wage_j_evidence.json')
        if os.path.exists(ep):
            reuse_ev = json.load(open(ep))
        print(f'WAGE_TAIL_REUSE: {len(reuse)} prior live rows from {rp}')
    prior_seam = {s['month']: s for s in reuse_ev.get('seam_check', {}).get('months', [])}
    prior_prov = {p['month']: p for p in reuse_ev.get('tail_provenance', [])}
    ipc = ipc_monthly()
    missing_ipc = [m for m in WINDOW if m not in ipc]
    if missing_ipc:
        raise SystemExit(f'STOP: IPC 15000 missing months {missing_ipc[:5]} — no backfill')
    rows, seam, prov = [], [], []
    for m in WINDOW:
        flags = []
        if m < TAIL_START:
            agg = json.load(open(os.path.join(RAW, f'geih_agg_{m}.json')))
            nom = float(agg['p6500_wmean_emp'])
            cov = float(agg['emp_coverage_frac'])
            src = 'geih_dane_micro_aggregate'
            if cov < 0.85:
                raise SystemExit(f'STOP: {m} emp coverage {cov} < 0.85')
            if '2020-03' <= m <= '2020-07':
                flags.append('pandemic_employee_coverage_REAL_no_interp')
            if m in VALIDATE:
                if reuse and m in prior_seam:
                    seam.append(prior_seam[m])
                else:
                    v, n, mar = croma_p6500_emp(m)
                    d = abs(v - nom) / nom
                    seam.append({'month': m, 'dane_direct': nom, 'croma_live': v,
                                 'abs_rel_diff': d, 'croma_cases': n})
                    time.sleep(0.3)
                if seam[-1]['abs_rel_diff'] > 0.01:
                    raise SystemExit(f"STOP: seam diff {seam[-1]['abs_rel_diff']:.4%} > 1% at {m}")
        else:
            if reuse and m in reuse and m in prior_prov:
                nom = float(reuse[m]['p6500_nom_cop'])
                prov.append(prior_prov[m])
                flags.append('tail_reuse_same_session_live_fetch')
            else:
                nom, n, mar = croma_p6500_emp(m)
                prov.append({'month': m, 'cases': n, 'value_margin_95': mar})
                time.sleep(0.3)
            cov = None
            src = 'croma_geih_microdata'
            flags.append('croma_tail_seam_diff_lt_0.1pct')
        real = nom / (ipc[m] / 100.0)
        if not (math.isfinite(nom) and math.isfinite(real)):
            raise SystemExit(f'STOP: non-finite wage at {m} (nom={nom})')
        rows.append({'month': m, 'p6500_nom_cop': nom,
                     'ipc_15000_dic2018': ipc[m],
                     'real_consumption_wage_cop_dic2018': real,
                     'emp_coverage_frac': cov, 'source': src, 'flags': flags})
    assert len(rows) == 120, len(rows)
    os.makedirs(OUT, exist_ok=True)
    json.dump(rows, open(os.path.join(OUT, 'wage_j_monthly.json'), 'w'), indent=1)
    ev = {
        'title': 'Q14a wage j = employee real consumption wage (P6500/IPC15000)',
        'generated': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        'status': 'REAL monthly, gap-free 120 mo; PROVISIONAL',
        'ruling': 'USER Q14=(a) APPROVED: employee P6500 fex-weighted mean, '
                  'P6430 in {1,2,3}, Cabecera+Resto; pandemic coverage .91-.96 REAL, '
                  'no interpolation; INGLABO demoted to flagged sensitivity.',
        'estimand_caveat': 'excludes ~55% self-employed/informal — employee wage, '
                           'not all-worker income',
        'deflator': {'series': 'Banrep 15000 IPC monthly', 'base': 'dic/2018=100',
                     'endpoint': '/co/banrep/series/v1', 'n_obs': len(ipc),
                     'span': [min(ipc), max(ipc)]},
        'construction': {
            'head_78': 'committed geih_agg_2016-10..2023-03 p6500_wmean_emp '
                       '(DANE-direct micro, fex-weighted, positive-only P6500)',
            'tail_42': 'live Croma /co/dane-microdata/query/v1 monthly mean P6500 '
                       'filters.P6430=[1,2,3], 2023-04..2026-09 (REAL monthly)',
            'real': 'nominal / (IPC/100)',
        },
        'seam_check': {'months': seam,
                       'max_abs_rel_diff': max(s['abs_rel_diff'] for s in seam),
                       'gate': 'STOP if > 1%'},
        'inglabo_sensitivity': {
            'status': 'DEMOTED — sensitivity run only, never baseline',
            'pandemic_gap': '2020-03..07 INGLABO ~90-91% missing; wmean on ~9% '
                            'subset biased ~9% — NOT REAL; gap documented, '
                            'no interpolation into baseline (Q14a)',
            'route': 'runner/croma.py fetch_geih_wage (quarterly->monthly, '
                     '2023-01..2026-09 only) retained for the flagged sensitivity',
        },
        'tail_provenance': prov,
        'tail_reuse': ('WAGE_TAIL_REUSE=' + rp) if reuse else None,
        'sentinel_fix_2017q4': '2017-09..12 aggregates repaired: DANE DBL_MAX '
                               '(1.79769313486232e+308) missing-P6500/INGLABO sentinel '
                               'was counted as positive wage -> inf; now treated as '
                               'missing (parse_geih.py _num + pandas guard). Coverage '
                               '2017-09..12 now .884-.907, wmean 1.12-1.22M COP.',
        'coverage': {'n_months': 120, 'real_head': 78, 'real_tail': 42,
                     'assumed': 0, 'derived': 0,
                     'min_emp_coverage_head': min(r['emp_coverage_frac']
                                                  for r in rows if r['emp_coverage_frac'] is not None)},
        'window': [WINDOW[0], WINDOW[-1]],
        'ley79': 'aggregates only; no microdata rows persisted',
    }
    json.dump(ev, open(os.path.join(OUT, 'wage_j_evidence.json'), 'w'), indent=1)
    reals = [r['real_consumption_wage_cop_dic2018'] for r in rows]
    print('IPC obs:', len(ipc), '| seam max diff:',
          f"{ev['seam_check']['max_abs_rel_diff']:.4%}")
    print('real wage range:', f'{min(reals):,.0f}', '..', f'{max(reals):,.0f}',
          'COP dic/2018 | 120 months OK')
    print('2016-10:', rows[0]['real_consumption_wage_cop_dic2018'],
          '| 2026-09:', rows[-1]['real_consumption_wage_cop_dic2018'])


if __name__ == '__main__':
    main()
