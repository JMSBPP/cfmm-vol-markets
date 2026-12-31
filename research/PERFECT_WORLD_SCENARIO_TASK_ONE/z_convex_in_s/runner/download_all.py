"""Background GEIH bulk download + aggregate parse (78 months).
Downloads monthly Ocupados ZIPs from DANE NADA (no auth), parses to sanitized
aggregates ONLY (Ley 79/1993 — no microdata rows persisted). Logs progress."""
import json, os, subprocess, sys, time, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from parse_geih import parse_zip

ROOT = os.environ.get('GEIH_ROOT', '/tmp/zconvex_p2')  # scratch dir: plan/, downloads/, aggregates/, download_status.json
DL = f'{ROOT}/downloads'
AG = f'{ROOT}/aggregates'
os.makedirs(DL, exist_ok=True); os.makedirs(AG, exist_ok=True)
plan = json.load(open(f'{ROOT}/probes/download_plan.json'))
LOG = open(f'{ROOT}/download.log', 'a', buffering=1)


def log(m):
    LOG.write(f'[{time.strftime("%H:%M:%S")}] {m}\n'); LOG.flush()


def download(sid, fid, dest):
    url = f'https://microdatos.dane.gov.co/index.php/catalog/{sid}/download/{fid}'
    for attempt in range(4):
        r = subprocess.run(['curl', '-sS', '--max-time', '280', '-o', dest,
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


done = 0; fail = []
for ym in sorted(plan):
    p = plan[ym]
    dest = f'{DL}/{ym}.zip'
    agf = f'{AG}/{ym}.json'
    if os.path.exists(agf):
        done += 1; continue
    if not (os.path.exists(dest) and os.path.getsize(dest) > 10000):
        ok, info = download(p['sid'], p['fid'], dest)
        if not ok:
            log(f'FAIL download {ym}: {info}'); fail.append(ym); continue
    try:
        agg = parse_zip(dest)
        agg['year_month'] = ym; agg['file'] = p['file']; agg['sid'] = p['sid']; agg['fid'] = p['fid']
        agg['zip_bytes'] = os.path.getsize(dest)
        json.dump(agg, open(agf, 'w'), indent=1)
        done += 1
        log(f'OK {ym} ({done}/{len(plan)}) emp={agg["employed_total"]:.0f} '
            f'wmean_pos={agg["wmean_inglabo_pos"]} occ={agg["occ_code_var"]} n_occ={len(agg["occ_shares"])}')
    except Exception as e:
        log(f'FAIL parse {ym}: {e!r}'); fail.append(ym)
log(f'DONE {done}/{len(plan)} fail={fail}')
json.dump({'done': done, 'total': len(plan), 'fail': fail}, open(f'{ROOT}/download_status.json', 'w'))
