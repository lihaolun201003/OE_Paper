from pathlib import Path as P
import os, csv,hashlib,json,shutil,subprocess,sys,platform
p=P.home()/'Desktop'/'Graduation Project'
a=P(__file__).resolve().parent
os.chdir(a)
def sha(data):return hashlib.sha256(data).hexdigest()
def cp(src,dst):
 dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
sources=[]
for r in csv.DictReader(open('pkg/data/sources.csv',encoding='utf-8-sig')):
 repo=r['repo'];rev=r['revision'];name=r['path'];out=P('repos')/repo/name
 found=False
 for root in [p/'work'/repo,p/repo,p/'tmp'/'1217-phase3-publish',p/'tmp'/'1217-rsoft-publish',p]:
  src=root/name
  for method in ['file','git']:
   if method=='file':
    if not src.is_file():continue
    raw=src.read_bytes()
   else:
    if not (root/'.git').exists():continue
    x=subprocess.run(['git','-C',str(root),'show',rev+':'+name],capture_output=True)
    if x.returncode:continue
    raw=x.stdout
   if sha(raw.replace(b'\r\n',b'\n'))==r['sha256_lf']:
    if name.endswith('00_baseline_frozen/routes_l3d.json'):
     orig=p/'LOSS_AWARE_NATIVE_3D_ROUTING_1024/00_baseline_audit/G4/routes_l3d.json'
     if raw.replace(b'\r\n',b'\n')==orig.read_bytes().replace(b'\r\n',b'\n'): raw=orig.read_bytes();src=orig;method='exact G4'
    out.parent.mkdir(exist_ok=True,parents=True);out.write_bytes(raw)
    sources.append(dict(r,origin=str(src),method=method,sha256=sha(raw)))
    found=True;break
  if found:break
 if not found:print('not present:',name)
P('sources_verified.json').write_text(json.dumps(sources,ensure_ascii=False,indent=1),encoding='utf8')
print('verified',len(sources))
z=P('experiments/zero_crossing_1024')
s=p/z
m=json.loads((s/'manifest.json').read_text())
for n,d in m.items():
 if not n.startswith('result/') and not n.startswith('evidence/'):
  assert sha((s/n).read_bytes())==d;cp(s/n,z/n)
for n in ['repeatability.json','u3.log','p1.log','p6.log','first_zero.txt','low_loss.txt','final.txt']:
 src=s/'evidence'/n;assert sha(src.read_bytes())==m['evidence/'+n];cp(src,z/'evidence'/n)
cp(s/'manifest.json',z/'manifest.json')
for path in ['LOSS_AWARE_NATIVE_3D_ROUTING_1024/00_baseline_audit/G4/routes_l3d.json','LOSS_AWARE_NATIVE_3D_ROUTING_1024/00_baseline_audit/G4/crossing_events.csv','LOSS_AWARE_NATIVE_3D_ROUTING_1024/00_baseline_audit/environment.json','LOSS_AWARE_NATIVE_3D_ROUTING_1024/01_optical_model/source_snapshot.zip']:
 cp(p/path,P(path))
for path in ['OpticalWaveguideRouter2D/four_side_1024','1217-report-materials/experiments/variable_bend_radius_1024/02_engine','1217-report-materials/experiments/variable_bend_radius_1024/04_validation']:
 for src in (p/path).rglob('*.py'):cp(src,src.relative_to(p))
for src in (p/'1217-report-materials/experiments/variable_bend_radius_1024/00_baseline_frozen').glob('*'):
 if src.is_file():cp(src,src.relative_to(p))
import numpy, scipy,shapely
env=dict(python=sys.version,platform=platform.platform(),numpy=numpy.__version__,scipy=scipy.__version__,shapely=shapely.__version__,compiler=subprocess.check_output([os.environ['TEMP']+'/zero_1024_build/ziglang/zig.exe','version']).decode().strip())
print(env)
P('environment.json').write_text(json.dumps(env,indent=2))

