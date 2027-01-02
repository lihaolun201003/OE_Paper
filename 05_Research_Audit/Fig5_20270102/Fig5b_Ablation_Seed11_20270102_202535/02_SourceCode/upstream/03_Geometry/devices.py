"""Compose rotated, translated isolated devices with freshly solved leads.
All lengths in mm. No reflection, time reversal, net ID, old pose, or board coordinates."""
import cmath,math,random
from wg import require
import model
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

def place(identifier,start,d,z=0.):
    dev=model.local()[identifier]
    def transform(q):
        a=start+d*complex(*q[:2])
        return [a.real,a.imag,q[2]+z]
    ps=[]
    for orig in dev['pieces']:
        pw=orig.copy()
        for k in ('start','end','center'):
            if k in pw:pw[k]=transform(pw[k])
        ps.append(pw)
    return dict(kind=dev['kind'],device_id=identifier,pieces=ps)
def part_at(obj,z):
    return place(obj['id'],complex(*obj['p0']),complex(*obj['heading']),z)
def single_ok(theta):
    return ((round(15*abs(theta),9),round(1/15,12)),) in model.db()[1]
def candidates(r,kind,count):
    """For two turns solve the middle and residual straight lengths analytically."""
    orig,D,V=pose(r);s=1 if V.imag>0 else -1
    if abs(V.imag)<1.e-7:return []
    rel=r['relation'];half=math.pi/2
    dest=s*{'opposite':0.,'same':math.pi,'adjacent':half}[rel]
    options=[];rng=random.Random(7937*r['route_id']+(33 if kind=='skew_turn'else 91))
    bank=[(i,t) for i,t in model.local().items() if t['kind']==kind]
    rng.shuffle(bank)
    for sweep in range(3):
        for ident,t in bank:
            phi=t['turn'];dz=t['dz']
            if abs(phi)>half+1.e-7:continue
            if rel=='same' and abs(phi-s*half)>1e-8:continue
            if rel=='adjacent' and s*phi<=0:continue
            if rel=='opposite' and s*phi<0:locs=(1,)
            elif rel=='opposite':locs=(0,)
            else:locs=(0,1)
            shift=complex(*t['pieces'][-1]['end'][:2])
            if rel=='adjacent' and abs(phi-dest)<1.e-8:
                a=V.real-shift.real;b=s*(V.imag-shift.imag)
                if min(a,b)>.2 and sweep==0:
                    p=orig+a*D;q=p+shift*D
                    options.append([line(xy(orig),xy(p)),dict(kind='device',id=ident,p0=xy(p),heading=xy(D),dz=dz),line(xy(q),xy(orig+D*V))])
                continue
            if not single_ok(dest-phi):continue
            for pos in locs:
                theta=[phi,dest-phi] if not pos else [dest-phi,phi]
                if theta[0]*s<1e-5 or max(map(abs,theta))>half+1e-7:continue
                mid=cmath.exp(1j*theta[0])
                def displacement(k):
                    if pos==k:return shift
                    return arc(0j,1+0j,theta[k])[1]
                rest=V-displacement(0)-mid*displacement(1)
                if rel=='adjacent':
                    u=rest.real;v=rest.imag*s;sin=mid.imag*s;cos=mid.real
                    if min(sin,cos)<1e-6:continue
                    w=min((u-rng.uniform(.45,7.0))/cos,(v-rng.uniform(.45,7.0))/sin)
                    if sweep:w-=rng.uniform(0,8)
                    a=u-w*cos;b=v-w*sin
                else:
                    w=rest.imag/mid.imag
                    left=rest.real-w*mid.real
                    if rel=='same':
                        b=max(0,-left)+rng.uniform(.6,10);a=left+b
                    else:
                        a=left*rng.uniform(.12,.88);b=left-a
                if min(w,a,b)<.12:continue
                body=[];p=orig;d=D
                for k,l in enumerate([a,w]):
                    q=p+l*d;body.append(line(xy(p),xy(q)));p=q
                    if pos==k:
                        obj=dict(kind='device',id=ident,p0=xy(p),heading=xy(d),dz=dz)
                        body.append(obj);p+=shift*d;d*=cmath.exp(1j*phi)
                    else:
                        obj,p,d=arc(p,d,theta[k]);body.append(obj)
                require(abs(p+d*b-orig-D*V)<1.e-7,'spatial lead closure')
                body.append(line(xy(p),xy(orig+D*V)))
                options.append(body)
        if len(options)>=count:break
    # Prefer short projections for a given mechanism. The order never uses optical scores.
    def size(ps):
        return sum(math.dist(p['p0'],p['p1']) if p['kind']=='line' else 15*abs(p['sweep']) if p['kind']=='arc' else float(model.db()[0][p['id']]['length_mm']) for p in ps)
    return sorted(options,key=size)[:count]

def short_options(r,count):
    """Two tangent opposite planar arcs, with positive straight leads.
    For L routes an S-offset is placed before or after the quarter turn."""
    orig,D,V=pose(r);s=1 if V.imag>0 else -1
    rel=r['relation'];rng=random.Random(8737+r['route_id']);out=[]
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
