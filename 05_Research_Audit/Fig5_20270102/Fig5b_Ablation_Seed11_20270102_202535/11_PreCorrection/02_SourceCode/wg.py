"""Common CLI infrastructure. All paths are relative to this independently portable project."""
from pathlib import Path
import csv, json, gzip, hashlib, os, sys, datetime, shutil, io, time, tempfile
CODE=Path(__file__).resolve().parent
BASE=CODE.parent
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'):
    os.environ[name]='1'
os.environ.update(PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1')
sys.dont_write_bytecode=True
for sub in ('02_Router','03_Geometry','04_Optimization','05_Optical_Model','06_Validation','07_Experiments'):
    sys.path.insert(0,str(CODE/sub))
INP=BASE/'01_Inputs'
NET=INP/'connections.csv'
RAW_SHA='a4c9333742e46dbd3531b35ede0aa411c493515a2e57c33f8c30af06224f5dd1'
def require(ok,msg):
    if not ok:raise ValueError(str(msg))
def timestamp():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        while chunk:=f.read(2**20):h.update(chunk)
    return h.hexdigest()
def encoded(obj):return json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf8')
def key(obj):return hashlib.sha256(encoded(obj)).hexdigest()
def rel(p):
    try:return Path(p).resolve().relative_to(BASE).as_posix()
    except ValueError:return str(p)
def ensure(p):
    p=Path(p).resolve()
    require(p.is_relative_to(BASE),'Output path outside the project')
    p.mkdir(parents=True,exist_ok=True)
    return p
def atomic(p,b):
    p=Path(p);ensure(p.parent)
    tmp=p.with_suffix(p.suffix+'.tmp'+str(os.getpid()))
    tmp.write_bytes(b);os.replace(tmp,p)
def read(p):
    p=Path(p)
    if p.suffix=='.gz':
        with gzip.open(p,'rb') as f:return json.load(f)
    return json.loads(p.read_bytes())
def write(p,x,compact=False):
    p=Path(p)
    b=json.dumps(x,ensure_ascii=False,allow_nan=False,indent=None if compact else 2,separators=(',',':') if compact else None).encode()
    atomic(p,gzip.compress(b,compresslevel=4,mtime=0) if p.suffix=='.gz' else b)
def rows(p):
    p=Path(p)
    with (gzip.open if p.suffix=='.gz' else open)(p,'rt',encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def table(p,x,fields=None):
    p=Path(p);ensure(p.parent)
    if fields is None:
        if not isinstance(x,list):x=list(x)
        fields=list(dict.fromkeys(k for r in x for k in r))
    tmp=p.with_suffix(p.suffix+'.tmp'+str(os.getpid()))
    with tmp.open('wb') as f:
        sink=gzip.GzipFile(fileobj=f,filename='',mode='wb',compresslevel=4,mtime=0) if p.suffix=='.gz' else f
        with io.TextIOWrapper(sink,encoding='utf-8-sig',newline='') as tx:
            wr=csv.DictWriter(tx,fieldnames=fields,lineterminator='\n')
            wr.writeheader();wr.writerows(x)
    os.replace(tmp,p)
def board(p,rs):
    write(p,dict(schema='unified_3d_v1',units='mm',routes=sorted(rs,key=lambda r:r['route_id'])),True)
def appendlog(p,record):
    ensure(p.parent)
    with p.open('a',encoding='utf8') as f:print(json.dumps(dict(utc=timestamp(),**record),ensure_ascii=False),file=f,flush=True)
def code_hashes():
    files=[p for folder in [BASE,*(BASE/f for f in ('02_Router','03_Geometry','04_Optimization','05_Optical_Model','06_Validation','07_Experiments'))] for p in (folder.glob('*') if folder==BASE else folder.rglob('*')) if p.is_file() and p.suffix in {'.py','.cpp','.hpp'}]
    return {rel(p):sha(p) for p in sorted(files)}

