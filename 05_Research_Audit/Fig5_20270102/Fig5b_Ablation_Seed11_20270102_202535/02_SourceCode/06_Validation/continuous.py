"""Pure continuous-curve predicates from the P0 audit snapshots. See 00_Audit/import_kernels.py."""
from __future__ import annotations
import math, re, sys
from collections import Counter
from fractions import Fraction
from dataclasses import dataclass
import numpy as np
import shapely
GUARD=1e-9
MAX_NODES=4096
HALF=math.pi/2
K = (0.,0.,1.)
LEVELS = {(50*k-325)/1000 for k in range(20)}
g=sys.modules[__name__]
def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def height(z):
    # Exact nominal Z separation in units of 0.5 um. Half-arc midpoints
    # of transitions between integral-um levels are also exact on this grid.
    um = round(1000*z)
    require(z == um/1000 and abs(z) <= 1, f'non-grid height {z}')
    return 2*um


def sub(p, q):
    return p[0]-q[0], p[1]-q[1], p[2]-q[2]


def dot(p, q):
    return p[0]*q[0] + p[1]*q[1] + p[2]*q[2]


def cross(p, q):
    return (p[1]*q[2]-p[2]*q[1], p[2]*q[0]-p[0]*q[2], p[0]*q[1]-p[1]*q[0])


def add(p, t, d):
    return p[0]+t*d[0], p[1]+t*d[1], p[2]+t*d[2]


@dataclass(slots=True)
class Span:
    p: tuple
    q: tuple
    center: tuple | None = None
    radius: float = 0.
    angle: float = 0.

    def sag(self):
        # Hausdorff error to the closed chord for an arc shorter than pi.
        return 2*self.radius*math.sin(self.angle/4)**2

    def split(self):
        m = add(self.p, .5, sub(self.q, self.p))
        m = add(self.center, 1/math.cos(self.angle/2), sub(m, self.center))
        return (Span(self.p, m, self.center, self.radius, self.angle/2),
                Span(m, self.q, self.center, self.radius, self.angle/2))

    def on_curve(self, p):
        if self.center is None:
            return p
        return add(self.center, self.radius/math.dist(p, self.center), sub(p, self.center))


@dataclass(slots=True)
class Piece:
    tag: tuple  # route, part, primitive (or transition half), kind
    arc: Span
    lo: int
    hi: int


def pieces(routes):
    for route in routes:
        rid = route['route_id']
        require(route['parts'], f'empty route {rid}')
        for i, p in enumerate(route['parts']):
            if p['kind'] == 'flat':
                z = p['z_mm']
                h = height(z)
                require(p['primitives'], f'empty flat {rid} {i}')
                for j, prim in enumerate(p['primitives']):
                    tag = (rid, i, j, prim['kind'])
                    a, b = (*prim['p0'], z), (*prim['p1'], z)
                    if prim['kind'] == 'line':
                        yield Piece(tag, Span(a, b), h, h)
                        continue
                    require(prim['kind'] == 'arc', tag)
                    c = (*prim['center'], z)
                    r, start, sweep = prim['radius'], prim['start_angle'], prim['sweep']
                    require(0 < r <= 1000 and abs(start) < 100 and 0 < abs(sweep) <= 2*math.pi, tag)
                    n = math.ceil(abs(sweep)/(math.pi/16))
                    vertices = [(c[0]+r*math.cos(t), c[1]+r*math.sin(t), z)
                                for t in (start+sweep*k/n for k in range(n+1))]
                    require(math.dist(a, vertices[0]) <= 1e-7 and
                            math.dist(b, vertices[-1]) <= 1e-7, f'arc endpoints {tag}')
                    for u, v in zip(vertices, vertices[1:]):
                        yield Piece(tag, Span(u, v, c, r, abs(sweep)/n), h, h)
            else:
                require(p['kind'] == 'transition', (rid, i))
                z0, z1, r = p['z0'], p['z1'], p['radius_mm']
                h0, h1 = height(z0), height(z1)
                hm = (h0+h1)//2
                d = (*p['direction'], 0.)
                require(h0 != h1 and r == 15 and abs(math.hypot(*d)-1) < 1e-13,
                        f'invalid transition {rid} {i}')
                sign = 1 if h1 > h0 else -1
                theta = math.acos(1-abs(z1-z0)/(2*r))
                length = r*math.sin(theta)
                a = (*p['start'], z0)
                m = (*add(a, length, d)[:2], hm/2000)
                b = (*add(a, 2*length, d)[:2], z1)
                require(math.dist(b[:2], p['end']) <= 1e-7, f'transition end {rid} {i}')
                for half, (u, v, c, za, zb) in enumerate((
                        (a, m, (*a[:2], z0+sign*r), h0, hm),
                        (m, b, (*b[:2], z1-sign*r), hm, h1))):
                    yield Piece((rid, i, half, 'transition'),
                                Span(u, v, c, r, theta), min(za, zb), max(za, zb))


