from pathlib import Path as P
import json,sys,os,hashlib,subprocess,shutil,difflib,csv,math
from collections import defaultdict
os.chdir(P(__file__).resolve().parent)
sys.path.insert(0,'pkg')
import recount as rc,curve_metrics as cm
def read(p):return json.loads(P(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(P(p).read_bytes()).hexdigest()
def save(p,x):P(p).write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
def run(*cmd):
 print('>',*cmd,flush=True)
 subprocess.run([sys.executable,'-B',*map(str,cmd)],check=True)
src=P('experiments/zero_crossing_1024')
z=P('Znew')
e=src/'evidence'
rr=P('radius_run')
exp=P('cold/experiments/COLD_START_20_HEIGHT_1024')
c=exp/'03_fanout_and_xy/run_initial_20h'
n=exp/'04_initial_3d_and_e5_repair/nonc4_programme'
ea=n/'E3_family_pure_sa_seed11'
vjob='trial_results/V2_multi_radius_s1'
vc=rr/'radius'/vjob
v=rr/'staged_radius'/vjob
port=rc.load_ports()
def measure(key,path):
 rows=read(path)['routes']
 h=sorted(set(round(q['z_mm']*1000,8) for r in rows for q in r['parts'] if q['kind']=='flat'))
 totals,channels,events=rc.measure(key,rc.normalize(path,key,port),port)
 other,om,oe=cm.board_metrics(rows,port)
 ask=[other[x] for x in ['routed','same_height_events','unordered_pairs','transitions']]+[round(other['length_mm']/1000,9)]
 points=defaultdict(list)
 for a,b,d,x,y,_ in oe:points[(a,b,d)].append((x,y))
 event_ok=(len(events)==len(oe) and all(any(math.dist((x,y),pt)<1e-6 for pt in points[(a,b,d)]) for a,b,d,x,y,_ in events))
 channels_ok=all((om[i]['transitions'],om[i]['crossing_incidence'])==(t,inc) and abs(om[i]['length_mm']-l)<1e-7 for _,i,_,inc,t,l,d in channels)
 result=dict(geometry=str(path),sha256=sha(path),levels_um=h,levels_ok=h==rc.LEVELS,totals=totals,curve_metrics=other,all_events_match=event_ok,all_channels_match=channels_ok,both_agree=(ask==totals and event_ok and channels_ok))
 print(key,totals,'levels',len(h),'agree',result['both_agree'],flush=True)
 return result
def zcheck():
 records={}
 hist=read(e/'repeatability.json')
 records['solver_input']={key:sha(p)==hist[key] for key,p in [('solver',src/'weave.cpp'),('prepared_input',z/'paths.in'),('primary_input_g4',P('LOSS_AWARE_NATIVE_3D_ROUTING_1024/00_baseline_audit/G4/routes_l3d.json'))]}
 for tag,ref in [('first_zero','u3'),('low_loss','p1'),('final','p6')]:
  folder=z/('result' if tag=='final' else tag)
  dest=folder/'routes_l3d.json'
  if tag!='final' and not dest.exists():run(src/'paths.py','export','jitter5',z/(tag+'.txt'),folder)
  if tag!='final' and not (folder/'clearance.json').exists():run(src/'certify.py',dest,'--out',folder/'clearance.json')
  r=measure(tag,dest)
  r.update(schedule_sha256=sha(z/(tag+'.txt')),schedule_match=sha(z/(tag+'.txt'))==sha(e/(tag+'.txt')),log_exact=sha(z/(tag+'.log'))==sha(e/(ref+'.log')),clearance=read(folder/'clearance.json'))
  records[tag]=r
 save('Z_stages.json',records)
def overall():
 boards=dict(C4=c/'routes_l3d.json',E3=ea/'routes_l3d.json',V2=v/'routes_l3d_repaired.json',Z8204=z/'result/routes_l3d.json',G4=rr/'radius/00_baseline_frozen/routes_l3d.json')
 checks={}
 g=P('Geometry')
 g.mkdir(exist_ok=True)
 for tag,srcfile in boards.items():
  dst=g/(tag+'.json')
  if not dst.exists():shutil.copyfile(srcfile,dst)
  assert sha(dst)==sha(srcfile)
 if not P('Results').exists():
  subprocess.run([sys.executable,'-B','pkg/recount.py','--raw','Geometry','--out','Results'])
 for tag,path in boards.items():
  checks[tag]=measure(tag,path)
 for key,d in [('C4',c),('E3',ea)]:
  raw=read(d/'validation.json')
  checks[key].update(native_pass=raw['validation_pass'],validated_hash=raw['routes_file_sha256']==checks[key]['sha256'],violations=raw.get('violation_count',raw.get('counts',{}).get('violation_total')))
 def same(d):return {r['route_id']:r['parts'] for r in read(d/'routes_l3d.json')['routes'] if r['relation']=='same'}
 checks['E3'].update(u_count=len(same(ea)),same_u_as_c4=same(ea)==same(c),e5_handoff_exact=sha(ea/'routes_l3d.json')==sha(n/'E5_joint_repair_final/routes_l3d.json'))
 checks['V2_current']=measure('V2_current',vc/'routes_l3d_repaired.json')
 for tag,j in [('V2_current',vc),('V2',v)]:
  raw=read(rr/(tag+'_validation')/'validation.json')
  checks[tag].update(supplementary_pass=raw['supplementary_pass'],summary=raw['summary'],validated_hash=raw['routes_sha256']==checks[tag]['sha256'],repair=read(j/'routes_l3d_repaired.repair.json'))
  checks[tag+'_before_repair']=measure(tag+'_before_repair',j/'routes_l3d.json')
  checks[tag+'_before_repair']['status']='candidate only, before repair'
 def lines(folder):return (rr/folder/'02_engine/vbr/router.py').read_text(encoding='utf8').splitlines(True)
 P('V2_protocol.diff').write_text(''.join(difflib.unified_diff(lines('radius'),lines('staged_radius'),'current/router.py','staged/router.py')),encoding='utf8')
 raw=read(z/'result/validation.json')
 checks['Z8204'].update(native_pass=raw['raw_fixed_R15_validator_pass'],validated_hash=raw['geometry_sha256']==checks['Z8204']['sha256'],summary=read(z/'result/supplementary/validation.json')['summary'],continuous=read(z/'result/clearance.json'))
 save('Validation.json',checks)
 if not P('Fig5a.csv').exists():shutil.copyfile('Results/Fig5a.csv','Fig5a.csv')
if __name__=='__main__':
 os.environ['WAVEGUIDE_ROUTER_ROOT']=str(P('OpticalWaveguideRouter2D').resolve())
 if 'z' in sys.argv:zcheck()
 elif 'g' in sys.argv:save('shared_input_check.json',measure('G4',P('preflight/radius/00_baseline_frozen/routes_l3d.json')))
 else:overall()

