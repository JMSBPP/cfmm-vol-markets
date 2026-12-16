#!/usr/bin/env python3
"""Labour share j1 = D1/PIB (employee compensation / nominal PIB), monthly W=2016-10..2026-09.

Source: DANE Cuentas Nacionales Trimestrales, PIB Enfoque Ingreso (current prices, base 2015),
anex-PIB-EnfoqueCorriente-IItrim2026.xlsx sheet PIB_Ingreso, 50 quarters 2014-I..2026pr-II.
Live-fetched + sha256-gated vs snapshot dane_pib_ingreso_quarterly.json (f9d2d2a3...).
IIItrim2026 income annex HTTP 404 (re-probed this run) -> 2026Q3 unpublished.

Construction (documented, DERIVED interpolation of REAL quarterly anchors):
- quarterly values anchored at quarter-END months (Mar/Jun/Sep/Dec);
- within-quarter linear interpolation of D1 and PIB separately, ratio per month;
- tail 2026-07/08/09 (2026Q3, unpublished): hold 2026Q2 levels flat -> nowcast_tail ASSUMED flag;
- sensitivity upper bound (D1+B3)/PIB (all mixed income as labour), same interpolation.
Q14 wage-level estimand is a SEPARATE pending decision; this is the labour-share slot only.
"""
import openpyxl, json, hashlib, os, datetime, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.environ.get('ZCONVEX_RAW', os.path.join(HERE, '..', '..', 'infra', 'data', 'raw', 'zconvex'))
LABOUR_DIR = os.environ.get('LABOUR_ROOT', HERE)
XLSX = 'anex-PIB-EnfoqueCorriente-IItrim2026.xlsx'
GOLD_SHA = 'f9d2d2a3d502702be83fab8902673563226c08bdf7e16e72a9e8fb63a1b69030'
ROMAN = {'I': 1, 'II': 2, 'III': 3, 'IV': 4}

def parse():
    p = os.path.join(LABOUR_DIR, XLSX)
    got = hashlib.sha256(open(p, 'rb').read()).hexdigest()
    if got != GOLD_SHA:
        raise SystemExit(f'STOP: sha256 mismatch {XLSX}: {got}')
    wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
    rows = list(wb['PIB_Ingreso'].iter_rows(values_only=True))
    yr, q = rows[10], rows[11]
    cols, cur = [], None
    for j in range(4, 75):
        if j < len(yr) and yr[j] is not None:
            cur = str(yr[j]).strip()
        if j < len(q) and q[j] is not None and str(q[j]).strip() in ROMAN:
            cols.append((j, f'{cur}-{str(q[j]).strip()}'))
    assert len(cols) == 50, len(cols)
    def row_vals(idx):
        r = rows[idx]
        return {lab: float(r[j]) for j, lab in cols if r[j] is not None}
    assert str(rows[13][0]).strip() == 'D1'
    assert str(rows[28][0]).strip() == 'B3'
    assert str(rows[41][0]).strip() == 'B.1b'
    return {'D1': row_vals(13), 'B3': row_vals(28), 'PIB': row_vals(41)}, got

