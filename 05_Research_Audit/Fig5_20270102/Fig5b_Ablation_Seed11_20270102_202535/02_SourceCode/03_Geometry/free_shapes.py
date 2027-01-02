"""Analytic shapes imported for unpriced local stress tests. See 00_Audit/window_sources.csv."""
from __future__ import annotations
from dataclasses import dataclass
from functools import lru_cache
import math,sys
from wg import require
from continuous import add,sub,dot,cross
R=15.
MIN_SLOPE=.0005
K=(0.,0.,1.)
HALF=math.pi*.5
g=sys.modules[__name__]


def scale(d,t):
    return d[0]*t,d[1]*t,d[2]*t


def unit(v):
    return scale(v,1/math.sqrt(dot(v,v)))


def tangent(d,e,a):
    return add(scale(d,math.cos(a)),math.sin(a),e)


def arc_data(p, ti, to, radius, tag):
    # ti and to are unit tangent vectors. The center lies in their plane.
    x=dot(ti,to)
    angle=math.atan2(math.sqrt(dot(cross(ti,to),cross(ti,to))), x)
    q=add(p,radius*math.tan(angle/2),add(ti,1,to))
    center=add(p,radius,unit(add(to,-x,ti)))
    return dict(kind=tag,start=p,end=q,center=center,radius_mm=radius,sweep_rad=angle)


def length(part):
    if 'primitives' in part:
        return sum(abs(p['radius']*p['sweep']) if 'radius' in p else math.dist(p['p0'],p['p1']) for p in part['primitives'])
    if 'sweep_rad' in part:
        return part['radius_mm']*part['sweep_rad']
    if 'length_mm' in part:
        return part['length_mm']
    return math.dist(part['start'],part['end'])


@lru_cache(None)
def skew_params(sweep_deg,delta_um,radius):
    phi=math.radians(sweep_deg)
    H=abs(delta_um)/1000
    # m = sqrt(1-s^2) * turn bisector + s * K.
    # alpha is the central angle of either tilted arc, and
    # delta_z = 2 * radius * s * tan(alpha/2) is monotone in s.
    c=math.cos(phi/2)
    lo,hi=0.,.5
    for _ in range(54):
        s=(lo+hi)*.5
        alpha=math.acos(c*math.sqrt(1-s*s))
        if 2*radius*s*math.tan(alpha/2)<H:
            lo=s
        else:
            hi=s
    # Equivalent setback radius expresses the XY chord displacement,
    # not the projected instantaneous radius of the tilted arcs.
    radius_xy=radius*math.tan(alpha/2)*(1+math.sqrt(1-s*s)/c)/math.tan(phi/2)
    return radius_xy,math.copysign(s,delta_um)


def endpoints(p):
    return (*p['primitives'][0]['p0'],p['z_mm']),(*p['primitives'][-1]['p1'],p['z_mm'])


@dataclass(slots=True)
class Window:
    rid:int
    lo:int
    turn:int
    hi:int
    start:tuple
    end:tuple
    corner:tuple
    d:tuple
    e:tuple
    left:float
    right:float
    old_length:float
    turn_deg:float
    setback_factor:float
    sideways:tuple

    @classmethod
    def from_parts(cls,r,lo,i,hi):
        ps=r['parts']
        a,p,b=ps[i]['primitives']
        d=unit((*sub2(a['p1'],a['p0']),0.))
        e=unit((*sub2(b['p1'],b['p0']),0.))
        theta=abs(p['sweep'])
        require(0<theta<=HALF+1.e-9 and abs(dot(d,e)-math.cos(theta))<1e-8,'turn')
        if abs(theta-HALF)<1.e-10:
            angle,factor,j=90,1.,e
        else:
            angle,factor=math.degrees(theta),math.tan(theta/2)
            j=unit(add(e,-dot(d,e),d))
        corner=add((*p['p0'],0.),R*factor,d)
        u=(*ps[lo]['start'],ps[lo]['z0']) if lo<i else endpoints(ps[i])[0]
        v=(*ps[hi]['end'],ps[hi]['z1']) if hi>i else endpoints(ps[i])[1]
        left=dot(sub(corner,u),d)
        right=dot(sub(v,corner),e)
        return cls(r['route_id'],lo,i,hi,u,v,corner,d,e,left,right,sum(length(x) for x in ps[lo:hi+1]),angle,factor,j)

    def make(self,alpha_deg,sweep_deg,radius=R):
        d,e=self.d,self.e
        dz=round(1000*(self.end[2]-self.start[2]))
        reff,s=skew_params(sweep_deg,dz,radius)
        setback=reff*self.setback_factor
        if setback>min(self.left,self.right)-.025 or reff<R-1e-10:
            return None
        alpha=math.radians(alpha_deg)
        beta=math.radians(alpha_deg+sweep_deg)
        p=add(self.start,self.left-setback,d)
        out=[dict(kind='line3',start=self.start,end=p)]
        v=tangent(d,self.sideways,alpha)
        w=tangent(d,self.sideways,beta)
        m=add(scale(tangent(d,self.sideways,(alpha+beta)/2),math.sqrt(1-s*s)),s,K)
        if alpha_deg>0:
            out.append(arc_data(p,d,v,reff,'planar_arc'))
        out.append(arc_data(out[-1]['end'],v,m,radius,'inclined_arc'))
        out.append(arc_data(out[-1]['end'],m,w,radius,'inclined_arc'))
        if alpha_deg+sweep_deg<self.turn_deg-1e-8:
            out.append(arc_data(out[-1]['end'],w,e,reff,'planar_arc'))
        out.append(dict(kind='line3',start=out[-1]['end'],end=self.end))
        require(math.dist(out[-1]['start'], add(self.end,setback-self.right,e))<1e-7,'biarc closure')
        return out


