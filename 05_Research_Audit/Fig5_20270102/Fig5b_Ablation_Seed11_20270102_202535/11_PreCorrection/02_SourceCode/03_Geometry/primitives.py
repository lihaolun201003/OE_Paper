"""Analytic R15 primitives extracted from the archived netlist solver."""
from math import atan2, cos, sin, pi, acos, dist
def heights(i):
    return (i*50-325)/1000

def index(z):
    return round((z+.325)*20)

def line(p,q):
    return dict(kind='line',p0=list(p),p1=list(q),layer=0)

def length(p):
    if p['kind']=='arc':
        return p['radius']*abs(p['sweep'])
    return dist(p['p0'],p['p1'])

def existing(r):
    body=[]
    for f in r['parts']:
        if f['kind']=='transition':
            ps=[line(f['start'],f['end'])]
        else:
            ps=f['primitives']
        for p in ps:
            if body and body[-1]['kind']==p['kind']=='line':
                assert abs(dist(body[-1]['p0'],p['p1'])-length(body[-1])-length(p))<1e-6
                body[-1]=line(body[-1]['p0'],p['p1'])
            else:
                body.append(p.copy())
    return body

def simple(r, shift=0.5):
    # R15 tangent 90-degree turns or a symmetric pair of partial arcs.
    if r['relation']=='same':
        return existing(r)
    body=[]
    dirs={'N':(0,-1),'S':(0,1),'W':(1,0),'E':(-1,0)}
    q=r['parts'][0]['primitives'][0]['p0']
    target=r['parts'][-1]['primitives'][-1]['p1']
    dx,dy=dirs[r['source_side']]
    f=dx*(target[0]-q[0])+dy*(target[1]-q[1])
    t=dx*(target[1]-q[1])-dy*(target[0]-q[0])
    def straight(a):
        nonlocal q
        if a>1e-8:
            nq=[q[0]+a*dx,q[1]+a*dy]
            body.append(line(q,nq))
            q=nq
    def turn(angle):
        nonlocal dx,dy,q
        sign=1 if angle>0 else -1
        cx,cy=q[0]-sign*15*dy,q[1]+sign*15*dx
        start=atan2(q[1]-cy,q[0]-cx)
        dx,dy=dx*cos(angle)-dy*sin(angle),dx*sin(angle)+dy*cos(angle)
        nq=[cx+sign*15*dy,cy-sign*15*dx]
        body.append(dict(kind='arc',p0=q,p1=nq,center=[cx,cy],radius=15.,start_angle=start,sweep=angle,layer=0))
        q=nq
    sig=1 if t>0 else -1
    if r['relation']=='adjacent':
        assert min(f,abs(t))>15
        straight(f-15)
        turn(sig*pi/2)
        straight(abs(t)-15)
    elif abs(t)<1.e-7:
        straight(f)
    else:
        theta=acos(1-min(abs(t)/30,1))
        span=f-30*sin(theta)
        straight(8+(span-16)*shift)
        turn(sig*theta)
        straight(abs(t)-30)
        turn(-sig*theta)
        straight(8+(span-16)*(1-shift))
    assert dist(q,target)<1e-7
    return body

def point(p,u):
    a,b=p['p0'],p['p1']
    return [v+(w-v)*u/length(p) for v,w in zip(a,b)]

def split(ps,start,changes):
    parts=[]
    batch=[]
    z=start
    def flush():
        assert batch
        parts.append(dict(kind='flat',primitives=batch.copy(),z_mm=heights(z)))
        batch.clear()
    for k,p in enumerate(ps):
        prev=0.
        for seg,s,to in changes:
            if seg!=k:
                continue
            assert p['kind']=='line' and s>prev and 0<abs(to-z)<=9
            dz=heights(to)-heights(z)
            theta=acos(1-abs(dz)/30)
            w=30*sin(theta)
            assert s+w<length(p)
            a=point(p,s)
            b=point(p,s+w)
            batch.append(line(point(p,prev),a))
            flush()
            parts.append(dict(kind='transition',start=a,end=b,direction=[(y-x)/w for x,y in zip(a,b)],
                 z0=heights(z),z1=heights(to),dz_mm=dz,radius_mm=15.,footprint_mm=w,theta_rad=theta,length_mm=30*theta))
            z=to
            prev=s+w
        batch.append(p if prev==0 else line(point(p,prev),p['p1']))
    flush()
    assert z==start and len(parts)==1+2*len(changes)
    return parts

