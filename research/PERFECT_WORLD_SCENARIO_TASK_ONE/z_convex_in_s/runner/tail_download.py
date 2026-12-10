"""GEIH tail extension (Q16a): download + parse 2023-04..2026-09 (42 months)
DANE-direct NADA monthly ZIPs. Ley 79/1993: aggregates only. Resume-safe."""
import json, os, subprocess, sys, time, zipfile
sys.path.insert(0, '/tmp/zconvex_p2')
from parse_geih import parse_zip

ROOT = '/tmp/zconvex_p2'
DL = f'{ROOT}/downloads'; AG = f'{ROOT}/aggregates'
plan = json.load(open(f'{ROOT}/probes/tail_plan.json'))
LOG = open(f'{ROOT}/tail_download.log', 'a', buffering=1)
def log(m): LOG.write(f'[{time.strftime("%H:%M:%S")}] {m}\n')

def download(sid, fid, dest):
    url = f'https://microdatos.dane.gov.co/index.php/catalog/{sid}/download/{fid}'
    for attempt in range(4):
        r = subprocess.run(['curl', '-sS', '--max-time', '550', '-o', dest,
                            '-w', '%{http_code} %{size_download}', url],
                           capture_output=True, text=True)
        info = r.stdout.strip()
        code = info.split()[0] if info else '000'
        if code == '200' and os.path.exists(dest) and os.path.getsize(dest) > 10000:
            try:
                zipfile.ZipFile(dest).testzip()
                return True, info
            except Exception as e:
                log(f'  bad zip {dest}: {e!r}')
        log(f'  retry {attempt+1} {sid}/{fid}: {info} {r.stderr[:120]}')
        time.sleep(3)
    return False, info

ok, bad = [], []
for ym in sorted(plan):
    t0 = time.time()
    p = plan[ym]; dest = f'{DL}/{ym}.zip'
    try:
        if os.path.exists(dest) and os.path.getsize(dest) > 10000:
            zipfile.ZipFile(dest).testzip()
            info = 'cached'
        else:
            good, info = download(p['sid'], p['fid'], dest)
            if not good:
                bad.append((ym, 'download', info)); log(f'{ym} DOWNLOAD FAIL {info}'); continue
        r = parse_zip(dest)
        r['year_month'] = ym; r['file'] = p['file']; r['sid'] = p['sid']; r['fid'] = p['fid']
        r['zip_bytes'] = os.path.getsize(dest)
        json.dump(r, open(f'{AG}/{ym}.json', 'w'), indent=1)
        ok.append(ym)
        log(f'{ym} OK {time.time()-t0:.1f}s {info} fmt={r.get("source_format")} '
            f'occ_var={r.get("occ_code_var")} n_occ={r.get("n_occ_codes")} '
            f'emp_cov={r.get("emp_coverage_frac"):.4f} p6500={r.get("p6500_wmean_emp"):.0f}')
    except Exception as e:
        bad.append((ym, 'parse', repr(e))); log(f'{ym} PARSE FAIL {e!r}')
log(f'TAIL DONE ok={len(ok)} bad={len(bad)} {bad}')
json.dump({'ok': ok, 'bad': bad}, open(f'{ROOT}/tail_status.json', 'w'), indent=1)
