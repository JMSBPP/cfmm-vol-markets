#!/usr/bin/env python3
"""PIM v2 — official-volume-anchored ICT capital stock for Colombia (issue #201, Q6/Q10).

Recipe (DATA_SOURCES_K_STOCK_WORKAROUNDS.md §3, v2):
  s_IT_t = (CPC450100 + CPC450200 GFCF basic) / total GFCF basic   [W1 annual 2014-2024p]
  s_CT_t = CPC470200 / total GFCF basic                            [W1, BROAD caveat]
  I_vol_t = s_t x FBKF_total_vol_t                                 [W3 chained-2015 quarterly sums]
  K_t = (1-d) K_{t-1} + I_t ; K_2013 = I_2014/(d+.03)              [W5 d_IT=.315 d_CT=.115; init ASSUMED]
  share_t = (K_IT+K_CT)/K_total_net_t                              [W5 Cuadro 2 Total nacional]
  2025-26: shares held at 2024 (ASSUMED); FBKF official thru 2026Q3, 2026 annualized x4/3 (nowcast)
  K_total 2025-26: grow at mean official 2022-24 growth (ASSUMED nowcast)
  monthly W=2016-10..2026-09: within-year import-cumulative interpolation (ch84+85, W4) of ICT stock;
           K_total linear between year-ends. K_ai/K = m_AI(.02) x K_ICT/K.
All 4 annexes live-fetched + sha256-gated vs research-note goldens. DERIVED, not official.
"""
import openpyxl, json, hashlib, os, datetime

PIM = os.environ.get('PIM_ROOT', os.path.dirname(os.path.abspath(__file__)))
GOLD_SHA = {
 'anex-CuentasNalANuales-OfertaUtilizacionPreciosCorrientes-2024p.xlsx':
   'e6304ac993a5950874597ac3f102cb741da78de8f5e5ba2faa59c3d037b6a317',
 'anex-GastoConstantes-IIItrim2026.xlsx':
   '1a7504838f59ad22cf573e80ba1583c2c453b572e27e3997a65e872c4b59a934',
 'anex-PTF-StockCapital-acervos-2024.xlsx':
   '82f05d935d01c093f8e6e3b9c9428e17a16b93162c60104619998cda84272896',
 'anex-IMP-MensCapiArancel-sep2026.xlsx':
   'bdd80367da572433c0d2f08a7e8a3c9a448c79c4bd3f64b57f51195fe3b7f733',
}

def sha_gate():
    out = {}
    for fn, want in GOLD_SHA.items():
        p = os.path.join(PIM, fn)
        got = hashlib.sha256(open(p, 'rb').read()).hexdigest()
        out[fn] = {'sha256': got, 'expected': want, 'match': got == want,
                   'bytes': os.path.getsize(p)}
        if got != want:
            raise SystemExit(f'STOP: sha256 mismatch {fn}: {got} != {want}')
    return out

def w1_shares():
    wb = openpyxl.load_workbook(os.path.join(PIM, list(GOLD_SHA)[0]), read_only=True, data_only=True)
    panel = {}
    for year in range(2014, 2025):
        ws = wb[f'Cuadro {24 + 2 * (year - 2014)}']
        rows = list(ws.iter_rows(values_only=True))
        assert any(str(r[0]).strip() == f'Año {year}' or (year == 2024 and 'Año 2024' in str(r[0])) for r in rows[:8]), f'year label mismatch cuadro {24 + 2 * (year - 2014)}'
        vals = {}
        total = None
        for r in rows:
            c0 = str(r[0]).strip() if r[0] is not None else ''
            c1 = str(r[1]).strip() if len(r) > 1 and r[1] is not None else ''
            v106 = r[106] if len(r) > 106 else None
            if c0 in ('450100', '450200', '470200'):
                vals[c0] = float(v106) if v106 is not None else 0.0
            if (c0 == 'Total' or c1 == 'Total') and v106 is not None and total is None:
                total = float(v106)
        assert total and all(k in vals for k in ('450100', '450200', '470200')), year
        panel[year] = {
            'cpc450100': vals['450100'], 'cpc450200': vals['450200'],
            'cpc470200': vals['470200'], 'gfcf_basic_total': total,
            's_IT': (vals['450100'] + vals['450200']) / total,
            's_IT_narrow_450200_only': vals['450200'] / total,
            's_CT_broad': vals['470200'] / total,
        }
    return panel