def closest_chords(a, b):
    """Candidate closest points, only used to choose an axis and witnesses.

    A near-parallel approximation can cost subdivisions but cannot let a pair
    pass. The lower bound is recomputed by projecting ALL four endpoints.
    """
    u, v, w = sub(a.q, a.p), sub(b.q, b.p), sub(b.p, a.p)
    uu, vv = dot(u, u), dot(v, v)

    def project(p, o, d, n):
        return add(o, max(0., min(1., dot(sub(p, o), d)/n)), d) if n else o

    pairs = [(p, project(p, b.p, v, vv)) for p in (a.p, a.q)]
    pairs.extend((project(q, a.p, u, uu), q) for q in (b.p, b.q))
    normal = cross(u, v)
    nn = dot(normal, normal)
    if nn:
        t = dot(cross(w, v), normal)/nn
        s = dot(cross(w, u), normal)/nn
        if 0 <= t <= 1 and 0 <= s <= 1:
            pairs.append((add(a.p, t, u), add(b.p, s, v)))
    return min(pairs, key=lambda pq: math.dist(*pq))


def exact_box_pass(a, b, limit):
    # Near equality for straight segments. An exact rational AABB bound
    # suffices, including endpoints of axis-aligned 0.08 mm parallel tracks.
    sq = 0
    for coords in zip(a.p, a.q, b.p, b.q):
        p, q, u, v = (Fraction(str(x)) for x in coords)
        sq += max(0, min(p, q)-max(u, v), min(u, v)-max(p, q))**2
    return sq >= Fraction(str(limit))**2


def compare(a, b, limit, counts):
    stack = [(a, b)]
    nodes = 0
    ambiguous = None
    original = a, b
    while stack:
        a, b = stack.pop()
        nodes += 1
        counts['chord_tests'] += 1
        sa, sb = a.sag(), b.sag()
        p, q = closest_chords(a, b)
        d = math.dist(p, q)
        lower = 0.
        if d:
            n = sub(q, p)
            gap = (min(dot(sub(b.p, a.p), n), dot(sub(b.q, a.p), n))
                   - max(0., dot(sub(a.q, a.p), n)))/d
            lower = max(0., gap - sa - sb - GUARD)
            if lower >= limit:
                continue
        if sa == sb == 0. and d >= limit-GUARD and exact_box_pass(a, b, limit):
            counts['rational_box_passes'] += 1
            continue
        # The original early return on an ambiguous subdivision could conceal
        # a strict witness in its sibling, especially near a ramp endpoint.
        if d+sa+sb+GUARD >= limit and max(sa, sb) > 1e-11 and nodes < MAX_NODES:
            if sa >= sb:
                stack.extend((x, b) for x in a.split())
            else:
                stack.extend((a, x) for x in b.split())
            counts['subdivisions'] += 1
            continue
        x, y = a.on_curve(p), b.on_curve(q)
        upper = math.dist(x, y)+GUARD
        issue = dict(status='violation' if upper < limit else 'unresolved',
                    required_mm=limit, local_lower_mm=lower, witness_upper_mm=upper,
                    xyz_a_mm=x, xyz_b_mm=y, sagitta_a_mm=sa, sagitta_b_mm=sb,
                    node_limit_reached=nodes >= MAX_NODES)
        if upper < limit:
            return issue
        ambiguous = issue
    if ambiguous:
        from grazing import grazing_witness, ramp_line_bound
        if ramp_line_bound(*original, limit):
            counts['analytic_ramp_passes']+=1
            return None
        witness=grazing_witness(*original, limit)
        if witness:
            counts['analytic_ramp_witnesses']+=1
            return witness
    return ambiguous

