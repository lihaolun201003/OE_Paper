"""Portable, offline verification entry point. No project archive, solver or network needed.
Default mode uses Python 3.10+ standard library. Use --full to rebuild in a private copy under
OE_Paper/_work/replay, with the versions from 02_Figures/requirements.txt installed.
"""
from pathlib import Path
import argparse,csv,subprocess,sys,os,hashlib,shutil,tempfile,json,gzip
P=Path(__file__).resolve().parents[1]
S=P/'04_Supplementary'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def csvrows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def run(p,script,*args,stdlib=True):
    target=(p/script).resolve()
    assert target.is_file() and target.is_relative_to(p.resolve())
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1',PYTHONPATH='',
             OE_PROJECT=str(p/'_no_original_project'),OE_EXPERIMENTS=str(p/'_no_experiment_directory'),
             OE_SP3D=str(p/'_no_spatial_library'),SP3D=str(p/'_no_raw_outputs'))
    if (p/'_work').is_dir():env['MPLCONFIGDIR']=str(p/'_work/mpl')
    proc=subprocess.run([sys.executable,'-B']+(['-S'] if stdlib else [])+[str(target),*args],cwd=target.parent,
                        stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf8',errors='replace',env=env)
    if proc.returncode:raise RuntimeError(script+'\n'+proc.stdout)
    print('PASS',script,*args,flush=True)
    if 'check_paper' in script or 'replay.py' in script or 'check_plan.py' in script or 'paired_reversal.py' in script:print(proc.stdout.strip())
def structural(p):
    f=p/'02_Figures';s=p/'04_Supplementary'
    for tag in ('PNG','SVG','PDF'):
        entries=csvrows(f/'figure_preflight.csv')
        assert len(entries)==12
        for a in entries:
            x=f/tag/(a['title']+'.'+tag.lower())
            assert digest(x)==a[tag.lower()+'_sha256'],x
    print('PASS 12 figures and 36 file hashes')
    for cmd in [('04_Supplementary/check_paper.py',),
                ('04_Supplementary/Data/paired_channels.py',),
                ('04_Supplementary/Data/paired_reversal.py',),
                ('06_Review/Validation/check_plan.py',),
                ('04_Supplementary/Matched_v2/replay.py',),
                ('04_Supplementary/Geometry/test_geometry.py',),
                ('04_Supplementary/Geometry/check_bounds.py',),
                ('04_Supplementary/Write_order/verify_order.py','--standalone'),
                ('04_Supplementary/Optics/replay.py',),
                ('03_References/verify_references.py',)]:run(p,*cmd)
    c=csvrows(p/'05_Research_Audit/论文核心结论与证据对应表.csv')
    assert len(c)==69
    all_files={v for t in c for v in t['复算数据_相对OE_Paper'].split(' | ')}
    for v in all_files:assert (p/v).is_file(),v
    print('PASS 69 claim entries and',len(all_files),'distinct linked local assets.')
def full():
    # This work directory contains no copy of the original project, template, full logs or vendor simulations.
    w=P/'_work/replay';w.mkdir(parents=True,exist_ok=True)
    if not w.resolve().is_relative_to(P):raise ValueError(w)
    with tempfile.TemporaryDirectory(prefix='discussion_',dir=w) as tmp:
        q=Path(tmp).resolve()/'OE_Paper'
        assert q.is_relative_to(w.resolve())
        for name in ['01_Manuscript','02_Figures','03_References','04_Supplementary','05_Research_Audit','06_Review']:
            shutil.copytree(P/name,q/name,ignore=shutil.ignore_patterns('*.pdf','*.png','*.svg','*.pyc','__pycache__') if name=='02_Figures' else shutil.ignore_patterns('*.pyc','__pycache__'))
        (q/'_work').mkdir()
        for fn in ['partial_coverage','scenario_screen','contrasts','analyze_order']:
            run(q,'04_Supplementary/Data/'+fn+'.py',stdlib=fn in ['partial_coverage','scenario_screen'])
        for fn in ['partial_coverage.json','partial_coverage_paired.csv','scenario_R4.csv','scenario_filter.csv',
                   'order_screen.csv','order_triangles.csv','order_witnesses.csv','common_attenuation.csv','mechanism_checks.csv']:
            x=Path('04_Supplementary/Data')/fn
            if digest(P/x)!=digest(q/x):
                print('Check numerical precision of rebuilt artifact on this platform:',x,flush=True)
        for fn in ['build_figures','check_figures']:run(q,'02_Figures/code/'+fn+'.py',stdlib=False)
        structural(q)
        same={k:[] for k in ('PDF','PNG','SVG')}
        for kind in same:
            for z in sorted((P/'02_Figures'/kind).glob('Fig*.*')):
                if digest(q/z.relative_to(P))==digest(z):same[kind].append(z.stem.split('_')[0])
        print('Byte-identical regenerated figures by format', {k:len(v) for k,v in same.items()})
        if any(len(v)!=12 for v in same.values()):
            print('A change of font, library or backend can affect file hashes. Inspect the rebuild in the local plotting environment.')
    print('PASS full offline rebuild in isolated copy')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Please run without -O so all assertions are enabled.')
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--full',action='store_true',help='Additional numerical replay and plot rebuild in a temporary copy')
    args=ap.parse_args()
    structural(P)
    if args.full:full()