def w3_fbkf():
    wb = openpyxl.load_workbook(os.path.join(PIM, list(GOLD_SHA)[1]), read_only=True, data_only=True)
    ws = wb['Cuadro 5']
    rows = list(ws.iter_rows(values_only=True))
    yr, q = rows[9], rows[10]
    quarters = []
    cur = None
    for j in range(2, 89):
        if yr[j]: cur = str(yr[j])[:4]
        quarters.append((cur, str(q[j])))
    asset_rows = [12, 13, 14, 15, 16]  # AN111,AN112,AN113+114,AN115,AN117
    qvals = {}
    for (y, qq), j in zip(quarters, range(2, 89)):
        tot = sum(float(rows[i][j]) for i in asset_rows)
        qvals[f'{y}-{qq}'] = tot
    annual, nq = {}, {}
    for k, v in qvals.items():
        y = k[:4]
        annual[y] = annual.get(y, 0.0) + v
        nq[y] = nq.get(y, 0) + 1
    return qvals, annual, nq

def w5_inputs():
    wb = openpyxl.load_workbook(os.path.join(PIM, list(GOLD_SHA)[2]), read_only=True, data_only=True)
    c1 = list(wb['Cuadro 1'].iter_rows(values_only=True))
    deps = set()
    for r in c1[13:22]:
        if r[1] is not None:
            deps.add((float(r[1]), float(r[2])))
    assert deps == {(0.315, 0.115)}, deps
    c2 = list(wb['Cuadro 2'].iter_rows(values_only=True))
    hdr = c2[10]
    tot_row = next(r for r in c2 if r[0] == 'Total nacional')
    ktotal = {}
    for j, y in enumerate(hdr):
        if y is None or j == 0: continue
        ys = str(y).replace('p', '').replace('pr', '')
        if ys.isdigit() and tot_row[j] is not None:
            ktotal[int(ys)] = float(tot_row[j])
    return 0.315, 0.115, ktotal

def w4_imports():
    wb = openpyxl.load_workbook(os.path.join(PIM, list(GOLD_SHA)[3]), read_only=True, data_only=True)
    rows = list(wb['Capítulo mes '].iter_rows(values_only=True))
    years = {}
    for j, x in enumerate(rows[7]):
        if x is not None:
            years[j] = int(str(x).replace('*', ''))
    blocks = {}
    for i in range(8, len(rows), 13):
        lab = str(rows[i][0]) if rows[i][0] is not None else ''
        if 'Reactores nucleares' in lab: blocks[84] = i
        if 'Aparatos y material' in lab: blocks[85] = i
    monthly = {}
    for ch, i0 in blocks.items():
        for m in range(12):
            r = rows[i0 + m]
            assert r[1] is not None
            for j, y in years.items():
                v = float(r[j]) if r[j] is not None else 0.0
                if y == 2026 and m >= 9:  # Oct-Dec placeholder zeros
                    continue
                monthly.setdefault(f'{y}-{m+1:02d}', {})[ch] = v
    comb = {k: v.get(84, 0.0) + v.get(85, 0.0) for k, v in monthly.items()}
    return comb