def scale(d,t):
    return d[0]*t,d[1]*t,d[2]*t


def unit(v):
    return scale(v,1/math.sqrt(dot(v,v)))

def endpoints(p):
    return (*p['primitives'][0]['p0'],p['z_mm']),(*p['primitives'][-1]['p1'],p['z_mm'])

def sub2(a,b):
    return a[0]-b[0],a[1]-b[1]

def spatial_pieces(prims,tag):
    for j,x in enumerate(prims):
        p,q=tuple(x['start']),tuple(x['end'])
        # Every inclined arc moves monotonically in Z, between exact
        # grid (or half-grid) endpoint heights. Subdivisions inherit bounds.
        hp,hq=round(2000*p[2]),round(2000*q[2])
        require(abs(2000*p[2]-hp)<1e-6 and abs(2000*q[2]-hq)<1e-6,'height')
        t=(*tag,j,x['kind'])
        if x['kind']=='line3':
            yield Piece(t,Span(p,q),min(hp,hq),max(hp,hq));continue
        s=Span(p,q,tuple(x['center']),x['radius_mm'],x['sweep_rad'])
        stack=[s]
        while stack:
            a=stack.pop()
            if a.angle>math.pi/15:
                stack.extend(reversed(a.split()))
            else:yield Piece(t,a,min(hp,hq),max(hp,hq))


def bounds(part):
    a,b=part.arc.p,part.arc.q
    pad=part.arc.sag()+GUARD
    return min(a[0],b[0])-pad,min(a[1],b[1])-pad,max(a[0],b[0])+pad,max(a[1],b[1])+pad


class Index:
    def __init__(self,parts):
        self.parts=list(parts)
        self.rid=np.array([p.tag[0] for p in self.parts])
        self.lo=np.array([p.lo for p in self.parts])
        self.hi=np.array([p.hi for p in self.parts])
        self.box=np.array([bounds(p) for p in self.parts])
        self.tree=shapely.STRtree(shapely.box(*self.box.T))
        self.counts=Counter()

    def clashes(self,items,margin=.062):
        # Test stricter than .05 for every transition-inclusive pair.
        if not items:return False
        box=np.array([bounds(p) for p in items])+np.array([-.08,-.08,.08,.08])
        a,b=self.tree.query(shapely.box(*box.T))
        same_item=self.rid[b]==items[0].tag[0]
        lo=np.array([p.lo for p in items])[a]
        hi=np.array([p.hi for p in items])[a]
        both=(lo==hi)&(self.lo[b]==self.hi[b])
        close=np.maximum(lo-self.hi[b],self.lo[b]-hi)<np.where(both,100,round(margin*2000))
        for i,j in zip(a[close&~same_item].tolist(),b[close&~same_item].tolist()):
            x,y=items[i],self.parts[j]
            flat=x.lo==x.hi==y.lo==y.hi
            if compare(x.arc,y.arc,.08 if flat else margin,self.counts):
                return True
        return False

def spans(key,seq):
    rid,i,j=key
    for k,x in enumerate(seq):
        p,q=x['start'],x['end']
        arc=Span(p,q,tuple(x['center']),15.,x['sweep_rad']) if 'center' in x else Span(p,q)
        if abs(p[2]-q[2])<1e-10:
            lo=hi=round(2000*p[2])
        else:
            # Enclose off-grid incline endpoints outward in half-micron units.
            lo=math.floor(min(p[2],q[2])*2000)-1
            hi=math.ceil(max(p[2],q[2])*2000)+1
        yield Piece((rid,i,k,x['kind']),arc,lo,hi)

