"""Compose rotated, translated isolated devices with freshly solved leads.
All lengths in mm. No reflection, time reversal, net ID, old pose, or board coordinates."""
import cmath,math,random
from wg import require
from primitives import line
from tangents import INWARD
from netlist import ports

def xy(z): return [z.real,z.imag]
def pose(r):
    a,b=map(lambda v:complex(*v),ports(r))
    D=complex(*INWARD[r['source_side']]);V=(b-a)/D
    return a,D,V
def arc(p,d,angle,R=15.):
    s=math.copysign(1,angle);z=cmath.exp(1j*angle)
    c=p+s*R*d*1j;q=c-s*R*d*1j*z
    return dict(kind='arc',p0=xy(p),p1=xy(q),center=xy(c),radius=R,start_angle=cmath.phase(p-c),sweep=angle,layer=0),q,z*d

def part_at(obj,z):
    # An independent copy with absolute Z on the physical height grid.
    out=[]
    for piece in obj["pieces"]:
        q=dict(piece)
        for k in ("start","end","center"):
            if k in q:q[k]=[*q[k][:2],round(q[k][2]+z,12)]
        out.append(q)
    return dict(kind="skew_turn",pieces=out)

def short_options(r,count):
    """Two tangent opposite planar arcs, with positive straight leads.
    For L routes an S-offset is placed before or after the quarter turn."""
    orig,D,V=pose(r);s=1 if V.imag>0 else -1
    rel=r['relation'];rng=random.Random(11*1000003+8737+r['route_id']);out=[]
    if rel=='opposite' and .00001<abs(V.imag)<30:
        a=math.acos(1-abs(V.imag)/30);w=30*math.sin(a)
        for j in range(count):
            lead=6+(V.real-w-12)*((j+.5)/count)
            p=orig+D*lead;parts=[line(xy(orig),xy(p))]
            e,p,d=arc(p,D,s*a);parts.append(e)
            e,p,d=arc(p,d,-s*a);parts.append(e)
            parts.append(line(xy(p),xy(orig+V*D)));out.append(parts)
        return out
    if rel=='opposite':
        # Two cancelling or co-directed S displacements separated by a true straight.
        offsets={0.:[8.75,-8.75],35.:[8.75,26.25],43.75:[17.5,26.25],52.5:[26.25,26.25]}
        if abs(V.imag) not in offsets:return []
        for j in range(count):
            side=s*(-1 if V.imag==0 and j%2 else 1)
            values=offsets[abs(V.imag)][::1 if j%3 else -1]
            x0=rng.uniform(7,55);x1=rng.uniform(7,45)
            theta=[math.copysign(math.acos(1-abs(dy)/30),dy)*side for dy in values]
            free=V.real-sum(30*math.sin(abs(v)) for v in theta)-x0-x1
            if free<.5:continue
            p=orig;ps=[];d=D
            for a,h in zip(theta,[x0,free]):
                q=p+d*h;ps.append(line(xy(p),xy(q)));p=q
                for alpha in [a,-a]:
                    f,p,d=arc(p,d,alpha);ps.append(f)
            require(abs(p+x1*d-orig-D*V)<1.e-7,'S closure');ps.append(line(xy(p),xy(orig+D*V)));out.append(ps)
        return out
    if rel!='adjacent':return []
    for j in range(count*3):
        dy=[8.75,15.,17.5,26.25][(j//4)%4]*(1 if j%2==0 else -1)
        a=math.acos(1-abs(dy)/30);w=30*math.sin(a);alpha=math.copysign(a,dy)*s
        if j%4<2:
            rem=V.real-15-w;tail=abs(V.imag)-15-dy
            if min(rem,tail)<3:continue
            h=rng.uniform(.75,rem-.75)
            moves=[h, [alpha,-alpha],rem-h,[s*math.pi/2],tail]
        else:
            rem=abs(V.imag)-15-w;head=V.real-15+dy
            if min(rem,head)<3:continue
            h=rng.uniform(.75,rem-.75)
            moves=[head,[s*math.pi/2],h,[alpha,-alpha],rem-h]
        p,d=orig,D;ps=[]
        for seq in moves:
            if isinstance(seq,list):
                for angle in seq:
                    obj,p,d=arc(p,d,angle);ps.append(obj)
            else:
                q=p+seq*d;ps.append(line(xy(p),xy(q)));p=q
        require(abs(p-orig-D*V)<1.e-7,'short S endpoint')
        if any(min(*p['p0'],*p['p1'])<-1e-8 or max(*p['p0'],*p['p1'])>150+1e-8 for p in ps):continue
        out.append(ps)
        if len(out)==count:break
    return out
