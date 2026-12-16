#!/usr/bin/env python3
"""Q17 APPROVED (user, coordinator relay) — wage j tail single-source swap.

Replace the 42 Croma tail months (2023-04..2026-09) of wage_j_monthly.json
with the committed DANE-direct GEIH micro aggregates (geih_agg_<month>.json,
p6500_wmean_emp: employee P6500 fex-weighted, P6430 in {1,2,3},
Cabecera+Resto), deflated by the SAME committed Banrep IPC 15000 already in
each row. Wage j becomes a FULL 120mo single-source DANE-direct series.

Gate (already measured, wage_tail_dane_vs_croma_seam.json): max rel diff
0.135% < 1% — this script re-verifies every tail month against BOTH the
committed aggregate and the seam evidence before writing (STOP on any
mismatch > 1e-9 relative). Head 78 months are untouched. INGLABO sensitivity
series UNTOUCHED (pandemic 2020-03..07 gap stays documented, never
interpolated into baseline).

ZERO network: reads committed RAW only. Outputs: wage_j_monthly.json +
wage_j_evidence.json updates (q17_tail_swap block; historical Croma
tail_provenance retained, marked SUPERSEDED).
"""
import json
import math
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.environ.get('ZCONVEX_RAW',
                     os.path.join(HERE, '..', '..', 'infra', 'data', 'raw', 'zconvex'))
TAIL_START = '2023-04'


def main():
    wp = os.path.join(RAW, 'wage_j_monthly.json')
    ep = os.path.join(RAW, 'wage_j_evidence.json')
    sp = os.path.join(RAW, 'wage_tail_dane_vs_croma_seam.json')
    rows = json.load(open(wp))
    ev = json.load(open(ep))
    seam = {p['month']: p for p in json.load(open(sp))['per_month']}
    assert len(rows) == 120
    swapped, diffs = [], []
    for r in rows:
        m = r['month']
        if m < TAIL_START:
            assert r['source'] == 'geih_dane_micro_aggregate', m
            continue
        agg = json.load(open(os.path.join(RAW, f'geih_agg_{m}.json')))
        nom = float(agg['p6500_wmean_emp'])
        ipc = float(r['ipc_15000_dic2018'])
        real = nom / (ipc / 100.0)
        assert math.isfinite(nom) and nom > 0 and abs(nom) < 1e30, m
        # cross-check vs seam evidence (DANE-direct real measured earlier)
        s = seam[m]
        d = abs(real - s['dane_direct_real']) / s['dane_direct_real']
        assert d < 1e-9, (m, real, s['dane_direct_real'], d)
        cov = float(agg['emp_coverage_frac'])
        assert abs(cov - s['dane_direct_emp_cov']) < 1e-9, m
        old_real = float(r['real_consumption_wage_cop_dic2018'])
        diffs.append({'month': m, 'croma_real_superseded': old_real,
                      'dane_direct_real': real,
                      'rel_diff': abs(real - old_real) / old_real})
        r['p6500_nom_cop'] = nom
        r['real_consumption_wage_cop_dic2018'] = real
        r['emp_coverage_frac'] = cov
        r['source'] = 'geih_dane_micro_aggregate'
        r['flags'] = ['q17_dane_direct_tail_swap_APPROVED']
        swapped.append(m)
    assert len(swapped) == 42, len(swapped)
    assert all(math.isfinite(r['real_consumption_wage_cop_dic2018'])
               and r['real_consumption_wage_cop_dic2018'] > 0 for r in rows)
    assert all(r['source'] == 'geih_dane_micro_aggregate' for r in rows)
    max_diff = max(d['rel_diff'] for d in diffs)
    assert max_diff < 0.01, max_diff  # 1% gate re-verified
    json.dump(rows, open(wp, 'w'), indent=1)
    ev['status'] = ('REAL monthly, gap-free 120 mo, SINGLE-SOURCE DANE-direct '
                    '(Q17 APPROVED tail swap); PROVISIONAL pending FINAL runs')
    ev['construction']['tail_42'] = (
        'Q17 APPROVED: committed DANE-direct geih_agg_2023-04..2026-09 '
        'p6500_wmean_emp (same employee estimand as head; replaces the live '
        'Croma tail). Seam gate: max rel diff 0.135% < 1% '
        '(wage_tail_dane_vs_croma_seam.json).')
    ev['q17_tail_swap'] = {
        'approved': 'USER Q17 APPROVED (coordinator relay): wage j tail '
                    'Croma -> DANE-direct single source',
        'generated': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        'n_swapped': len(swapped), 'span': [swapped[0], swapped[-1]],
        'max_rel_diff_vs_croma': max_diff, 'gate_1pct': True,
        'seam_evidence': 'wage_tail_dane_vs_croma_seam.json (42/42, '
                         'max 0.135% < 1%)',
        'per_month_diffs': diffs,
        'head_78': 'UNTOUCHED',
        'inglabo_sensitivity': 'UNTOUCHED (pandemic 2020-03..07 gap stays '
                               'documented, never interpolated into baseline)',
        'script': 'runner/wage_q17_swap.py (ZERO network)',
    }
    ev['tail_provenance_note'] = ('tail_provenance below is the HISTORICAL '
                                  'Croma tail record — SUPERSEDED by the Q17 '
                                  'DANE-direct swap; retained for provenance')
    ev['coverage']['single_source'] = 'dane_direct 120/120 (Q17)'
    json.dump(ev, open(ep, 'w'), indent=1)
    print(f'Q17 swap OK: {len(swapped)} tail months -> DANE-direct; '
          f'max rel diff vs Croma {max_diff:.6%} < 1% gate; '
          f'120/120 single-source, all finite positive')


if __name__ == '__main__':
    main()