EPS=1e-7
IDENTITY=('route_id','plane','source_endpoint','target_endpoint','source_side','target_side',
          'source_row','target_row','relation','manual_group','start_z_mm','end_z_mm')


def expand_ordinary(route):
    """Each element is shorter than 90 degrees, so its minor arc is unique."""
    for k,x in enumerate(route['parts']):
        kind=x['kind']
        if kind=='skew_turn':
            seq=x['pieces']
            tags=[s['kind'] for s in seq]
            require(tags[0]==tags[-1]=='line3' and
                    tags[1:-1] in (['inclined_arc']*2,['planar_arc']+['inclined_arc']*2,
                    ['inclined_arc']*2+['planar_arc'],['planar_arc']+['inclined_arc']*2+['planar_arc']),'invalid skew turn')
            yield from spatial_pieces(seq,(route['route_id'],k))
        else:
            require(kind in ('flat','transition'),'unknown part')
            if kind=='transition':
                h=abs(x['z1']-x['z0'])
                require(x['z1'] in LEVELS and x['z0'] in LEVELS and h<=.45+EPS and
                        abs(x['length_mm']-30*math.acos(1-h/30))<EPS,'bad transition')
            else:
                require(x['z_mm'] in LEVELS,'bad height')
            for q in pieces([dict(route_id=route['route_id'],parts=[x])]):
                q.tag=(route['route_id'],k,*q.tag[2:])
                yield q


def validate_piece(x):
    a=x.arc
    if not a.center:
        tangent=unit(sub(a.q,a.p))
        require(abs(tangent[2])<EPS,'tilted straight')
        return tangent,tangent,math.dist(a.p,a.q)
    require(a.radius>=15 and 0<a.angle<=HALF+EPS,'bad arc')
    u,v=sub(a.p,a.center),sub(a.q,a.center)
    require(abs(math.sqrt(dot(u,u))-a.radius)<EPS and
            abs(math.sqrt(dot(v,v))-a.radius)<EPS,'noncircular arc')
    n=unit(cross(u,v))
    require(abs(math.atan2(dot(n,cross(u,v)),dot(u,v))-a.angle)<1e-9,'central angle')
    t0,t1=unit(cross(n,u)),unit(cross(n,v))
    # The tangent is the positive sine interpolation of t0 and t1 over a
    # minor arc. A sign change gives exactly one interior coordinate extremum.
    for j in range(3):
        if abs(t0[j])>1e-10 and abs(t1[j])>1e-10 and t0[j]*t1[j]<0:
            require(j!=2,'nonmonotone Z')
            theta=math.atan2(t0[j],u[j]/a.radius)%math.pi
            require(theta<=a.angle+EPS,'extremum')
            pos=a.center[j]+u[j]*math.cos(theta)+a.radius*t0[j]*math.sin(theta)
            require(-EPS<=pos<=150+EPS,'board extremum')
    if x.lo==x.hi:
        require(max(abs(t0[2]),abs(t1[2]))<EPS,'invalid planar arc')
    else:
        sign=1 if a.q[2]>a.p[2] else -1
        require(min(sign*t0[2],sign*t1[2])>=-EPS,'invalid vertical motion')
    if x.tag[-1]=='inclined_arc':
        require(abs(n[2])>.0001 and math.hypot(n[0],n[1])>.0001,'not an inclined plane')
    return t0,t1,a.radius*a.angle


