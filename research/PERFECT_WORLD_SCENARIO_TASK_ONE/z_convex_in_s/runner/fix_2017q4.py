import json, math, sys, os
sys.path.insert(0, '/tmp/zconvex_p2')
from parse_geih import parse_zip
W='/home/jmsbpp/apps/vol-markets/.worktrees/research-perfect-world-impl/research/PERFECT_WORLD_SCENARIO_TASK_ONE/infra/data/raw/zconvex'
HARD=('employed_total','n_employed','sum_fex_all','n_rows')
for m in ('2017-09','2017-10','2017-11','2017-12'):
    old=json.load(open(f'{W}/geih_agg_{m}.json'))
    r=parse_zip(f'/tmp/zconvex_p2/downloads/{m}.zip')
    s=json.dumps(r)
    assert 'Infinity' not in s and 'NaN' not in s, m
    for k in HARD:
        a,b=old.get(k),r.get(k)
        if isinstance(a,(int,float)) and isinstance(b,(int,float)):
            assert abs(a-b)<=1e-6*max(1,abs(a)), (m,k,a,b)
    assert old['occ_shares']==r['occ_shares'] or all(abs(old['occ_shares'][k]-r['occ_shares'][k])<1e-9 for k in old['occ_shares']), m
    # preserve provenance fields from old (download plan etc.)
    for k in old:
        if k not in r and k in ('download','provenance','fid','url','sha256','bytes','source_format','nested_zip'):
            r[k]=old[k]
    r['sentinel_fix']='DBL_MAX(1.79769313486232e+308) P6500/INGLABO missing sentinel -> None (2026-12 fix; was inf in m1/m2)'
    json.dump(r, open(f'{W}/geih_agg_{m}.json','w'), indent=1)
    json.dump(r, open(f'/tmp/zconvex_p2/aggregates/{m}.json','w'), indent=1)
    print(m, 'cov', round(r['emp_coverage_frac'],4), 'p6500_wmean_emp', round(r['p6500_wmean_emp'],1),
          'inglabo_wmean_pos', round(r['wmean_inglabo_pos'],1), 'OK')
