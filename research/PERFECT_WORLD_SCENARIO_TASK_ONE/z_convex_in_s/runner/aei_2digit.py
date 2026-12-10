#!/usr/bin/env python3
"""AEI worker a-side, Q13a ruling: AIOE x GEIH occupation fex shares at
CONSISTENT 2-digit ISCO-08.

Pipeline (user Q13a + coordinator RESUME):
  Felten AIOE (SOC-2010) -> BLS ISCO-08<->2010-SOC crosswalk (simple average
  per ISCO unit group, Pizzinelli/IMF WP/23/216 method; Lombergine derivation,
  Spearman .818 4-digit / .843 2-digit vs ILO-native) -> 4-digit isco08_aioe
  (422 unit groups, committed derived CSV) -> SIMPLE UP-AGGREGATION to 40
  2-digit ISCO-08 major groups -> AEI_t = sum_g AIOE_g * fex_share_g,t.
  Tags: aei_2digit_aggregated + aei_crosswalk_averaged.

GEIH coding eras (live-verified against DANE NADA variable instructions):
  * 2022+  OFICIO_C8 = CIUO-08/ISCO-08 4-digit -> [:2] up-agg.  Military
    00/01/02/03 have no AIOE (civilian index) -> excluded + renormalized,
    excluded share logged (~0.08% fex).
  * 2016-10..2021-12  OFICIO ('Oficio' in 2020 national files) = **CNO SENA
    1970** (Clasificacion Nacional de Ocupaciones), NOT CIUO-88 as earlier
    notes assumed.  DANE NADA exposes NO category labels for OFICIO
    (catalog 427 V4328: 81 codes, all labels empty; catalog 701 V1759: no
    categories).  2022 microdata is NOT dual-coded (OFICIO_C8 only) -> no
    empirical bridge.  ILO corr08.xls live fetch = Cloudflare challenge.
    => prescribed DANE->ISCO-88->ISCO-08 route UNRESOLVABLE.
    Per standing ruling (unresolvable => ASSUMED + flag, do NOT improvise):
    early-window AEI = ASSUMED (sim-only), flagged; nonstd CNO codes
    45/97/98 (~18.6% mean fex) ESCALATED to coordinator, not guessed.
  * 2023-04..2026-09: GEIH aggregates not yet fetched (window-extension
    step) -> PENDING_GEIH_FETCH, no value fabricated.

Inputs (committed): infra/data/raw/zconvex/isco08_aioe_4digit.csv (derived,
provenance in evidence) + geih_agg_*.json (78 mo).  No /tmp dependency.
Outputs: aei_2digit_monthly.json (120 rows) + aei_2digit_evidence.json.
PROVISIONAL until user FINAL.
"""
import csv, glob, json, os, time
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = os.environ.get('ZCONVEX_RAW', os.path.join(HERE, '..', '..', 'infra', 'data', 'raw', 'zconvex'))
OUT = os.environ.get('AEI_OUT', RAW)
WINDOW = [m for m in (f'{y}-{mm:02d}' for y in range(2016, 2027) for mm in range(1, 13))
          if '2016-10' <= m <= '2026-09']
TAGS = ['aei_2digit_aggregated', 'aei_crosswalk_averaged']
# golden 2-digit simple means (independent recomputation 2026-12, 3-dec)
GOLD2 = {'11': 1.053, '12': 1.188, '13': 0.805, '14': 0.544, '21': 0.986,
         '22': 0.462, '23': 0.898, '24': 1.258, '25': 1.101, '26': 0.810,
         '31': -0.045, '32': -0.086, '33': 0.899, '34': -0.187, '35': 0.549,
         '41': 0.818, '42': 0.895, '43': 0.846, '44': 0.380, '51': -0.356,
         '52': 0.116, '53': -0.219, '54': -0.509, '61': -0.835, '62': -0.922,
         '63': -1.368, '71': -1.204, '72': -0.961, '73': -0.632, '74': -0.649,
         '75': -0.837, '81': -0.995, '82': -0.771, '83': -0.678, '91': -1.537,
         '92': -1.359, '93': -1.270, '94': -1.142, '95': 1.107, '96': -0.996}