def sub2(a,b):
    return a[0]-b[0],a[1]-b[1]



def vertical_profile(D,H,z1,z2):
    # z_i is excess over the height of the R15 entry into the central slope.
    tail=H-z1-z2
    if tail<=0:return
    lo=0.;hi=.2
    for _ in range(44):
        m=(lo+hi)*.5
        c=1/math.sqrt(1+m*m);s=m*c
        a,b=c-z1/30,c-z2/30
        run1=R*(2*math.sqrt(1-a*a)-s)
        run2=R*(2*math.sqrt(1-b*b)-s)
        height=30*(1-c)+m*(D-run1-run2)
        if height<tail:lo=m
        else:hi=m
    inner=m*(D-run1-run2)
    if m<MIN_SLOPE or abs(height-tail)>1e-9 or inner+1e-10<max(.05,.25*H):return
    return c,s,math.acos(a),math.acos(b),run1,run2,inner


class Bridge:
    def __init__(self,r,i,j):
        ps=r['parts']
        first,last=ps[i],ps[j]
        self.rid,self.i,self.j=r['route_id'],i,j
        self.a=(*first['start'],first['z0'])
        self.b=(*last['end'],last['z1'])
        self.d=unit((*first['direction'],0.))
        self.e=unit((*last['direction'],0.))
        self.sign=1 if self.b[2]>self.a[2] else -1
        self.H=abs(self.b[2]-self.a[2])
        self.H1=abs(first['z1']-first['z0'])
        self.H2=abs(last['z1']-last['z0'])
        self.length=sum(map(g.length,ps[i:j+1]))
        self.turn=2*(math.acos(1-self.H1/30)+math.acos(1-self.H2/30))
        self.steps=[]
        self.lines=[math.dist(first['start'],first['end'])]
        self.turns=[]
        for f in ps[i+1:j]:
            for x in f['primitives']:
                if x['kind']=='line':
                    self.lines[-1]+=math.dist(x['p0'],x['p1'])
                else:
                    sweep=x['sweep']
                    sig=1 if sweep>0 else -1
                    t=x['start_angle']+sweep
                    end=(-sig*math.sin(t),sig*math.cos(t),0.)
                    q=math.tan(abs(sweep)/2)
                    self.turns.append((end,q,x['radius']))
                    self.lines.append(0.)
                    self.turn+=abs(sweep)
        self.lines[-1]+=math.dist(last['start'],last['end'])
        self.D=sum(self.lines)+2*sum(q*r for e,q,r in self.turns)
        self.via=sum(self.lines[1:-1]) if self.turns else 0.
        self.span=sum(g.length(x) for x in ps[i+1:j])

    def make(self,z1,z2,rxy=None,params=None):
        if params is None:params=vertical_profile(self.D,self.H,z1,z2)
        if not params:return
        c,s,A,B,run1,run2,inner=params
        def tangent(v,c,s):return add(scale(v,c),self.sign*s,g.K)
        lengths=self.lines[:]
        lengths[0]-=run1
        lengths[-1]-=run2
        if rxy is not None:
            if len(self.turns)!=1:return
            e,q,old=self.turns[0]
            lengths[0]-=q*(rxy-old)
            lengths[-1]-=q*(rxy-old)
        if min(lengths)<-1e-7 or min(lengths[0],lengths[-1])<.025:return
        if len(lengths)>2 and any(1e-7<k<.01 for k in lengths[1:-1]):return
        out=[]
        def pos():return out[-1]['end'] if out else self.a
        def arc(t0,t1,r=R,tag='vertical_arc'):
            out.append(arc_data(pos(),t0,t1,r,tag))
        t=tangent(self.d,c,s)
        if z1>0:
            peak=tangent(self.d,math.cos(A),math.sin(A))
            arc(self.d,peak);arc(peak,t)
        else:arc(self.d,t)
        for k,L in enumerate(lengths):
            if L>1e-7:out.append(dict(kind='line3',start=pos(),end=add(pos(),L/c,t)))
            if k<len(self.turns):
                e,q,rr=self.turns[k]
                u=tangent(e,c,s)
                gamma=math.atan2(math.hypot(*cross(t,u)),dot(t,u))
                radius=(rxy or rr)*q/(c*math.tan(gamma/2))
                if radius<15-1e-8:return
                arc(t,u,max(15.,radius),'tilted_arc');t=u
        if z2>0:
            peak=tangent(self.e,math.cos(B),math.sin(B))
            arc(t,peak);arc(peak,self.e)
        else:arc(t,self.e)
        if math.dist(pos(),self.b)>1e-7:return
        length=sum(map(g.length,out))
        turn=sum(x.get('sweep_rad',0.) for x in out)
        if length>self.length+1e-9 or turn>self.turn+1e-10:return
        return dict(route_id=self.rid,first=self.i,last=self.j,original_span_mm=self.span,
                    corner_count=len(self.turns),old_height_1=self.H1,old_height_2=self.H2,
                    height_mm=self.H,bridge_height_mm=inner,bridge_slope=s/c,
                    peaks=int(z1>0)+int(z2>0),cap_excess_mm=[z1,z2],setback_radius_mm=rxy,
                    length_saved_mm=self.length-length,turn_saved_rad=self.turn-turn,pieces=out)



