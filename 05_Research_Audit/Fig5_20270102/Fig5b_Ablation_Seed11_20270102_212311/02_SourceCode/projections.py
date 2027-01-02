"""Generate the A projection format directly from port coordinates. No plan reader."""
from wg import *
import math,random,netlist,orthogonal,port_u,devices
from tangents import tangent
from primitives import length,index
from original_A.paths import simple as jitter_shape
from collections import Counter
NAMES=('basic','short_s','skew_turn','unused','variable_radius')
def countS(ps):
    return sum(p['kind']==q['kind']=='arc' and p['sweep']*q['sweep']<0 for p,q in zip(ps,ps[1:]))
def opts(r,arms,geom,cfg):
    i=r['route_id'];o,d,v=devices.pose(r)
    fraction=random.Random(cfg['seed']*2000+i).uniform(.10,.90)
    rel=r['relation'];u=abs(v.imag)
    small=rel=='opposite' and .00001<u<30.
    if rel=='same': ps=tangent(r,arms[i],arms[i])
    elif small:
        # Conventional four orthogonal R15 corners with positive straight lengths between turns.
        ps=next(orthogonal.conventional(r,1))
    else:ps=jitter_shape(r,fraction)
    yield 0,ps
    if not geom:return
    if small:
        yield 1,jitter_shape(r,fraction)
    if rel in ('same','adjacent'):
        rng=random.Random(cfg['seed']*1000003+i)
        legal=[R for R in cfg['radii'] if (u>2*R+.25 and arms[i]+R<149.9 if rel=='same' else min(v.real,u)>R+6.)]
        for R in rng.sample(legal,min(len(legal),cfg['radius_slots'])):
            if rel=='same': yield 4,tangent(r,arms[i],arms[i],R)
            else:
                q=o+d*(v.real-R)
                a,z,w=devices.arc(q,d,math.copysign(math.pi/2,v.imag),R)
                yield 4,[devices.line(devices.xy(o),devices.xy(q)),a,devices.line(devices.xy(z),devices.xy(o+d*v))]
        if rel=='adjacent':
            from options_b import spatial
            step=rng.choice(cfg['skew_magnitudes'])
            for ps in spatial(r,[-step,step]):yield 2,ps

def device_cells(dev,step):
    for part in dev['pieces']:
        x=part['start'];y=part['end'];alpha=part.get('sweep_rad',0)
        L=part['radius_mm']*alpha if alpha else math.dist(x,y)
        n=math.ceil(L/step)
        last=x
        for k in range(1,n+1):
            if k==n:q=y
            elif alpha:
                c=part['center'];t=k/n
                q=[z+((a-z)*math.sin((1-t)*alpha)+(b-z)*math.sin(t*alpha))/math.sin(alpha)for a,b,z in zip(x,y,c)]
            else:q=[a+(b-a)*k/n for a,b in zip(x,y)]
            lo,hi=sorted((last[2]*20,q[2]*20))
            yield (*last[:2],*q[:2],lo,hi)
            last=q
def arclength(p):
    if p['kind']!='device':return length(p)
    return sum(part['radius_mm']*part['sweep_rad'] if 'sweep_rad'in part else math.dist(part['start'],part['end']) for part in p['pieces'])
def print_route(f,r,q,lab,step,isbase):
    fam,ps=q
    print(r['route_id'],index(r['start_z_mm']),lab,len(ps),*(()if isbase else(fam,)),file=f)
    for p in ps:
        L=arclength(p)
        if p['kind']=='device':
            v=list(device_cells(p,step)); print(2,L,p['dz'],len(v),file=f)
            for a in v:print(*a,file=f)
        else: print(int(p['kind']=='arc'),L,*p['p0'],*p['p1'],*p.get('center',[0,0]),p.get('radius',0),p.get('start_angle',0),p.get('sweep',0),file=f)
def create(rr,z,geom,folder,cfg):
    # Common U geometry uses the port-interval nesting order. No assigned height is returned to the DP.
    arms=port_u.u_arms(rr,ordering_seed=cfg['seed'])
    require(len(arms)==368,'return count')
    registry={};tabledata=[];sizes=Counter();total=0
    for r in rr:
        i=r['route_id'];bank=list(opts(r,arms,geom,cfg));registry[i]=bank
        start,end=netlist.ports(r)
        for k,(fam,ps) in enumerate(bank):
            require(all(math.dist(p['p1'],q['p0'])<1.e-7 for p,q in zip(ps,ps[1:])),'continuity')
            require(math.dist(ps[0]['p0'],start)<1e-7 and math.dist(ps[-1]['p1'],end)<1e-7,'port')
            require(all(min(*p['p0'],*p['p1'])>=-1e-7 and max(*p['p0'],*p['p1'])<=150+1e-7 for p in ps),'bbox')
            require(all(min(abs(x-y)for x,y in zip(p['p0'],p['p1']))<1e-7 for p in ps if p['kind']=='line'),'diagonal')
            ns=countS(ps);nv=sum(p.get('radius',15)>15+1.e-8 for p in ps);nd=sum(p['kind']=='device'for p in ps)
            require((fam==1)==bool(ns) and (fam==4)==bool(nv) and (fam==2)==bool(nd),'wrong family')
            require((fam==0)==(k==0)and (not fam or geom),'feature gate')
            require(all(abs(abs(p['sweep'])-math.pi/2)<1.e-7 for p in ps if p['kind']=='arc' and fam!=1),'orthogonality')
            sizes[fam]+=1;total+=1
            tabledata.append(dict(route_id=i,key=k,family=fam,structure=NAMES[fam],relation=r['relation'],projected_or_device_mm=math.fsum(map(arclength,ps)),pieces=ns+nv+nd if fam else 1,geometry_sha=key(ps)))
    with (folder/'paths.in').open('x',encoding='ascii',newline='\n') as f:
        for r,h in zip(rr,z):print_route(f,r,registry[r['route_id']][0],h,cfg['step'],True)
        for r,h in zip(rr,z):
            for q in registry[r['route_id']][1:]:print_route(f,r,q,h,cfg['step'],False)
    write(folder/'catalog.json.gz',registry,compact=True)
    table(folder/'catalog.csv',tabledata)
    table(folder/'U_arms.csv',[dict(route_id=i,depth_mm=h) for i,h in sorted(arms.items())])
    meta=dict(options=total,by_family={k:sizes[i] for i,k in enumerate(NAMES)},basic_sha=key([v[0]for v in registry.values()]),catalog_sha=sha(folder/'catalog.json.gz'),paths_sha=sha(folder/'paths.in'),u_arms_sha=key(arms))
    write(folder/'summary.json',meta)
    return meta

