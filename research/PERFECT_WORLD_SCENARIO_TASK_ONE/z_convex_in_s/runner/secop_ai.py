#!/usr/bin/env python3
"""SECOP II AI procurement a2 = I_ai/I monthly (Q5), issue #201.

Live sources (no disk cache; snapshots used as golden checks only):
  1. datos.gov.co Socrata jbjy-vk9h (SECOP II Contratos Electronicos), AI-keyword
     monthly counts + COP value: upper(descripcion_del_proceso) like '%INTELIGENCIA
     ARTIFICIAL%', fecha_de_firma in [2016-10-01, 2026-10-01). Verified query from
     DATA_SOURCES_AI.md 2a (887 contracts / 77 active months, 2018-12..2026-09).
  2. Same endpoint WITHOUT keyword filter -> total SECOP monthly counts+value
     (counts-share and value-share sensitivities).
  3. Croma Banrep 15159 FBKF nominal + 15160 FBKF real (quarterly SA, base 2015,
     miles de millones COP, DANE source) -> implicit FBKF deflator = nom/real.

Construction (Q5 ruling: real COP / FBKF):
  AI_value_real_m = AI_value_nom_m[COP] / 1e9 / deflator_q(m)      [2015 prices]
  FBKF_real_monthly_m = FBKF_real_q / 3                            [flow policy]
  I_ai/I_m = AI_value_real_m / FBKF_real_monthly_m
           = AI_value_nom_m / (FBKF_nom_q/3)   (deflator cancels; documented)
  2016-10..2018-11: genuine zeros (no AI contracts yet) -> secop_prehistory_zero.
Sensitivities: counts index n_m, counts share n_m/total_n_m, value share
AI_value/total_SECOP_value (platform-composition caveat applies to shares).
Caveats: keyword recall bias; SECOP II platform adoption growth; public-only;
fecha_de_firma != execution date; AI values not seasonally adjusted (lumpy).
"""
import json, os, sys, time, datetime, hashlib
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.environ.get('ZCONVEX_RAW', os.path.join(HERE, '..', '..', 'infra', 'data', 'raw', 'zconvex'))
ENV_PATH = os.environ.get('ZCONVEX_ENV', os.path.abspath(os.path.join(HERE, '..', '..', '..', '..', '.env')))
OUT = os.environ.get('SECOP_OUT', HERE)
SOCRATA = 'https://www.datos.gov.co/resource/jbjy-vk9h.json'
WHERE_DATE = ("fecha_de_firma >= '2016-10-01T00:00:00' AND fecha_de_firma < '2026-10-01T00:00:00'")
AI_KW = "upper(descripcion_del_proceso) like '%INTELIGENCIA ARTIFICIAL%'"

def env():
    vals = {}
    for line in open(ENV_PATH):
        line = line.strip()
        if not line or line.startswith('#') or '=' not in line: continue
        k, v = line.split('=', 1)
        vals[k.strip()] = v.strip().strip('"').strip("'")
    key = vals.get('VOL_MARKETS_CROMA_API_KEY')
    base = vals.get('VOL_MARKETS_CROMA_API_URL', 'https://api.croma.run').rstrip('/')
    if not key: raise SystemExit('STOP: VOL_MARKETS_CROMA_API_KEY missing from .env')
    return key, base  # never printed

def socrata(where):
    params = {'$select': 'date_trunc_ym(fecha_de_firma) as month, count(*) as n, sum(valor_del_contrato) as value',
              '$where': where, '$group': 'month', '$order': 'month', '$limit': 200}
    r = requests.get(SOCRATA, params=params, timeout=90)
    if r.status_code != 200: raise SystemExit(f'STOP: Socrata HTTP {r.status_code}')
    return r.json(), r.url

def banrep(code):
    key, base = env()
    body = {'series_code': code, 'from_date': '2016-01-01', 'to_date': '2026-09-30'}
    r = requests.post(base + '/co/banrep/series/v1',
                      headers={'Authorization': f'Bearer {key}', 'Content-Type': 'application/json'},
                      json=body, timeout=90)
    if r.status_code != 200: raise SystemExit(f'STOP: Croma {code} HTTP {r.status_code}')
    obs = [o for o in r.json()['data'].get('observations', []) if o.get('value') is not None]
    obs.sort(key=lambda o: o['date'])
    return {o['date'][:7]: float(o['value']) for o in obs}