def clearance(items):
    idx=Index(items)
    n=len(items)
    box=idx.box+np.array([-.08,-.08,.08,.08])
    a,b=idx.tree.query(shapely.box(*box.T))
    unique=a<b
    a,b=a[unique],b[unique]
    same=idx.rid[a]==idx.rid[b]
    # Consecutive primitives have a common tangent, and each has sweep < pi/2.
    # Their projections along that direction strictly increase except at the
    # meeting endpoint, hence they cannot intersect again.
    self_test=(b>a+1)&same
    flat=(idx.lo[a]==idx.hi[a])&(idx.lo[b]==idx.hi[b])&(idx.lo[a]==idx.lo[b])
    gap=np.maximum(idx.lo[a]-idx.hi[b],idx.lo[b]-idx.hi[a])
    check=(gap<100)&(~same|self_test)
    bad=[];stats=idx.counts
    stats.update(dict(xy_pairs=len(a),pieces=n))
    for i,j,one,plane in zip(a[check].tolist(),b[check].tolist(),same[check].tolist(),flat[check].tolist()):
        x,y=items[i],items[j]
        limit=.00001 if one else (.08 if plane else .05)
        # Self-test is for intersection, not separation along a connected curve.
        stats['self_tests' if one else 'coplanar_tests' if plane else 'spatial_tests']+=1
        problem=compare(x.arc,y.arc,limit,stats)
        if problem:bad.append(dict(a=x.tag,b=y.tag,**problem))
    return dict(pass_=not bad,counts=stats,violations=sum(x['status']=='violation' for x in bad),
                unresolved=sum(x['status']=='unresolved' for x in bad),examples=bad[:3])

def through_spans(rid,part,seq):
    """Independently decode monotone ramps with turns between vertical end arcs."""
    code={'vertical_arc':'v','line3':'l','tilted_arc':'t'}
    pattern=''.join(code[x['kind']] for x in seq)
    require(re.fullmatch(r'v{1,2}l(?:t{1,2}l)*v{1,2}',pattern),'through ramp sequence')
    a,b=seq[0]['start'],seq[-1]['end']
    dz=b[2]-a[2]
    require(0<abs(dz)<=.45+EPS,'through ramp height')
    middle=seq[pattern.rindex('l')]['end'][2]-seq[pattern.index('l')]['start'][2]
    require(abs(middle)>=max(.05,.25*abs(dz))-EPS,'through ramp central height')
    for k,x in enumerate(seq):
        tag=rid,part,k,x['kind']
        p,q=tuple(x['start']),tuple(x['end'])
        require((q[2]-p[2])*dz>0,'nonmonotone through ramp')
        if x['kind']=='line3':
            horizontal=math.dist(p[:2],q[:2])
            require(horizontal>0 and abs(q[2]-p[2])/horizontal>=.0005-EPS,'through ramp slope')
            segment=g.Span(p,q)
        else:
            c=tuple(x['center'])
            segment=g.Span(p,q,c,x['radius_mm'],x['sweep_rad'])
            n=g.unit(g.cross(g.sub(p,c),g.sub(q,c)))
            if x['kind']=='vertical_arc':
                require(segment.radius==15. and abs(n[2])<EPS,'through ramp vertical arc')
            else:
                require(abs(n[2])>1e-10 and math.hypot(*n[:2])>1e-10,'through ramp tilted arc')
            # Check the original circle, its extrema and Z monotonicity
            # before using bisected chords for the continuous clearance test.
            g.validate_piece(g.Piece(tag,segment,math.floor(2000*min(p[2],q[2])),
                                      math.ceil(2000*max(p[2],q[2]))))
        stack=[segment]
        while stack:
            s=stack.pop()
            if s.angle>math.pi/15:
                stack.extend(reversed(s.split()))
            else:
                lo=math.floor(2000*min(s.p[2],s.q[2]))
                hi=math.ceil(2000*max(s.p[2],s.q[2]))
                yield g.Piece(tag,s,lo,hi)


