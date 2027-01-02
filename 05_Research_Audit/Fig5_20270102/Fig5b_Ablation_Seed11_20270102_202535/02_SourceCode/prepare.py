"""Prepare from local code only. No experiment outputs are staged."""
import os,shutil,sys,subprocess,hashlib,json,difflib,platform
from pathlib import Path as P
here=P(__file__).resolve().parent
root=here.parent
p=P.home()/'Desktop/Graduation Project'
audit=p/'Fig5_Performance_Audit_20270101'
src=audit/'zero'
repo=p/'tmp/fig5_upload_20270101/repo'
os.chdir(here)
def sha(f):return hashlib.sha256(P(f).read_bytes()).hexdigest()
def save(p,d):P(p).write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf8')
files=['wg.py']+['02_Router/'+x for x in 'kernel.cpp primitives.hpp advanced.hpp netlist.py family.py weighted.py returns.py'.split()]+['03_Geometry/'+x+'.py' for x in 'primitives orthogonal catalogue devices tangents free_shapes'.split()]+['06_Validation/'+x+'.py' for x in 'continuous curve_metrics verify'.split()]
orig=here/'upstream'
origin=[]
for f in files+['01_Inputs/connections.csv','01_Inputs/physics.json']:
 is_data=f.startswith('01_Inputs/')
 out=(root if is_data else orig)/f
 out.parent.mkdir(exist_ok=True,parents=True)
 shutil.copyfile(src/f,out)
 origin.append(dict(path=f,sha256=sha(out),source=str(src/f)))
if sha(root/'01_Inputs/connections.csv')!='a4c9333742e46dbd3531b35ede0aa411c493515a2e57c33f8c30af06224f5dd1':raise RuntimeError('unexpected input')
for f in [audit/'性能差距与补充实验报告.md',audit/'history3d/历史三维布线专项审计.md',audit/'layer/分层差距复核.md',audit/'swap/标签迁移专项报告.md',src/'README.md',src/'config.json',repo/'08_补充实验与核验/实验定义明细_双语.md',repo/'09_Unified_3D_Waveguide_Router/README.md',repo/'10_Fig5_Experiments/README.md',p/'OE_Paper/Revision_01/04_Supplementary/Geometry/Algorithm_details.md',p/'work/1130-report-materials/experiments/COLD_START_20_HEIGHT_1024/12_reports/REPRODUCTION.md',p/'work/11.9-second-report-all-work/experiments/NEW_MANUAL_CSV_1024_FULL_CAMPAIGN/inputs/connectivity_1024.csv',p/'1217-report-materials/experiments/variable_bend_radius_1024/02_engine/vbr/router.py']:
 origin.append(dict(source=str(f),sha256=sha(f),reference_only=True))
for d in [repo,p/'OE_Paper',p/'work/1130-report-materials',p/'work/11.9-second-report-all-work',p/'1217-report-materials']:
 origin.append(dict(repository=str(d),head=subprocess.check_output(['git','-C',str(d),'rev-parse','HEAD'],text=True).strip()))
save(root/'03_Configurations/provenance.json',origin)
def sub(s,u,v):
 if s.count(u)!=1:raise ValueError((u,s.count(u)))
 return s.replace(u,v)
def segment(s,x,y,new):
 a=s.index(x);b=s.index(y,a)
 return s[:a]+new+s[b:]