def main():
    gate = sha_gate()
    shares = w1_shares()
    qvals, fbkf_annual, nq = w3_fbkf()
    d_it, d_ct, ktotal = w5_inputs()
    imports = w4_imports()
    assert len(imports) == 237, len(imports)  # 2007-01..2026-09

    # annual PIM 2014..2026
    ann = {}
    k_it = k_ct = None
    g_k = (ktotal[2024] / ktotal[2021]) ** (1 / 3) - 1  # mean official 2022-24 growth
    for y in range(2014, 2027):
        ys = str(y)
        if y <= 2024:
            s_it, s_ct = shares[y]['s_IT'], shares[y]['s_CT_broad']
            share_src = 'W1_official'
        else:
            s_it, s_ct = shares[2024]['s_IT'], shares[2024]['s_CT_broad']
            share_src = 'ASSUMED_hold_2024'
        if nq[ys] == 4:
            fbkf = fbkf_annual[ys]; flow_src = 'W3_official_4q'
        elif y == 2026 and nq[ys] == 3:
            fbkf = fbkf_annual[ys] * 4 / 3; flow_src = 'NOWCAST_3q_annualized_x4/3'
        else:
            raise SystemExit(f'STOP: unexpected quarter count {ys}: {nq[ys]}')
        i_it, i_ct = s_it * fbkf, s_ct * fbkf
        if k_it is None:
            # demo v2 convention: steady-state K_2013 = I_2014/(d+.03), then recurse from 2014
            k_it = (1 - d_it) * (i_it / (d_it + 0.03)) + i_it
            k_ct = (1 - d_ct) * (i_ct / (d_ct + 0.03)) + i_ct
            init = 'ASSUMED_steady_state_K2013=I2014/(d+.03)_recurse_from_2014'
        else:
            k_it = (1 - d_it) * k_it + i_it; k_ct = (1 - d_ct) * k_ct + i_ct
            init = 'PIM_recursion'
        if y in ktotal:
            kt = ktotal[y]; kt_src = 'W5_official'
        else:
            kt = ann[y - 1]['K_total_net'] * (1 + g_k); kt_src = 'ASSUMED_nowcast_gK_2022_24'
        ann[y] = {'s_IT': s_it, 's_CT_broad': s_ct, 'FBKF_vol': fbkf,
                  'I_IT': i_it, 'I_CT_broad': i_ct, 'K_IT': k_it, 'K_CT_broad': k_ct,
                  'K_total_net': kt, 'ICT_share_pct': 100 * (k_it + k_ct) / kt,
                  'IT_share_pct': 100 * k_it / kt,
                  'share_source': share_src, 'flow_source': flow_src,
                  'init': init, 'K_total_source': kt_src}

    # golden reconciliation vs /tmp/kstock/pim_demo_v2.json (research-agent demo)
    # goldens embedded from research-agent demo /tmp/kstock/pim_demo_v2.json (2026-11-18/19)
    golden = {'2014': 3.4, '2015': 3.27, '2016': 3.05, '2017': 2.89, '2018': 2.79,
              '2019': 2.78, '2020': 2.76, '2021': 2.83, '2022': 2.97, '2023': 2.86, '2024': 2.83}
    recon = {}
    max_diff = 0.0
    for ys, gv in golden.items():
        y = int(ys)
        diff = ann[y]['ICT_share_pct'] - gv
        max_diff = max(max_diff, abs(diff))
        recon[ys] = {'rebuilt_ICT_share_pct': round(ann[y]['ICT_share_pct'], 4),
                     'demo_ICT_share_pct': gv, 'diff_pp': round(diff, 4)}
    assert max_diff < 0.011, f'golden reconciliation FAIL max diff {max_diff}'

    # narrow variant (450200 only) for CPC450100 documentation
    narrow = {}
    k_it_n = None
    for y in range(2014, 2025):
        s = shares[y]['s_IT_narrow_450200_only']
        i = s * ann[y]['FBKF_vol']
        k_it_n = i / (d_it + 0.03) if k_it_n is None else (1 - d_it) * k_it_n + i
        narrow[y] = {'IT_share_pct_narrow': 100 * k_it_n / ann[y]['K_total_net'],
                     'ICT_share_pct_narrow': 100 * (k_it_n + ann[y]['K_CT_broad']) / ann[y]['K_total_net']}

    # monthly W = 2016-10..2026-09 (120 months)
    imp_year = {}
    for k, v in imports.items():
        y = int(k[:4]); imp_year[y] = imp_year.get(y, 0.0) + v
    imp_year[2026] *= 4 / 3  # same annualization as flows (Oct-Dec unobserved)
    months = []
    y, m = 2016, 10
    while (y, m) <= (2026, 9):
        kys = f'{y}-{m:02d}'
        cum = sum(v for k, v in imports.items() if int(k[:4]) == y and int(k[5:]) <= m)
        f = cum / imp_year[y]
        kict0 = ann[y - 1]['K_IT'] + ann[y - 1]['K_CT_broad']
        kict1 = ann[y]['K_IT'] + ann[y]['K_CT_broad']
        kict = kict0 + (kict1 - kict0) * f
        kt0, kt1 = ann[y - 1]['K_total_net'], ann[y]['K_total_net']
        kt = kt0 + (kt1 - kt0) * (m / 12)
        months.append({'month': kys, 'K_ICT': kict, 'K_total_net': kt,
                       'K_ICT_over_K': kict / kt, 'K_ai_over_K_mAI_0.02': 0.02 * kict / kt,
                       'import_cum_frac': f,
                       'flags': (['shares_assumed_hold_2024'] if y >= 2025 else []) +
                                (['nowcast_2026_annualized'] if y == 2026 else [])})
        m += 1
        if m == 13: y, m = y + 1, 1
    assert len(months) == 120

    kai = [r['K_ai_over_K_mAI_0.02'] for r in months]
    evidence = {
        'title': 'PIM v2 rebuild — official-volume-anchored ICT capital share (Q6/Q10), issue #201',
        'generated': datetime.datetime.now().isoformat(timespec='seconds'),
        'status': 'DERIVED — not an official series; PROVISIONAL pending FINAL declaration',
        'sha256_gate': gate,
        'recipe': __doc__.strip(),
        'cpc450100_resolution': {
            'finding': 'v2 goldens INCLUDE CPC450100 (office/accounting machinery): 2014 s_IT=(84+3269)/159267=2.105% matches demo v2 exactly; rebuild with 450100+450200 reproduces all 11 golden years (max diff < 0.011 pp)',
            'narrow_variant_450200_only': narrow,
            'decision': 'keep 450100+450200 (matches goldens); 450100 small (84-114 bn COP, <=0.07pp of GFCF); narrow variant logged as sensitivity',
        },
        'golden_reconciliation': {'max_abs_diff_pp': max_diff, 'per_year': recon,
                                  'golden_source': 'research-agent demo pim_demo_v2.json (2026-11-18/19), goldens embedded; HANDOFF cites 2016 3.05 / 2020 2.76 / 2024 2.83'},
        'level_shift_log': {
            'old_sim_K_ai_K_mu': 0.02,
            'new_K_ai_K_range_mAI_0.02': [min(kai), max(kai)],
            'drop_factor_approx': 0.02 / (sum(kai) / len(kai)),
            'note': 'K_ai/K ~ .00056-.00062 vs old ASSUMED mu .02 (~35x level drop). Constant m_AI cancels in a_t/a0 and Heston log-increments; level shift is headline-only unless a branch turns m_AI-dependent. m_AI remains ASSUMED-anchored (Epoch AI chip-sales bracket), never FITS.',
        },
        'assumed_flags': ['K_2013_init_steady_state_g.03', 'shares_2025_26_hold_2024',
                          'FBKF_2026_3q_annualized_x4/3', 'K_total_2025_26_nowcast_gK_2022_24',
                          'm_AI_0.02', 's_CT_broad_includes_nonICT_transmission_TV_video'],
        'annual': ann, 'g_K_nowcast': g_k,
        'monthly_interpolation': 'within-year import-cumulative (ch84+85 thousand USD CIF, W4) for K_ICT between year-end PIM stocks; K_total linear m/12 between year-ends; 2026 import year annualized x4/3',
    }
    json.dump(evidence, open(os.path.join(PIM, 'pim_v2_evidence.json'), 'w'), indent=1)
    json.dump({'window': '2016-10..2026-09', 'n_months': 120, 'm_AI': 0.02,
               'status': 'DERIVED-PARTIAL; m_AI ASSUMED-anchored; PROVISIONAL',
               'series': months}, open(os.path.join(PIM, 'pim_v2_monthly.json'), 'w'), indent=1)
    print('sha gate: ALL MATCH')
    print('golden max diff pp:', round(max_diff, 5))
    for y in (2016, 2020, 2024):
        print(y, 'ICT%', round(ann[y]['ICT_share_pct'], 3), 'IT%', round(ann[y]['IT_share_pct'], 3))
    print('K_ai/K range:', round(min(kai), 6), '-', round(max(kai), 6),
          '| drop x', round(0.02 / (sum(kai) / len(kai)), 1))
    print('months:', len(months), 'first:', months[0]['month'], 'last:', months[-1]['month'])

if __name__ == '__main__':
    main()
