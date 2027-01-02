"""Independent, feature-specific XY/device candidate generation and exact schedule rendering."""
from wg import *
from collections import Counter,defaultdict
from functools import lru_cache
import bisect,math,random,struct
import model,netlist,devices,orthogonal
from tangents import tangent
from primitives import line,point,heights,index,simple,length

@lru_cache(None)
def turns(adjacent):
    # Coordinates are always generated from the ports. Rounding is exactly the
    # registered block precision. For adjacent sides both angles must be registered.
    eps=[]
    for s in model.db()[1]:
        if len(s)!=1 or s[0][1]!=round(1/15.,12):continue
        x=s[0][0]/15
        if not 1.e-4<x<math.pi/2-1.e-4:continue
        if adjacent and not devices.single_ok(math.pi/2-x):continue
        eps.append(x)
    return sorted(eps)

def fit(r,left,right,calibrated):
    kind=r['relation'];_,_,v=devices.pose(r);f,u=v.real,abs(v.imag)
    if kind=='same':return tangent(r,left,left)
    if kind=='opposite' and u<1e-8:return [line(*netlist.ports(r))]
    adj=kind=='adjacent'
    if adj:
        left=min(f-15.25,left);right=min(u-15.25,right)
    if not calibrated:return tangent(r,left,right)
    if adj:theta=math.atan2(u-right-15,f-left-15)
    else:
        a,b=f-left-right,u-30
        theta=math.atan2(b,a)+math.atan2(30,math.sqrt(a*a+b*b-900))
    seq=turns(adj);pos=bisect.bisect_left(seq,theta)
    for i in sorted(range(max(0,pos-4),min(len(seq),pos+4)),key=lambda j:abs(seq[j]-theta)):
        t=seq[i]
        if adj:
            newright=u-15-math.tan(t)*(f-left-15)
        else:
            run=(u-30*(1-math.cos(t)))/math.sin(t)
            if run<=.1:continue
            newright=f-left-30*math.sin(t)-run*math.cos(t)
        if newright<.15:continue
        ps=tangent(r,left,newright)
        if all(key in model.db()[1]for key in model.blocks(ps)):return ps
    return None

def regular(r,n,calibrated=True):
    rid=r['route_id'];rel=r['relation']
    if rel=='opposite' and abs(devices.pose(r)[2].imag)<1e-8:
        yield [line(*netlist.ports(r))];return
    jitter=[(0,0),(.125,.125),(-.125,-.125),(-.25,-.25),(-.5,-.5),(-1,-1),(-2,-2),(-.25,0),(0,-.25),(.25,-.25),(-.25,.25),(-.75,0),(0,-.75),(-3,-3),(-4,-4),(.5,.5),(1.,1.)]
    for k in range(n):
        rng=random.Random(972571*rid+391*(k if k>=18 else 0))
        a,b=[rng.uniform(5.35,9.5) for _ in range(2)]
        if k<17:a+=jitter[k][0];b+=jitter[k][1]
        if k==17:
            if rel=='adjacent' or (rel=='opposite' and abs(devices.pose(r)[2].imag)>30.01):
                yield simple(r);continue
            a=b=7.
        if k>=18:
            if k%3==0:a,b=[rng.uniform(.65,18) for _ in range(2)]
            if k%3==1:a,b=[rng.uniform(2.8,6.5) for _ in range(2)]
            if rel=='same' and k%4==2:a=rng.uniform(10,31)
        ps=fit(r,a,b,calibrated)
        if ps:yield ps

def variable(r):
    _,_,v=devices.pose(r)
    if r['relation']=='opposite':return
    seen=set()
    for radius in (17.,20.,23.,25.,30.,40.,50.):
        if r['relation']=='same':
            if abs(v.imag)<2*radius+.5:continue
            ps=tangent(r,7,7,radius)
        else:
            if min(v.real,abs(v.imag))<radius+1:continue
            p,d,w=devices.pose(r)
            q=p+d*(w.real-radius)
            art,q2,d2=devices.arc(q,d,math.copysign(math.pi/2,w.imag),radius)
            ps=[line(devices.xy(p),devices.xy(q)),art,line(devices.xy(q2),devices.xy(p+w*d))]
        if all(a in model.db()[1] for a in model.blocks(ps)):yield ps

def nshort(ps):
    prev=None;n=0
    for p in ps:
        if p['kind']=='arc':
            if prev is not None and prev*p['sweep']<0:n+=1
            prev=p['sweep']
        else:prev=None
    return n

def features(cfg):
    return {k:cfg[k] for k in ('conventional','short_s','inclined','through','variable_radius','calibrated','regular_slots','short_slots','turn_slots','diagonal','compact','opposite_tangent','extra_planar')}

def options(r,fixed,cfg):
    i=r['route_id'];seen=set()
    if i in fixed:yield 0,fixed[i];return
    pools=[]
    if cfg['conventional']:pools.append((0,orthogonal.conventional(r,cfg['regular_slots'])))
    if cfg['short_s']:pools.append((1,devices.short_options(r,cfg['short_slots'])))
    if cfg['inclined']:pools.append((2,devices.candidates(r,'skew_turn',cfg['turn_slots'])))
    if cfg['through']:pools.append((3,devices.candidates(r,'through_ramp',cfg['turn_slots'])))
    if cfg['extra_planar']:pools.append((4,orthogonal.extra(r,cfg,regular)))
    for family,stream in pools:
        for ps in stream:
            require(bool(nshort(ps))==(family==1),'short S gate')
            if cfg['calibrated']:require(all(a in model.db()[1]for a in model.blocks(ps)),('missing arc',i,ps))
            if any(min(p['p0'])< -1e-8 or max(p['p0'])>150+1e-8 for p in ps):continue
            sig=tuple((p['kind'],round(p['p0'][0],8),round(p['p0'][1],8),p.get('id','')) for p in ps)
            if sig in seen:continue
            seen.add(sig);yield family,ps