def patch(name,s):
 if name=='wg.py':
  s=sub(s,'BASE=Path(__file__).resolve().parent','CODE=Path(__file__).resolve().parent\nBASE=CODE.parent')
  s=sub(s,"str(BASE/sub)","str(CODE/sub)")
  s=segment(s,'MODEL=BASE/', 'def require','')
 if name=='kernel.cpp':
  s='#define NOMINMAX\n#include <windows.h>\n'+s
  s=sub(s,'ofstream ledger,action,trace;',"""ofstream ledger,action,trace;
double startTime=0.,limitSec=0.;
long long displaced=0;
double wall(){
    LARGE_INTEGER t,f; QueryPerformanceFrequency(&f); QueryPerformanceCounter(&t);
    return double(t.QuadPart)/double(f.QuadPart)-startTime;
}
bool expired(){return wall()>=limitSec-.25;}
""")
  s=sub(s,'r.assigned>=0&&r.assigned<20','(labelFee==0?r.assigned==-1:(r.assigned>=0&&r.assigned<20))')
  s=sub(s,'<<committed<<","<<rollbacks<<endl;', '<<committed<<","<<rollbacks<<","<<displaced<<","<<setprecision(16)<<wall()<<endl;')
  s=sub(s,'multi_committed,rollbacks\\n','multi_committed,rollbacks,joint_displaced,elapsed_s\\n')
  s=sub(s,'for(int id:missing){','for(int id:missing){\n            if(expired()){stats("timeout",pass);return false;}')
  s=sub(s,'for(int id:order){','for(int id:order){\n            if(expired()){stats("timeout",pass);return;}')
  s=sub(s,'ios::sync_with_stdio(false);','startTime=stod(getenv("F5_QPC"));limitSec=stod(getenv("F5_WALL_LIMIT"));\n    ios::sync_with_stdio(false);')
  s=sub(s,'init();read_bank(argv[1],argv[2],mask);bool ok=true;',"""ensure(stage=="factorial"&&start=="-"&&!permit&&canLift&&grouped&&moveXY&&strategy==4,"only cold zero routing");
    ensure(mask==1||mask==23,"only registered arms");
    init();read_bank(argv[1],argv[2],mask);bool ok=true;
    for(int i=1;i<=N;++i)ensure(!nets[i].locked,"no pre-routed nets");
    stats("ready",0);""")
  s=segment(s,'void restore(const string&path)', 'void stats(', '')
  s=segment(s,'    if(start=="-")ok=construct(', '    snapshot("final.moves");', '''    ok=construct(false,false,1);
    stats("initial",0);snapshot("initial.moves");
    if(ok&&iterations>0&&!expired()){
        rng.seed(uint32_t(seed)+64199u);
        improve(checkpoint,iterations);
    }
''')
  s=s.replace('+(priceV?.25*vert[abs(b-a)]:0.)','')
  s=sub(s,'if(permit)single(id,k);\n            else if(stage=="factorial")chain(id,k,x,pass,0.);\n            else transaction(id,k,x,alt,pass);','chain(id,k,x,pass,0.);')
  s=segment(s,'void single(int id,','#include "advanced.hpp"','')
  s=s.replace('bool priceV=false;\ndouble vert[10]{};','')
  s=s.replace('int alt=tickets()%1000000;', '(void)tickets();')
 if name=='advanced.hpp':
  s=s[:s.index('void refine(')]

  s=sub(s,'ensure(!used[j],"cyclic removal");','if(j!=id)++displaced;\n        ensure(!used[j],"cyclic removal");')
  s=s.replace('oldcost+=base(p);','oldcost+=p.length;').replace('newcost+=base(p);','newcost+=p.length;')
 if name=='devices.py':
  s=s.replace('import model\n','')
  s=segment(s,'def place(', 'def short_options(','''def part_at(obj,z):
    # An independent copy with absolute Z on the physical height grid.
    out=[]
    for piece in obj["pieces"]:
        q=dict(piece)
        for k in ("start","end","center"):
            if k in q:q[k]=[*q[k][:2],round(q[k][2]+z,12)]
        out.append(q)
    return dict(kind="skew_turn",pieces=out)

''')
  s=s.replace('random.Random(8737+r[\'route_id\'])','random.Random(11*1000003+8737+r[\'route_id\'])')
 if name=='orthogonal.py':
  s=segment(s,'@lru_cache(None)','LEAD=', '')
  s=s[:s.index('def extra(')]
  s=s.replace('random.Random(8977*r','random.Random(11*1000003+8977*r')
 if name=='netlist.py':
  s=segment(s,'def nesting_templates','def describe','').replace('from returns import best,ids\n','')
 if name=='catalogue.py':
  s=s.replace('import model,netlist,devices,orthogonal','import netlist,devices,orthogonal')
  s=segment(s,'@lru_cache(None)','def variable(', '')
  s=sub(s,"if all(a in model.db()[1] for a in model.blocks(ps)):yield ps","yield ps")
  s=segment(s,'def features(', 'def emit_stream(','''def features(cfg):
    return {k:cfg[k] for k in ("special","regular_slots","short_slots","spatial_steps","seed")}
def options(r,fixed,cfg):
    from options_b import generate_options
    yield from generate_options(r,cfg)
''')
  s=s.replace("if cfg['conventional'] or i in fixed:require","require")
  s=s.replace("['ordinary','short_s','inclined','through','extra_planar']","['ordinary','short_s','skew_turn','unused','variable_radius']")
 if name=='verify.py':
  s=s.replace('import continuous as g, curve_metrics as cm, model as optical','import continuous as g, curve_metrics as cm').replace('from strict.d56.index import D56Index','')
  s=segment(s,'def strict_windows(', 'def clear(', '')
  s=segment(s,'def aggregate(', 'def verify(', '''def aggregate(ch):
    out={k:sum(a[k]for a in ch)for k in ('transitions','vertical_mm','short_s','short_s_joins','inclined','through','ordinary','straight_ramps','arcs','non_r15')}
    out['length_m']=math.fsum(a['length_mm']for a in ch)/1000
    out['max_transitions']=max(a['transitions']for a in ch)
    return out
''')
  s=segment(s,'    events=sorted(cm.intersections(by))','    v=dict(passed=', '''    require(not allow,"crossing exemptions disabled")
    events=sorted(cm.intersections(by))
    ev=[dict(z_um=h,route_a=a,route_b=b,x_mm=x,y_mm=y,angle_deg=t)for h,a,b,x,y,t in events]
    count=Counter(i for e in events for i in e[1:3])
    for a in ch:a['crossing_incidence']=count[a['route_id']]
    bad,counts=clear(spans,set())
    if events:bad.append(dict(status="violation",reason="crossing-free hard target"))
    if not flags["special"] and any(a[k] for a in ch for k in ["short_s","non_r15","inclined","through"]):
        bad.append(dict(status="violation",reason="OFF gate"))
    missing=sorted(set(ref)-seen);ct=Counter(t["status"] for t in bad);n=0
    witness=level_witness(by)
''')
  s=segment(s,',unpriced_routes=',',min_clearance_um=', '')
  s=s.replace(",'per_arm_db'",'')
  s=s[:s.rindex("if __name__=='__main__'")]
 return s
diff=[]
for f in files:
 if f.endswith('returns.py'):continue
 old=(orig/f).read_text(encoding='utf-8-sig')
 new=patch(P(f).name,old)
 out=P(f);out.parent.mkdir(exist_ok=True,parents=True);out.write_text(new,encoding='utf8')
 if f.endswith('.py'):compile(new,f,'exec')
 diff+=list(difflib.unified_diff(old.splitlines(True),new.splitlines(True),'upstream/'+f,f))
P('changes.diff').write_text(''.join(diff),encoding='utf8')
print('Source preparation complete',len(origin),len(diff))


