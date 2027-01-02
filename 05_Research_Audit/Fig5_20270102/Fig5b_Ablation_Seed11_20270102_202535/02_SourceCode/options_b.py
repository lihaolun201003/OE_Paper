"""Separate module switches, one common orthogonal candidate generator."""
from wg import require
from primitives import line,length
import devices,orthogonal,math
from functools import lru_cache

@lru_cache(None)
def local_turn(sign,steps):
    # Solve a 90-degree elevation change in a local, right-handed port frame.
    # The two horizontal stubs are included in the registered collision primitive.
    from free_shapes import Window,skew_params
    rise=steps*.05
    r,_=skew_params(90,steps*50,15.)
    w=r+.125
    d=(1.,0.,0.);e=(0.,float(sign),0.)
    local=Window(0,0,0,0,(0.,0.,0.),(w,sign*w,rise),(w,0.,0.),d,e,w,w,0.,90,1.,e)
    ps=local.make(0,90,15.)
    require(ps and len(ps)==4,'skew construction')
    return w,ps

def spatial(r,steps):
    if r['relation']!='adjacent':return
    o,d,v=devices.pose(r)
    s=1 if v.imag>0 else -1
    for h in steps:
        w,parts=local_turn(s,h)
        a=v.real-w;b=abs(v.imag)-w
        if min(a,b)<.25:continue
        p=o+d*a;q=p+d*complex(w,s*w)
        def place(t):return [*devices.xy(p+d*complex(*t[:2])),t[2]]
        placed=[]
        for t in parts:
            u=t.copy()
            for field in ['start','end','center']:
                if field in t:u[field]=place(t[field])
            placed.append(u)
        device=dict(kind='device',p0=devices.xy(p),p1=devices.xy(q),id='Q90_%+d'%h,dz=h,pieces=placed)
        yield [line(devices.xy(o),device['p0']),device,line(device['p1'],devices.xy(o+v*d))]

def generate_options(r,cfg):
    from catalogue import nshort,variable
    pools=[(0,orthogonal.conventional(r,cfg['regular_slots']))]
    if cfg['special']:
        pools.extend([(1,devices.short_options(r,cfg['short_slots'])),(2,spatial(r,cfg['spatial_steps'])),(4,variable(r))])
    seen=set()
    for fam,gen in pools:
        for ps in gen:
            if not ps:continue
            if any(min(*p['p0'],*p['p1'])< -1e-8 or max(*p['p0'],*p['p1'])>150+1e-8 for p in ps):continue
            require(all(min(abs(a-b) for a,b in zip(p['p0'],p['p1']))<1e-7 for p in ps if p['kind']=='line'),'diagonal')
            require((nshort(ps)>0)==(fam==1),'short S gate')
            require(any(p['kind']=='device' for p in ps)==(fam==2),'spatial gate')
            require(any(p.get('radius',15)>15+1e-9 for p in ps)==(fam==4),'radius gate')
            require(all(abs(abs(p['sweep'])-math.pi/2)<1e-8 for p in ps if p['kind']=='arc' and fam!=1),'orthogonal turn')
            require(all(math.dist(a['p1'],b['p0'])<1e-7 for a,b in zip(ps,ps[1:])),'chain')
            token=tuple((p['kind'],round(p['p0'][0],8),round(p['p0'][1],8),p.get('id',''))for p in ps)
            if token in seen:continue
            seen.add(token)
            yield fam,ps

