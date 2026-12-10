"""Re-parse all 78 GEIH months with employee-wage extension; regression-check old fields."""
import json, os, sys, time, traceback
sys.path.insert(0, '/tmp/zconvex_p2')
from parse_geih import parse_zip

ROOT = '/tmp/zconvex_p2'
plan = json.load(open(f'{ROOT}/probes/download_plan.json'))
log = open(f'{ROOT}/rerun_emp.log', 'a', buffering=1)
def L(m): log.write(f'[{time.strftime("%H:%M:%S")}] {m}\n')

ok, bad = [], []
for ym in sorted(plan):
    t0 = time.time()
    try:
        old = json.load(open(f'{ROOT}/aggregates/{ym}.json'))
        r = parse_zip(f'{ROOT}/downloads/{ym}.zip')
        # regression: old fields must be unchanged
        for k in ['employed_total', 'n_employed', 'sum_fex_all']:
            ov, nv = old.get(k), r.get(k)
            if ov is None and nv is None: continue
            if ov is None or nv is None or abs(ov - nv) > 1e-6 * max(1, abs(ov)):
                raise ValueError(f'regression {k}: {ov} -> {nv}')
        for k in ['wmean_inglabo_pos', 'p6500_wmean_emp', 'emp_coverage_frac']:
            ov, nv = old.get(k), r.get(k)
            if ov and nv and abs(ov - nv) > 1e-6 * max(1, abs(ov)):
                L(f'{ym} CHANGED {k}: {ov:.4f} -> {nv:.4f} (thousands-comma fix)')
        if set(old['occ_shares']) != set(r['occ_shares']):
            raise ValueError('occ_shares keys changed')
        for c in old['occ_shares']:
            if abs(old['occ_shares'][c] - r['occ_shares'][c]) > 1e-9:
                raise ValueError(f'occ_shares[{c}] changed')
        p = plan[ym]
        r['year_month'] = ym; r['file'] = p['file']; r['sid'] = p['sid']; r['fid'] = p['fid']
        r['zip_bytes'] = os.path.getsize(f'{ROOT}/downloads/{ym}.zip')
        if 'replaces' in p:
            r['source_replacement'] = {'replaces': p['replaces'], 'reason': p['reason']}
        json.dump(r, open(f'{ROOT}/aggregates/{ym}.json', 'w'), indent=1)
        cov = r['emp_coverage_frac']
        ok.append(ym)
        L(f'{ym} OK {time.time()-t0:.1f}s emp_cov={cov:.4f} p6500_wmean={r["p6500_wmean_emp"]:.0f} gate={"PASS" if cov and cov>=0.85 else "FAIL"}')
    except Exception as e:
        bad.append((ym, str(e)))
        L(f'{ym} FAIL {e}')
        traceback.print_exc(file=log)
L(f'RESUME DONE ok={len(ok)} bad={len(bad)} {bad}')
json.dump({'ok': ok, 'bad': bad}, open(f'{ROOT}/rerun_emp_status.json', 'w'), indent=1)
