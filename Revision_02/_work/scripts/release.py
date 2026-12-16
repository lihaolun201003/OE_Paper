from roots import *
from pathlib import Path
import zipfile,tempfile,subprocess,shutil
digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
report=W/'logs'
report.mkdir(exist_ok=True)
manifest=P/'SHA256SUMS.txt'
allfiles=sorted([f for q in P.glob('0*') if q.is_dir() for f in q.rglob('*') if f.is_file()]+[P/'README.md'])
assert len(list(P.glob('0*')))==6
assert not any(f.is_symlink() or f.name.startswith(('~','.'))or '__pycache__'in f.parts or f.stat().st_size<1 for f in allfiles)
data={f.relative_to(P).as_posix():digest(f)for f in allfiles}
manifest.write_text(''.join(s+'  '+p+'\n'for p,s in data.items()),encoding='utf8',newline='\n')
env=os.environ.copy()
for k in ['PYTHONPATH','MPLCONFIGDIR','OE_RAW','OE_SP3D']:env.pop(k,None)
env.update(PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1')
def check(a,working,file=None):
    q=subprocess.run([sys.executable,'-B',str(a)],capture_output=True,text=True,encoding='utf-8',errors='replace',cwd=working,env=env)
    if file:(report/file).write_text(q.stdout+'\n'+q.stderr,encoding='utf8')
    if q.returncode:
        print(q.stdout[-1200:],q.stderr[-1800:],flush=True)
        raise SystemExit(q.returncode)
    print(q.stdout.strip()[-520:],flush=True)
cmd='05_Research_Audit/check_package.py'
check(cmd,P)
archive=P/'OE_Revision_02.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for f in allfiles+[manifest]:
        z.write(f,'Revision_02/'+f.relative_to(P).as_posix())
dest=Path(tempfile.mkdtemp(dir=W/'temp',prefix='replay_'))
with zipfile.ZipFile(archive,'r') as z:
    assert z.testzip() is None and len(z.namelist())==len(data)+1
    assert all((dest/p).resolve().is_relative_to(dest) for p in z.namelist())
    z.extractall(dest)
copy=dest/'Revision_02'
print('ZIP', archive.stat().st_size,'bytes',len(allfiles)+1,'members',digest(archive),flush=True)
print('Fresh extraction',copy,flush=True)
(report/'last_extract.txt').write_text(str(copy),encoding='utf-8')
check(cmd,copy,'replay_package.log')
check('04_Supplementary/verify.py',copy,'replay_data.log')
names=[p for p in data if p.startswith('02_Figures/') and p.split('/')[1] in ('PNG','SVG','PDF')]
assert len(names)==27
for p in names:
    output=copy/p
    assert output.exists() and output.resolve().is_relative_to(dest) and output.suffix.lower() in ('.png','.svg','.pdf')
    output.unlink()
check('02_Figures/code/build_figures.py',copy,'replay_draw.log')
changes=[p for p,s in data.items()if digest(copy/p)!=s]
print('Unmatched checksums:',changes,flush=True)
assert not changes
check(cmd,copy,'replay_after_drawing.log')
orig=rows(U/'SHA256SUMS.csv')
for t in orig:assert digest(U/t['relative_path'])==t['sha256'],t
assert digest(Path.home()/'Downloads/universal-template.docx')=='311e46ff6938f522a6e120cb22d9ad84f73b05bda206bfae4e8478f49cfd972a'
print('PASS. All 27 graphs recreated from scratch, identical files. First edition and template unchanged:',len(orig),'+1.')

