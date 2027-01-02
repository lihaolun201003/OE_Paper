"""R15 L/Q construction in the port frame. Adapted from fanout1024/layer2d.py.
No previous layout, manual lead, assignment, route length or loss enters this module.
"""
import math,random
from devices import pose,xy,arc
from primitives import line,simple
from tangents import tangent
import netlist
from functools import lru_cache
from wg import require

LEAD=.25+math.sqrt(.45*(60-.45))
def conventional(r,n):
    origin,D,V=pose(r);f=V.real;u=abs(V.imag);sign=math.copysign(1,V.imag)
    def orth(ls,qs):
        p=origin;d=D;ps=[]
        for j,l in enumerate(ls):
            if l<.01:return None
            q=p+l*d;ps.append(line(xy(p),xy(q)));p=q
            if j<len(qs):
                z,p,d=arc(p,d,sign*qs[j]*math.pi/2);ps.append(z)
        require(abs(p-origin-D*V)<1.e-7,'closure')
        if any(min(t['p0'])<0.-1.e-8 or max(t['p0'])>150.+1.e-8 for t in ps):return None
        return ps
    rng=random.Random(11*1000003+8977*r['route_id'])
    if r['relation']=='same':
        for j in range(n):
            h=LEAD if j==0 else LEAD+rng.uniform(.01,9 if j%2 else 48)
            yield tangent(r,h,h)
    elif r['relation']=='adjacent':
        yield simple(r)
        for j in range(n-1):
            if min(f,u)>45.1 and (j%3==0 or (u>=119.9 and f>=119.9)):
                a=rng.uniform(.03,f-45.03);b=rng.uniform(.03,u-45.03)
                ps=orth([a,b,f-45-a,u-45-b],[1,-1,1])
            elif u>45.1 and f<119.9 and (j%2 or f<=45.1 or u>=119.9):
                b=rng.uniform(.03,u-45.03);v=rng.uniform(.03,120-f-.03)
                ps=orth([f+15+v,b,v,u-45-b],[1,1,-1])
            elif f>45.1 and u<119.9:
                a=rng.uniform(.03,f-45.03);v=rng.uniform(.03,120-u-.03)
                ps=orth([a,v,f-45-a,u+15+v],[-1,1,1])
            else:continue
            if ps:yield ps
    elif u==0:yield simple(r)
    elif u>30:
        for j in range(n):
            a=rng.uniform(6,f-36)
            yield orth([a,u-30,f-30-a],[1,-1])
    else:
        # A sub-diameter offset cannot be closed with one orthogonal Z.
        # Two opposite Z blocks, each with a positive straight between turns.
        m=0
        for j in range(n*10):
            a,b=sorted([rng.uniform(6,f-66),rng.uniform(6,f-66)])
            h=rng.uniform(.09,5 if j%3 else 36)
            ps=orth([a,h+u,b-a,h,f-60-b],[1,-1,-1,1]) if j%2 else orth([a,h,b-a,h+u,f-60-b],[-1,1,1,-1])
            if ps:yield ps;m+=1
            if m==n:break
