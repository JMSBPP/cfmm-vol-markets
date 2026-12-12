import json, os, urllib.request, sys
W='/home/jmsbpp/apps/vol-markets/.worktrees/research-perfect-world-impl'
env={}
for line in open(os.environ.get('ZCONVEX_ENV', W+'/.env')):
    line=line.strip()
    if line and not line.startswith('#') and '=' in line:
        k,v=line.split('=',1); env[k]=v.strip().strip('"').strip("'")
KEY=env['VOL_MARKETS_CROMA_API_KEY']; BASE=env.get('VOL_MARKETS_CROMA_API_URL','https://api.croma.run')
def post(path, body):
    req=urllib.request.Request(BASE+path, data=json.dumps(body).encode(),
        headers={'Authorization':'Bearer '+KEY,'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=90) as r: return json.loads(r.read())
    except urllib.error.HTTPError as e:
        return {'__http_error': e.code, 'body': e.read().decode()[:500]}
m=sys.argv[1] if len(sys.argv)>1 else '2023-01'
r=post('/co/dane-microdata/query/v1', {'survey':'geih','period':m,'period_to':m,
    'measure':'mean','measure_variable':'P6500','filters':{'P6430':['1','2','3']}})
print(json.dumps(r)[:900])
agg=json.load(open(f'/home/jmsbpp/apps/vol-markets/.worktrees/research-perfect-world-impl/research/PERFECT_WORLD_SCENARIO_TASK_ONE/infra/data/raw/zconvex/geih_agg_{m}.json'))
print('committed p6500_wmean_emp:', agg.get('p6500_wmean_emp'), 'cov:', agg.get('emp_coverage_frac'))
