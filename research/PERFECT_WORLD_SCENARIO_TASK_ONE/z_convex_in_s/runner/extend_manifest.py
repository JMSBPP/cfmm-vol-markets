"""Extend GEIH aggregates + manifest to 120 months (Q16a tail), then seam-check
the committed Croma wage tail against the new DANE-direct P6500 tail."""
import json, os, hashlib, shutil, math
W='/home/jmsbpp/apps/vol-markets/.worktrees/research-perfect-world-impl'
RAW=f'{W}/research/PERFECT_WORLD_SCENARIO_TASK_ONE/infra/data/raw/zconvex'
ROOT='/tmp/zconvex_p2'
plan=json.load(open(f'{ROOT}/probes/tail_plan.json'))
man=json.load(open(f'{RAW}/GEIH_MANIFEST.json'))
months=man['months']
added=[]
for ym in sorted(plan):
    src=f'{ROOT}/aggregates/{ym}.json'
    a=json.load(open(src))
    # finite guard
    def fin(x):
        if isinstance(x,float): assert math.isfinite(x), (ym,x)
        elif isinstance(x,dict):
            for v in x.values(): fin(v)
        elif isinstance(x,list):
            for v in x: fin(v)
    fin(a)
    dst=f'{RAW}/geih_agg_{ym}.json'
    shutil.copy(src,dst)
    zp=f'{ROOT}/downloads/{ym}.zip'
    p=plan[ym]
    months[ym]={
        'sid':p['sid'],'fid':p['fid'],'file':p['file'],'url':p['url'],
        'zip_sha256':hashlib.sha256(open(zp,'rb').read()).hexdigest(),
        'zip_bytes':os.path.getsize(zp),
        'source_format':a.get('source_format'),'nested_zip':a.get('nested_zip',False),
        'factor_var':a.get('factor_var'),'occ_code_var':a.get('occ_code_var'),
        'employed_total':a['employed_total'],'n_occ_codes':len(a['occ_shares']),
        'occ_share_sum':sum(a['occ_shares'].values()),
        'wmean_inglabo_pos':a.get('wmean_inglabo_pos'),
        'inglabo_missing_frac':(a['n_inglabo_missing']/a['n_employed']) if a.get('n_employed') else None,
        'p6500_wmean_emp':a.get('p6500_wmean_emp'),
        'emp_coverage_frac':a.get('emp_coverage_frac'),'n_emp':a.get('n_emp'),
        'tail_extension_q16a':True}
    added.append(ym)
man['gate_78_of_78']['note']='head gate (78/78 >= .85) retained; tail extended below'
covs=[months[m]['emp_coverage_frac'] for m in months if months[m].get('emp_coverage_frac') is not None]
man['gate_120_of_120']={'n_months':len(months),'min_emp_coverage':min(covs),
                        'all_ge_0.85':all(c>=0.85 for c in covs),
                        'tail_months':len(added),'tail_min_coverage':min(months[m]['emp_coverage_frac'] for m in added)}
man['tail_extension_q16a']={'date':'2026-12-10','ruling':'USER Q16(a) DANE-direct FIRST',
    'verdict':'AVAILABLE; 42 months 2023-04..2026-09 fetched DANE-direct NADA (catalogs 782/819/853/900)',
    'evidence':'geih_tail_availability_probe.json','months':added,
    'ley79':'aggregates only; ZIP sha256+bytes recorded, binaries not committed'}
json.dump(man, open(f'{RAW}/GEIH_MANIFEST.json','w'), ensure_ascii=False, indent=1)
print('manifest extended: +%d months, total %d; gate120 min_cov %.4f all>=.85 %s'
      % (len(added), len(months), min(covs), all(c>=0.85 for c in covs)))

# wage tail seam: DANE-direct P6500 vs committed Croma tail
wage=json.load(open(f'{RAW}/wage_j_monthly.json'))
wr={r['month']:r for r in wage}
diffs=[]
for ym in added:
    a=json.load(open(f'{RAW}/geih_agg_{ym}.json'))
    row=wr.get(ym)
    if not row: continue
    ipc=row['ipc_15000_dic2018']
    dd_real=a['p6500_wmean_emp']/(ipc/100.0)
    cr_real=row['real_consumption_wage_cop_dic2018']
    rel=abs(dd_real-cr_real)/cr_real
    diffs.append({'month':ym,'dane_direct_real':dd_real,'croma_real':cr_real,'rel_diff':rel,
                  'dane_direct_emp_cov':a['emp_coverage_frac']})
mx=max(d['rel_diff'] for d in diffs)
seam={'n_months':len(diffs),'max_rel_diff':mx,'gate_1pct':mx<0.01,
      'mean_rel_diff':sum(d['rel_diff'] for d in diffs)/len(diffs),'per_month':diffs,
      'note':'DANE-direct tail P6500 (fex-weighted employee mean) vs committed Croma tail; same IPC15000 deflator'}
json.dump(seam, open(f'{RAW}/wage_tail_dane_vs_croma_seam.json','w'), ensure_ascii=False, indent=1)
print('wage tail seam: n=%d max_rel=%.6f gate<1%%=%s mean=%.6f' % (len(diffs), mx, mx<0.01, seam['mean_rel_diff']))