def main():
    ai_rows, ai_url = socrata(f'{AI_KW} AND {WHERE_DATE}')
    tot_rows, tot_url = socrata(WHERE_DATE)
    ai = {r['month'][:7]: {'n': int(r['n']), 'value': float(r['value'] or 0)} for r in ai_rows}
    tot = {r['month'][:7]: {'n': int(r['n']), 'value': float(r['value'] or 0)} for r in tot_rows}
    n_ai = sum(v['n'] for v in ai.values())

    # golden check vs research snapshot (dataset is live-updated; diffs = revision, logged not STOP)
    snap = json.load(open(os.path.join(RAW, 'datosgov_secop_ai_monthly.json')))
    gold = {r['month'][:7]: {'n': int(r['n']), 'value': float(r['value'] or 0)} for r in snap['response']}
    diffs = []
    for m in sorted(set(ai) | set(gold)):
        a, g = ai.get(m), gold.get(m)
        if a != g: diffs.append({'month': m, 'live': a, 'snapshot': g})
    gold_n = sum(v['n'] for v in gold.values())

    nom = banrep('15159'); real = banrep('15160')
    assert set(nom) == set(real), 'FBKF nom/real quarter mismatch'
    defl = {q: nom[q] / real[q] for q in nom}

    months = []
    y, m = 2016, 10
    while (y, m) <= (2026, 9):
        k = f'{y}-{m:02d}'
        q = f'{y}-{((m - 1) // 3 + 1) * 3:02d}'  # Banrep quarterly obs dated quarter-END month
        a = ai.get(k, {'n': 0, 'value': 0.0})
        t = tot.get(k)
        if t is None: raise SystemExit(f'STOP: total SECOP missing month {k}')
        d = defl[q]
        ai_real_bn = a['value'] / 1e9 / d
        fbkf_real_m = real[q] / 3.0
        flags = ['secop_prehistory_zero'] if k < '2018-12' else []
        months.append({'month': k, 'ai_n': a['n'], 'ai_value_nom_cop': a['value'],
                       'ai_value_real_2015_bn_cop': ai_real_bn,
                       'fbkf_real_q_bn_cop': real[q], 'fbkf_deflator_2015': d,
                       'fbkf_real_monthly_bn_cop': fbkf_real_m,
                       'I_ai_over_I': ai_real_bn / fbkf_real_m,
                       'total_secop_n': t['n'], 'total_secop_value_cop': t['value'],
                       'counts_share': a['n'] / t['n'] if t['n'] else 0.0,
                       'value_share': a['value'] / t['value'] if t['value'] else 0.0,
                       'flags': flags})
        m += 1
        if m == 13: y, m = y + 1, 1
    assert len(months) == 120
    pre = [r['month'] for r in months if r['flags']]
    assert pre[0] == '2016-10' and pre[-1] == '2018-11' and len(pre) == 26

    by_year = {}
    for k, v in ai.items(): by_year[k[:4]] = by_year.get(k[:4], 0) + v['n']
    ratios = [r['I_ai_over_I'] for r in months]
    ev = {
        'title': 'SECOP II AI procurement I_ai/I monthly (Q5), issue #201',
        'generated': datetime.datetime.now().isoformat(timespec='seconds'),
        'status': 'REAL monthly AI flows + DERIVED ratio/deflation; PROVISIONAL',
        'queries': {'ai': ai_url, 'total': tot_url,
                    'banrep': {'endpoint': '/co/banrep/series/v1', 'series': ['15159 nominal', '15160 real'],
                               'from': '2016-01-01', 'to': '2026-09-30', 'unit': 'miles de millones COP, base 2015, SA'}},
        'live_totals': {'ai_contracts': n_ai, 'ai_active_months': len(ai),
                        'first': min(ai), 'last': max(ai), 'by_year': by_year,
                        'total_secop_contracts': sum(v['n'] for v in tot.values())},
        'snapshot_golden_check': {'snapshot_n': gold_n, 'live_n': n_ai,
                                  'identical': not diffs, 'diffs': diffs,
                                  'policy': 'Socrata dataset is live-updated; diffs logged as revision, not STOP (STOP reserved for PIM sha mismatch)'},
        'construction': 'I_ai/I = AI_nom_COP / (FBKF_nom_q/3) = AI_real_2015 / (FBKF_real_q/3); implicit FBKF deflator 15159/15160; quarterly->monthly flow /3 per SERIES_IDS policy',
        'prehistory': {'months': len(pre), 'range': [pre[0], pre[-1]], 'flag': 'secop_prehistory_zero',
                       'note': 'genuine zeros — no AI-keyword contracts signed before 2018-12; NOT backfill'},
        'sensitivities': ['counts index ai_n', 'counts_share ai_n/total_secop_n', 'value_share ai_value/total_secop_value (platform-composition caveat)'],
        'caveats': ['keyword recall bias (misses contracts not spelling inteligencia artificial)',
                    'SECOP II platform coverage/composition grows over time (adoption, not pure AI)',
                    'public procurement only — private AI investment absent',
                    'fecha_de_firma != execution date', 'AI values not seasonally adjusted (lumpy monthly)',
                    'tiny levels: public AI procurement is a lower-bound signal, not economy-wide I_ai'],
        'I_ai_over_I_range': [min(ratios), max(ratios)],
        'window': {'first': months[0]['month'], 'last': months[-1]['month'], 'n': 120},
    }
    json.dump(ev, open(os.path.join(OUT, 'secop_ai_evidence.json'), 'w'), indent=1)
    json.dump({'window': '2016-10..2026-09', 'n_months': 120, 'series': months},
              open(os.path.join(OUT, 'secop_ai_monthly.json'), 'w'), indent=1)
    print('AI contracts live:', n_ai, '(snapshot', gold_n, ') identical:', not diffs, 'diffs:', len(diffs))
    print('active months:', len(ai), min(ai), '..', max(ai), '| by year:', by_year)
    print('I_ai/I range:', f'{min(ratios):.3e}', '-', f'{max(ratios):.3e}')
    print('prehistory zeros:', len(pre), pre[0], '..', pre[-1], '| months:', len(months))

if __name__ == '__main__':
    main()