def shape(w,h1,h2,r):
    if len(w.turns)!=1:return
    end,q,orig=w.turns[0]
    a,b=w.lines[0]+orig*q,w.lines[1]+orig*q
    lo=0.;hi=.2/max(1,r)
    for k in range(36):
        m=(lo+hi)/2
        n=r*m
        c=1/math.sqrt(1+m*m);d=1/math.sqrt(1+n*n)
        x,y=c-h1/30,d-h2/30
        u=R*(2*math.sqrt(1-x*x)-m*c)
        v=R*(2*math.sqrt(1-y*y)-n*d)
        span=m*(a-u)+n*(b-v)
        actual=span+R*(2-c-d)+h1+h2
        if actual<w.H:lo=m
        else:hi=m
    if abs(actual-w.H)>1.e-8 or min(m,n)<MIN_SLOPE or span<max(.05,w.H/4):return
    if min(a-u,b-v)<=0:return
    ti=add(scale(w.d,c),m*c*w.sign,g.K)
    to=add(scale(w.e,d),n*d*w.sign,g.K)
    gamma=math.atan2(math.hypot(*cross(ti,to)),dot(ti,to))
    return a-u,b-v,u,v,m,n,ti,to,c,d,math.acos(x),math.acos(y),gamma,span


def make(w,a,b,ratio,radius,params=None):
    p=params or shape(w,a,b,ratio)
    if not p:return
    L,U,u,v,m,n,ti,to,c,d,A,B,gamma,span=p
    end,q,original=w.turns[0]
    tan=math.tan(gamma/2)
    rr=max(15.,(radius or original)*q/tan/max(c,d))
    lam=rr*tan
    s=L/c-lam;t=U/d-lam
    if min(s*c,t*d)<.025:return
    seq=[]
    def pos():return seq[-1]['end'] if seq else w.a
    def arc(v,z,r=R,kind='vertical_arc'):seq.append(arc_data(pos(),v,z,r,kind))
    def line(v,L):seq.append(dict(kind='line3',start=pos(),end=add(pos(),L,v)))
    if a:
        peak=add(scale(w.d,math.cos(A)),w.sign*math.sin(A),g.K)
        arc(w.d,peak);arc(peak,ti)
    else:arc(w.d,ti)
    line(ti,s);arc(ti,to,rr,'tilted_arc');line(to,t)
    if b:
        peak=add(scale(w.e,math.cos(B)),w.sign*math.sin(B),g.K)
        arc(to,peak);arc(peak,w.e)
    else:arc(to,w.e)
    length=sum(map(g.length,seq))
    turn=sum(x.get('sweep_rad',0) for x in seq)
    if math.dist(pos(),w.b)>1e-7 or length>w.length+1e-9 or turn>w.turn+1e-10:return
    return dict(route_id=w.rid,first=w.i,last=w.j,original_span_mm=w.span,corner_count=1,
                old_height_1=w.H1,old_height_2=w.H2,height_mm=w.H,bridge_height_mm=span,
                bridge_slope=min(m,n),incoming_slope=m,outgoing_slope=n,ratio=ratio,
                peaks=int(a>0)+int(b>0),cap_excess_mm=[a,b],setback_radius_mm=radius,
                length_saved_mm=w.length-length,turn_saved_rad=w.turn-turn,pieces=seq)