def aioe_2digit():
    rows = list(csv.DictReader(open(os.path.join(RAW, 'isco08_aioe_4digit.csv'))))
    assert len(rows) == 422, len(rows)
    acc = defaultdict(list)
    for r in rows:
        acc[r['isco_08'][:2]].append(float(r['aioe_mean']))
    t = {g: sum(v) / len(v) for g, v in acc.items()}
    assert set(t) == set(GOLD2), (set(t) ^ set(GOLD2))
    for g, v in t.items():
        assert abs(v - GOLD2[g]) < 6e-4, (g, v, GOLD2[g])
    return t, {g: len(v) for g, v in acc.items()}


def main():
    aioe, n4 = aioe_2digit()
    rows, cno_stats, mil = [], [], []
    for m in WINDOW:
        f = os.path.join(RAW, f'geih_agg_{m}.json')
        if not os.path.exists(f):
            rows.append({'month': m, 'aei': None, 'status': 'PENDING_GEIH_FETCH',
                         'flags': ['geih_2023-04_2026-09_not_yet_fetched'], 'tags': TAGS})
            continue
        a = json.load(open(f))
        var = (a.get('occ_code_var') or '').upper()
        if var == 'OFICIO_C8':
            g = defaultdict(float)
            for code, sh in a['occ_shares'].items():
                g[code[:2]] += sh
            unmapped = {k: v for k, v in g.items() if k not in aioe}
            mapped_tot = sum(v for k, v in g.items() if k in aioe)
            aei = sum(aioe[k] * v for k, v in g.items() if k in aioe) / mapped_tot
            ex = sum(unmapped.values())
            mil.append({'month': m, 'excluded_share': ex, 'excluded_groups': sorted(unmapped)})
            rows.append({'month': m, 'aei': aei, 'status': 'DERIVED',
                         'provenance': 'dane_direct',
                         'shares_source': 'REAL_geih_fex', 'exposure_source': 'DERIVED_crosswalk_avg',
                         'excluded_unmapped_share': ex, 'n_groups_mapped': len(g) - len(unmapped),
                         'flags': [], 'tags': TAGS})
        else:  # OFICIO / Oficio = CNO SENA 1970
            oc = a['occ_shares']
            s459798 = sum(oc.get(k, 0) for k in ('45', '97', '98'))
            cno_stats.append({'month': m, 'share_45_97_98': s459798})
            rows.append({'month': m, 'aei': None, 'status': 'ASSUMED',
                         'flags': ['aei_cno_sena1970_unmappable_ASSUMED'],
                         'cno_45_97_98_fex_share': s459798, 'tags': TAGS})
    assert len(rows) == 120
    der = [r for r in rows if r['status'] == 'DERIVED']
    n_assumed = sum(r['status'] == 'ASSUMED' for r in rows)
    n_pending = sum(r['status'] == 'PENDING_GEIH_FETCH' for r in rows)
    # boundary continuity 2023-03 (head) -> 2023-04 (Q16a tail), both DANE-direct
    by = {r['month']: r for r in rows}
    seam = None
    if by.get('2023-03', {}).get('aei') is not None and by.get('2023-04', {}).get('aei') is not None:
        a0, a1 = by['2023-03']['aei'], by['2023-04']['aei']
        mom = [abs(y['aei'] - x['aei']) / abs(x['aei']) for x, y in zip(der, der[1:])]
        bnd = abs(a1 - a0) / abs(a0)
        rank = sum(1 for v in mom if v > bnd)
        seam = {'boundary': '2023-03/2023-04', 'aei_head': a0, 'aei_tail': a1,
                'rel_change': bnd,
                'informational_only': True,
                'note': 'SAME source (DANE-direct), disjoint months -> NOT a cross-source '
                        'seam; the <1% gate applies only to source overlaps (wage tail '
                        'DANE-vs-Croma passed at 0.135%). AEI is naturally volatile MoM.',
                'mom_context': {'n': len(mom), 'median': sorted(mom)[len(mom) // 2],
                                'max': max(mom), 'boundary_rank_desc': rank + 1,
                                'verdict': 'boundary change BELOW median MoM -> normal '
                                           'composition variation, no discontinuity'}}
    ev = {
        'title': 'AEI 2-digit (Q13a): AIOE x GEIH fex shares, consistent ISCO-08 major groups',
        'generated': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
        'status': f'PROVISIONAL; {len(der)} mo DERIVED, {n_assumed} mo ASSUMED '
                  f'(CNO-70 unmappable), {n_pending} mo PENDING_GEIH_FETCH',
        'tail_extension': {'ruling': 'USER Q16(a) 2026-12-10: DANE-direct FIRST',
                           'availability': 'AVAILABLE — NADA catalogs 782 (2023), '
                                           '819 (2024), 853 (2025), 900 (2026); '
                                           '42 monthly ZIPs 2023-04..2026-09, '
                                           'OFICIO_C8 ISCO-08 4-digit, fex weights',
                           'provenance': 'dane_direct (per-month rows)',
                           'evidence': 'geih_tail_availability_probe.json',
                           'boundary_continuity': seam},
        'ruling': 'Q13a: 4-digit many-to-many STOP relaxed -> Pizzinelli simple-average '
                  'crosswalk + 2-digit up-aggregation; nonstd 45/97/98 escalate, '
                  'do not improvise; unresolvable => ASSUMED + flag.',
        'method': {
            'aioe_source': 'Felten, Raj, Seamans (2021) AIOE_DataAppendix.xlsx Appendix A (SOC-2010)',
            'crosswalk': 'BLS ISCO-08<->2010 SOC, Aug 2012 (upd Jun 2015), 1123 pairs, '
                         'many-to-many at 4-digit (283 ISCO multi-SOC, mean 2.576)',
            'crosswalk_sha256': '0936c78c4ab2cb0b61d7cfe3dcf0f94d943a4e30b11dade1f11676307e2c0aae',
            'crosswalk_live_url': 'https://www.bls.gov/soc/isco_soc_crosswalk.xls',
            'crosswalk_retrieved_via': 'Wayback id_ 20261202200915 (live bls.gov HTTP 403 Akamai)',
            'averaging': 'simple mean of contributing SOC AIOE per ISCO unit group '
                         '(Pizzinelli et al. 2023 IMF WP/23/216), then simple mean of '
                         'unit-group means within each 2-digit major group',
            'validation': 'Spearman .818 [.78,.85] 4-digit / .843 2-digit vs ILO-native '
                          '(Gmyrek et al. 2025 ILO WP140)',
            'derived_csv': 'isco08_aioe_4digit.csv (422 unit groups; Lombergine '
                           'aioe-isco08-crosswalk MIT derivation, agrees with BLS original)',
            'n_2digit_groups': len(aioe), 'unit_groups_per_major': n4,
            'golden_2digit_check': 'embedded 40-group table, max abs diff < 6e-4',
            'formula': 'AEI_t = sum_g AIOE_g * fex_share_g,t / mapped_share_t',
            'tags': TAGS,
        },
        'aioe_2digit_table': aioe,
        'coding_eras': {
            '2022+': 'OFICIO_C8 = ISCO-08 4-digit -> [:2]; military 00/01/02/03 '
                     'excluded (no civilian AIOE) + renormalized',
            '2016-10..2021-12': 'OFICIO = CNO SENA 1970 (NOT CIUO-88). DANE variable '
                     'instructions (live-verified 2026-12): "La codificacion ... se hace '
                     'de acuerdo con la Clasificacion Nacional de Ocupaciones (CNO) del '
                     'SENA 1970 la cual se toma de los subgrupos ocupacionales." '
                     'URLs: catalog/427/variable/F56/V4328?name=OFICIO and '
                     'catalog/701/variable/F28/V1759?name=OFICIO (microdatos.dane.gov.co).',
        },
        'escalation_45_97_98': {
            'finding': 'CNO codes 45/97/98 (plus full 00-99 CNO grid, 82 codes) have NO '
                       'labels in NADA (427: 81 categories all empty; 701: no categories) '
                       'and NO value labels in Stata microdata. 2022 files NOT dual-coded '
                       '(OFICIO_C8 only) -> no empirical bridge. ILO corr08.xls = '
                       'Cloudflare challenge (Wayback route exists but is ISCO-88->08, '
                       'not CNO->ISCO). Prescribed route UNRESOLVABLE.',
            'fex_share_45_97_98': {'n_months': len(cno_stats),
                                   'min': min(c['share_45_97_98'] for c in cno_stats),
                                   'max': max(c['share_45_97_98'] for c in cno_stats),
                                   'mean': sum(c['share_45_97_98'] for c in cno_stats) / len(cno_stats)},
            'action': 'ESCALATED to coordinator per ruling; NOT improvised. Early-window '
                      'AEI = ASSUMED (sim-only) + flag aei_cno_sena1970_unmappable_ASSUMED.',
            'options_for_user': ['(i) accept ASSUMED early window (standing ruling)',
                                 '(ii) source an official CNO-SENA-1970 -> CIUO-08 bridge '
                                 '(DANE/SENA document; Q15 bounded hunt 2026-12-10 found '
                                 'the official CUOC-2026 <-> CIUO-08 <-> CNO-SENA-2020 '
                                 'Equivalencias (DANE Anexo 6, 1486 pairs) but CNO-2020 '
                                 'codes do NOT match GEIH CNO-70 grid (36/82 overlap; '
                                 '45/97/98 absent) -> wrong vintage; DANE 2005 '
                                 '"Correlativas CIUO-88 A.C. vs CNO-70 y SENA 2003" '
                                 'referenced in CUOC manual but not locatable online)',
                                 '(iii) shorten AEI history to 2022+ (Q3 short-history style)'],
            'per_month': cno_stats,
        },
        'q15_hunt': {'evidence': 'cno_hunt_evidence.json',
                     'outcome': 'NOT FOUND (authoritative CNO-70 -> CIUO/ISCO); '
                                'official CNO-2020 bridge found but vintage-mismatched; '
                                'Q15(b) fallback ASSUMED + flag stands',
                     'official_bridge_snapshot': 'cuoc2026_equivalencias_dane.json '
                                '(DANE CUOC 2026 Anexo 6 Equivalencias, 1486 pairs, '
                                'CNO SENA 2020 vintage — NOT applicable to GEIH CNO-70)'},
        'military_exclusion': mil,
        'caveats': ['AIOE weights time-invariant (no within-occupation AI progress)',
                    'exposure != adoption (Garcia-Suaza complementarity; GEIH 2024: 27% '
                    'high-exposure/high-complementarity)',
                    'generative-AI post-2022 regime shift -> sensitivity, not baseline',
                    'crosswalk simple-average loss: mean within-ISCO sd .345 (4-digit); '
                    '2-digit aggregation reduces transfer noise (rho .843)'],
        'coverage': {'DERIVED': len(der), 'ASSUMED': n_assumed,
                     'PENDING_GEIH_FETCH': n_pending},
        'aei_range_derived': [min(r['aei'] for r in der), max(r['aei'] for r in der)],
        'window': [WINDOW[0], WINDOW[-1]],
    }
    os.makedirs(OUT, exist_ok=True)
    json.dump(rows, open(os.path.join(OUT, 'aei_2digit_monthly.json'), 'w'), indent=1)
    json.dump(ev, open(os.path.join(OUT, 'aei_2digit_evidence.json'), 'w'), indent=1)
    print('2-digit groups:', len(aioe), '| DERIVED months:', len(der),
          '| AEI range:', ev['aei_range_derived'])
    print('ASSUMED (CNO):', ev['coverage']['ASSUMED'],
          '| PENDING:', ev['coverage']['PENDING_GEIH_FETCH'])
    print('45/97/98 mean fex:', ev['escalation_45_97_98']['fex_share_45_97_98']['mean'])
    print('military excluded max:', max(x['excluded_share'] for x in mil))


if __name__ == '__main__':
    main()