def expand(route):
    for i,x in enumerate(route['parts']):
        rid = route['route_id']
        if x['kind'] == 'through_ramp':
            yield from through_spans(rid,i,x['pieces'])
        elif x['kind'] == 'long_ramp':
            seq = x['pieces']
            pattern = ''.join(p['kind'][0] for p in seq)
            require(pattern in ('vlv','lvlv','vlvl','lvlvl'),'ramp sequence')
            u = pattern.index('v')
            a,b = seq[0]['start'],seq[-1]['end']
            d = g.unit((*g.sub2(b,a),0.))
            require(0 < abs(a[2]-b[2]) <= .45+EPS,'ramp height')
            for k,xp in enumerate(g.spans((rid,i,i),seq)):
                obj = seq[k]
                if k in (u,u+2):
                    require(obj['kind']=='vertical_arc' and obj['radius_mm']==15. and xp.arc.center,'ramp arcs')
                else:
                    require(obj['kind']=='line3' and xp.arc.center is None,'ramp lines')
                dv = xp.arc.q[2]-xp.arc.p[2]
                require(dv*(b[2]-a[2])>0 if u<=k<=u+2 else abs(dv)<1e-10,'monotonic ramp')
                delta = g.unit(g.sub(xp.arc.q,xp.arc.p))
                require(g.dot(delta,d)>0 and abs(g.dot(delta,g.cross(g.K,d)))<EPS,'ramp direction')
                if xp.arc.center:
                    v,w,_ = g.validate_piece(xp)
                    require(all(g.dot(z,d)>0 and abs(g.dot(z,g.cross(g.K,d)))<EPS for z in (v,w)),
                            'ramp arc plane')
                yield xp
        else:
            for xp in expand_ordinary(dict(route_id=rid,parts=[x])):
                xp.tag=(rid,i,*xp.tag[2:])
                yield xp


def profile(route,spans,ref):
    rid = route['route_id']
    require(all(route[k]==ref[k] for k in g.IDENTITY),'net identity')
    start,end = ref['parts'][0],ref['parts'][-1]
    prev = g.endpoints(start)[0]
    tangent = g.unit(g.sub((*start['primitives'][0]['p1'],start['z_mm']),prev))
    steps = []
    length=height=turn=gap=dt=0.
    levels=set()
    moving=False
    for x in spans:
        a=x.arc
        require(all(-EPS<=p[0]<=150+EPS and -EPS<=p[1]<=150+EPS and -.35-EPS<=p[2]<=.65+EPS
                    for p in (a.p,a.q)),'outside board')
        if a.center is None and x.lo!=x.hi:
            require(route['parts'][x.tag[1]]['kind'] in ('long_ramp','through_ramp'),'unclassified incline')
            v=w=g.unit(g.sub(a.q,a.p))
            ds=math.dist(a.p,a.q)
        else:
            v,w,ds=g.validate_piece(x)
        gap=max(gap,math.dist(prev,a.p))
        dt=max(dt,math.dist(tangent,v))
        prev,tangent=a.q,w
        length+=ds
        turn+=a.angle
        if x.lo==x.hi:
            require(x.lo/2000 in g.LEVELS and abs(a.p[2]-x.lo/2000)<EPS,'invalid level')
            levels.add(x.lo)
            moving=False
        else:
            dz=a.q[2]-a.p[2]
            if not moving:
                steps.append(0.)
                moving=True
            require(dz!=0 and steps[-1]*dz>=0,'height reversal')
            steps[-1]+=dz
            height+=abs(dz)
            require(abs(steps[-1])<=.45+EPS,'oversize transition')
    target=g.endpoints(end)[1]
    vec=g.unit(g.sub(target,(*end['primitives'][-1]['p0'],end['z_mm'])))
    gap=max(gap,math.dist(prev,target))
    dt=max(dt,math.dist(tangent,vec))
    require(max(gap,dt)<EPS,f'gap on {rid}')
    require(len(steps)==sum(p['kind']!='flat' for p in route['parts']),'ambiguous lift count')
    return dict(route_id=rid,lifts=len(steps),length_mm=length,total_abs_dz_mm=height,
                total_turning_rad=turn,max_position_error_mm=gap,max_unit_tangent_error=dt,
                long_ramps=sum(p['kind']=='long_ramp' for p in route['parts']),
                skew_lifts=sum(p['kind']=='skew_turn' for p in route['parts']),
                turnbacks=sum(x*y<0 for x,y in zip(steps,steps[1:])))