def emit_stream(f,ps):
    for p in ps:
        if p['kind']=='device':
            obj=devices.part_at(p,0.)
            f.write(struct.pack('<ii',p['dz'],len(obj['pieces'])))
            for s in obj['pieces']:
                f.write(struct.pack('<10d',*s['start'],*s['end'],*s.get('center',(0.,0.,0.)),s.get('sweep_rad',0.)))
        else:
            f.write(struct.pack('<ii10d',0,1,*p['p0'],0,*p['p1'],0,*p.get('center',(0.,0.)),0,abs(p.get('sweep',0.))))
def generate(dest,cfg):
    dest=ensure(dest);t=time.perf_counter()
    rr=netlist.load();fixed=netlist.locks(rr);stats=[];tot=Counter()
    with (dest/'catalog.bin').open('wb') as f,(dest/'bodies.jsonl.gz').open('wb') as h,gzip.GzipFile(fileobj=h,filename='',mode='wb',mtime=0,compresslevel=2)as z:
        f.write(struct.pack('<ii',24031,1024))
        for r in rr:
            i=r['route_id'];opts=list(options(r,fixed,cfg))
            if cfg['conventional'] or i in fixed:require(opts and opts[0][0]==0,('no ordinary projection',i))
            hist=Counter(o[0]for o in opts);tot.update(hist)
            stats.append(dict(route_id=i,locked=int(i in fixed),**{key:hist[j]for j,key in enumerate(['ordinary','short_s','inclined','through','extra_planar'])}))
            z.write(json.dumps(opts,allow_nan=False,separators=(',',':')).encode()+b'\n')
            f.write(struct.pack('<iiii',i,index(r['start_z_mm']),int(i in fixed),len(opts)))
            for fam,ps in opts:
                f.write(struct.pack('<ii',fam,len(ps)));emit_stream(f,ps)
    table(dest/'catalog.csv',stats)
    result=dict(sha256=sha(dest/'catalog.bin'),plans_sha256=sha(dest/'bodies.jsonl.gz'),input_sha256=sha(NET),features=features(cfg),generation_s=time.perf_counter()-t,by_family={name:tot[i] for i,name in enumerate(['ordinary','short_s','inclined','through','extra_planar'])},options=tot.total(),locked=len(fixed))
    write(dest/'catalog.json',result);return result

def schedules(p):
    result={}
    for line_ in p.read_text().splitlines():
        i,j,*vals=line_.split();i=int(i);j=int(j)
        require(i not in result and j>=0 and len(vals)%3==0,'duplicate or malformed plan')
        result[i]=(j,[(int(a),float(b),int(c)) for a,b,c in zip(vals[::3],vals[1::3],vals[2::3])])
    return result

def lift(ps,z,jumps):
    parts=[];batch=[];used=0;z0=z
    def flush():
        require(batch,'zero platform')
        parts.append(dict(kind='flat',primitives=batch.copy(),z_mm=heights(z)));batch.clear()
    for k,p in enumerate(ps):
        if p['kind']=='device':
            flush();parts.append(devices.part_at(p,heights(z)));z+=p['dz'];continue
        prev=0.
        for seg,u,target in jumps:
            if seg!=k:continue
            require(p['kind']=='line' and prev<u and 0<abs(target-z)<=9,'jump')
            h=heights(target)-heights(z);theta=math.acos(1-abs(h)/30);span=30*math.sin(theta)
            require(u+span<length(p),'vertical arc does not fit')
            a=point(p,u);b=point(p,u+span);batch.append(line(point(p,prev),a));flush()
            parts.append(dict(kind='transition',start=a,end=b,direction=[(v-w)/math.dist(a,b)for w,v in zip(a,b)],z0=heights(z),z1=heights(target),radius_mm=15.,theta_rad=theta,length_mm=30*theta,footprint_mm=span))
            z=target;prev=u+span;used+=1
        batch.append(p if not prev else line(point(p,prev),p['p1']))
    flush()
    require(z0==z and used==len(jumps),'endpoint height')
    return parts
def proposals(p):
    for row in p.read_text().splitlines():
        ticket,style,i,j,*vals=row.split()
        require(len(vals)%3==0,'truncated trial')
        yield int(ticket),style,int(i),(int(j),[(int(a),float(b),int(c)) for a,b,c in zip(vals[::3],vals[1::3],vals[2::3])])
class Reader:
    def __init__(self,cache,flags):
        self.path=cache;self.meta=read(cache/'catalog.json')
        require(self.meta['features']==features(flags) and self.meta['input_sha256']==sha(NET) and self.meta['plans_sha256']==sha(cache/'bodies.jsonl.gz'),'catalogue gate mismatch')
        self.rr=netlist.load()
        with gzip.open(cache/'bodies.jsonl.gz','rb')as f:self.raw=list(f)
        self.bank={}
    def get(self,i,j):
        if i not in self.bank:
            if len(self.bank)>12:self.bank.clear()
            self.bank[i]=json.loads(self.raw[i-1])
        return self.bank[i][j]
    def routes(self,moves):
        result=[]
        for i,(k,jumps) in sorted(moves.items()):
            r=self.rr[i-1];fam,ps=self.get(i,k)
            result.append(dict(r,parts=lift(ps,index(r['start_z_mm']),jumps)))
        return result