def main():
    parsed, sha = parse()
    snap = json.load(open(os.path.join(RAW, 'dane_pib_ingreso_quarterly.json')))
    gold = {'D1': snap['series']['D1_remuneracion_asalariados'],
            'B3': snap['series']['B3_ingreso_mixto'],
            'PIB': snap['series']['B1b_PIB_nominal']}
    mism = []
    for k in parsed:
        for q, v in parsed[k].items():
            gq = gold[k].get(q)
            if gq is None or abs(v - gq) > 1e-6:
                mism.append((k, q, v, gq))
    if mism:
        raise SystemExit(f'STOP: snapshot golden mismatch: {mism[:5]}')
    assert snap['sha256_xlsx'] == sha

    # normalize quarter labels (strip p/pr) -> (year, quarter)
    def yq(lab):
        y, r = lab.split('-')
        return int(y[:4]), ROMAN[r]
    qs = sorted({yq(l) for l in parsed['D1']})
    D1 = {yq(l): v for l, v in parsed['D1'].items()}
    B3 = {yq(l): v for l, v in parsed['B3'].items()}
    PIB = {yq(l): v for l, v in parsed['PIB'].items()}
    last_q = qs[-1]
    assert last_q == (2026, 2)

    def qend_month(y, q): return q * 3
    def interp(series, y, m):
        # quarter-end anchors; linear within quarter between end(q-1) and end(q)
        q = (m - 1) // 3 + 1
        if (y, q) not in series:  # tail beyond last published quarter
            return series[last_q], True
        prev = (y, q - 1) if q > 1 else (y - 1, 4)
        if prev not in series:
            return series[(y, q)], True
        f = (m - qend_month(y, q - 1) if q > 1 else m) / 3.0
        return series[prev] + (series[(y, q)] - series[prev]) * f, False

    months, ratios_q = [], {}
    for (y, q) in qs:
        ratios_q[f'{y}Q{q}'] = {'D1_over_PIB': D1[(y, q)] / PIB[(y, q)],
                                'D1plusB3_over_PIB': (D1[(y, q)] + B3[(y, q)]) / PIB[(y, q)]}
    y, m = 2016, 10
    while (y, m) <= (2026, 9):
        d1, t1 = interp(D1, y, m)
        b3, t2 = interp(B3, y, m)
        pib, t3 = interp(PIB, y, m)
        tail = t1 or t2 or t3
        months.append({'month': f'{y}-{m:02d}', 'D1': d1, 'B3': b3, 'PIB_nominal': pib,
                       'j1_D1_over_PIB': d1 / pib,
                       'j1_upper_D1plusB3_over_PIB': (d1 + b3) / pib,
                       'flags': ['nowcast_tail_hold_2026Q2_ASSUMED'] if tail else []})
        m += 1
        if m == 13: y, m = y + 1, 1
    assert len(months) == 120
    tails = [r['month'] for r in months if r['flags']]
    assert tails == ['2026-07', '2026-08', '2026-09'], tails

    ev = {
        'title': 'Labour share j1 = D1/PIB monthly W (Q2a/Q3), issue #201',
        'generated': datetime.datetime.now().isoformat(timespec='seconds'),
        'status': 'REAL quarterly anchors + DERIVED monthly interpolation; PROVISIONAL',
        'source_url': snap['source_url'], 'sha256_xlsx': sha, 'sha_gate': 'MATCH',
        'iii_trim_2026_probe': {'url': 'https://www.dane.gov.co/files/operaciones/PIB/anex-PIB-EnfoqueCorriente-IIItrim2026.xlsx',
                                'http': 404, 'consequence': '2026Q3 income approach unpublished; 3-month tail held at 2026Q2 (ASSUMED nowcast_tail)'},
        'snapshot_golden_check': 'all 50 quarters x D1/B3/PIB exact match vs dane_pib_ingreso_quarterly.json',
        'interpolation': 'quarter-end anchors (Mar/Jun/Sep/Dec), within-quarter linear on D1 and PIB separately, ratio per month; tail hold 2026Q2',
        'estimand_ruling': 'headline D1/PIB (employee compensation share, user Q4 "use the estimand"); (D1+B3)/PIB = upper-bound sensitivity (mixed income all labour); imputed-labour variant not built (documented in DATA_SOURCES_LABOUR.md GAP2)',
        'quarterly_ratios': ratios_q,
        'nowcast_tail_months': tails,
        'window': {'first': months[0]['month'], 'last': months[-1]['month'], 'n': 120},
        'j1_range': [min(r['j1_D1_over_PIB'] for r in months), max(r['j1_D1_over_PIB'] for r in months)],
        'j1_upper_range': [min(r['j1_upper_D1plusB3_over_PIB'] for r in months), max(r['j1_upper_D1plusB3_over_PIB'] for r in months)],
        'q14_note': 'wage-LEVEL slot (GEIH INGLABO vs P6500 employees) remains HELD pending Q14; both series kept',
    }
    out = os.environ.get('LABOUR_OUT', LABOUR_DIR)
    json.dump(ev, open(os.path.join(out, 'labour_share_evidence.json'), 'w'), indent=1)
    json.dump({'window': '2016-10..2026-09', 'n_months': 120, 'series': months},
              open(os.path.join(out, 'labour_share_monthly.json'), 'w'), indent=1)
    print('sha gate MATCH; snapshot goldens 50q x 3 series exact')
    print('j1 range:', [round(x, 4) for x in ev['j1_range']])
    print('j1 upper range:', [round(x, 4) for x in ev['j1_upper_range']])
    print('tail:', tails, '| months:', len(months))
    print('2016-10 j1:', round(months[0]['j1_D1_over_PIB'], 4),
          '| 2026-06 j1:', round(months[-4]['j1_D1_over_PIB'], 4))

if __name__ == '__main__':
    main()
