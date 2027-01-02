"""Fresh destination. Local frozen source copies, no checkout or historical result needed as a start."""
from pathlib import Path as P
import argparse,sys,shutil,os,subprocess,time,hashlib,json
src=P(__file__).resolve().parent
ap=argparse.ArgumentParser()
ap.add_argument('--out',type=P,required=True)
ap.add_argument('--zig',type=P,default=P.home()/'Desktop/Graduation Project/tmp/oe_audit_1228/cc/ziglang/zig.exe')
a=ap.parse_args();dest=a.out.resolve();dest.mkdir(parents=True,exist_ok=False)
def cp(path):
 f=src/path;out=dest/path;out.parent.mkdir(parents=True,exist_ok=True)
 if f.is_dir():shutil.copytree(f,out)
 else:shutil.copyfile(f,out)
for folder in ['repos','experiments','OpticalWaveguideRouter2D','1217-report-materials','LOSS_AWARE_NATIVE_3D_ROUTING_1024','pkg/data','curve_metrics.py','verify_a.py','reproduce_all.py','sources_verified.json']:
 cp(folder)
for f in (src/'pkg').glob('*.py'):cp(f.relative_to(src))
os.environ.update(WAVEGUIDE_ROUTER_ROOT=str(dest/'OpticalWaveguideRouter2D'),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1',ZIG_GLOBAL_CACHE_DIR=str(dest/'zig_cache'),ZIG_LOCAL_CACHE_DIR=str(dest/'zig_local'),ZIG_LIB_DIR=str(a.zig.resolve().parent/'lib'))
os.chdir(dest)
for n in ['zig_cache','zig_local','build']:P(n).mkdir()
shutil.copyfile(a.zig,dest/'build/zig.exe')
assert subprocess.check_output([str(dest/'build/zig.exe'),'version']).strip()==b'0.13.0'
def run(tag,*args):
 cmd=[sys.executable,'-B','-u',*map(str,args)]
 print(tag,cmd,flush=True);t=time.perf_counter()
 with open(tag+'.log','xb') as out:r=subprocess.run(cmd,stdout=out,stderr=subprocess.STDOUT)
 with open('commands.jsonl','a',encoding='utf8') as log:print(json.dumps(dict(command=cmd,returncode=r.returncode,seconds=time.perf_counter()-t)),file=log)
 r.check_returncode()
run('recount','pkg/recount.py','--out','archive_check')
def archived(name,*args):run(name,'pkg/rerun_local.py','--repos','repos','--out',name,'--steps',*args)
archived('preflight','prepare')
for p,h in [('preflight/radius/00_baseline_frozen/routes_l3d.json','35d7ebed00339bee21fe0ca47075c9b34008120522a47933a099efacf0b90753'),('preflight/outputs/manual_c4_new_connectivity/inputs/connectivity_1024.csv','a4c9333742e46dbd3531b35ede0aa411c493515a2e57c33f8c30af06224f5dd1')]:
 assert hashlib.sha256(P(p).read_bytes()).hexdigest()==h
run('G4','verify_a.py','g')
run('solve','experiments/zero_crossing_1024/reproduce.py','Znew','--solve','--full','--zig',dest/'build/zig.exe')
run('Z_stages','verify_a.py','z')
archived('cold','cold')
archived('radius_run','current','v2')
run('verify','verify_a.py')

