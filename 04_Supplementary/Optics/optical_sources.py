"""Project-relative sources and fail-closed audit helpers. Python 3.10+, stdlib only."""
from __future__ import annotations
import csv, gzip, hashlib, json, math, os
from collections import defaultdict
from pathlib import Path

HERE=Path(__file__).resolve().parent
OUTPUT=HERE/'data'
PROJECT=Path(os.environ.get('OE_PROJECT',HERE.parents[2])).resolve()
EXT=Path(os.environ.get('OE_EXPERIMENTS',Path.home()/'.codex/worktrees/sp3d/1217-report-materials/experiments')).resolve()
RAW=Path(os.environ.get('SP3D',Path.home()/'sp3d_1212')).resolve()
V1=PROJECT/'experiments/RSoft_FINAL'
V2=EXT/'RSoft_CROSSING_ANGLE_CONVERGENCE'
V3=EXT/'RSoft_SPATIAL_BEND_LOSS_AND_OPTIMAL_ROUTING_1024'
ZERO=EXT/'ZERO_CROSSING_1024/result'
OLD=PROJECT/'LOSS_AWARE_NATIVE_3D_ROUTING_1024'
MILP=V3/'11_loss_aware_milp'
DB=V3/'08_optical_database_v3/RSoft_7um_1310nm_OpticalDB_v3.0'
LOCAL=V3/'03_real_geometry_simulations'
CROSS=LOCAL/'planar_crossing'
GRID=V3/'05_numerical_convergence'
N=1024
SCOPES=('fund','guided')
MAXERR=defaultdict(float)
SOURCE={}
def check(ok, context):
    if not ok: raise ValueError(context)
def near(x,y,label,tol=3e-11):
    err=abs(float(x)-float(y))
    check(math.isfinite(err) and err<=tol,f'{label}: {x} vs {y}, exceeds tolerance {tol:g}')
    MAXERR[label]=max(MAXERR[label],err)

def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024), b''): h.update(chunk)
    return h.hexdigest()
def identity(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def rel(path):
    for name,root in [('V3',V3),('V2',V2),('V1',V1),('ZERO',ZERO),('OLD',OLD),('EXP',EXT),('SELF',HERE),('PROJECT',PROJECT),('RAW',RAW)]:
        if path.is_relative_to(root): return name+'/'+path.relative_to(root).as_posix()
    raise ValueError(path)
def record(path):
    name=rel(path)
    if name not in SOURCE: SOURCE[name]=dict(source=name,bytes=path.stat().st_size,sha256=sha(path))
    return SOURCE[name]['sha256']
def open_text(path):
    record(path)
    fn=gzip.open if path.suffix=='.gz' else open
    return fn(path,'rt',encoding='utf-8-sig',newline='')
def stream(path):
    with open_text(path) as f: yield from csv.DictReader(f)
def rows(path): return list(stream(path))
def doc(path):
    with open_text(path) as f: return json.load(f)
def write_csv(name, records):
    entries=list(records)
    check(len(entries)>0,'empty '+name)
    OUTPUT.mkdir(exist_ok=True)
    with (OUTPUT/name).open('w',encoding='utf-8-sig',newline='') as f:
        table=csv.DictWriter(f,fieldnames=list(entries[0]),lineterminator='\n')
        table.writeheader()
        table.writerows(entries)
def finish(section,details):
    write_csv(section+'_sources.csv', [SOURCE[k] for k in sorted(SOURCE)])
    payload=dict(result='PASS',audit=section,checks=details,maximum_absolute_residual=dict(sorted(MAXERR.items())))
    (OUTPUT/(section+'_checks.json')).write_text(json.dumps(payload,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(payload,ensure_ascii=False,indent=2))
def mean(xs): return math.fsum(xs)/len(xs)
def quantile(xs,p):
    s=sorted(xs)
    t=(len(s)-1)*p
    i=int(t)
    return s[i]+(t-i)*(s[min(i+1,len(s)-1)]-s[i])
def stats(xs):
    eta=mean([10.0**(-v/10.0) for v in xs])
    return dict(mean_db=mean(xs),median_db=quantile(xs,.5),p95_db=quantile(xs,.95),
                p99_db=quantile(xs,.99),max_db=max(xs),mean_power=eta,
                equivalent_db=-10.0*math.log10(eta))
