"""Analytic high-precision witness for a ramp whose projection crosses a flat line.
No tolerance is subtracted from the clearance requirement. Only strict violations
are produced. Failure to obtain a witness leaves the continuous check undecided.
"""
from decimal import Decimal as D,localcontext

def grazing_witness(a,b,limit):
    if a.center is None:
        result=grazing_witness(b,a,limit) if b.center else None
        if result:result['xyz_a_mm'],result['xyz_b_mm']=result['xyz_b_mm'],result['xyz_a_mm']
        return result
    if b.center or a.radius!=15. or b.p[2]!=b.q[2]:return None
    if a.center[:2]==a.p[:2]:x,y=a.p,a.q
    elif a.center[:2]==a.q[:2]:x,y=a.q,a.p
    else:return None
    with localcontext()as ctx:
        ctx.prec=64
        def v(t):return tuple(D(str(i)) for i in t)
        def sub(p,q):return p[0]-q[0],p[1]-q[1]
        def cross(p,q):return p[0]*q[1]-p[1]*q[0]
        p,q,u,w,c=map(v,(x,y,b.p,b.q,a.center))
        s=sub(q,p);t=sub(w,u)
        den=cross(s,t)
        if abs(den)<D('1e-30'):return None
        h,k=cross(sub(u,p),t)/den,cross(sub(u,p),s)/den
        if not (0<h<1 and 0<k<1):return None
        xx=p[0]+s[0]*h;yy=p[1]+s[1]*h
        dz=225-h*h*(s[0]**2+s[1]**2)
        if dz<=0:return None
        z=c[2]+(dz.sqrt() if p[2]>c[2] else -dz.sqrt())
        # 1e-13 mm protects this decimal calculation from endpoint roundoff.
        sep=abs(z-u[2])+D('1e-13')
        if sep>=D(str(limit)):return None
        return dict(status='violation',required_mm=limit,witness_upper_mm=float(sep),
                    witness_method='64 digit ramp projected onto flat line',
                    xyz_a_mm=list(map(float,(xx,yy,z))),xyz_b_mm=list(map(float,(xx,yy,u[2]))))

def ramp_line_bound(a,b,limit):
    """Squared lower bound on a vertical arc versus the *unbounded* flat line.
    With x horizontal run, vertical motion d=x²/(2R-d) <= x²/(2R-H).
    Keep the signed initial XY distance and its slope to bound all x.
    """
    if a.center is None:
        return ramp_line_bound(b,a,limit) if b.center else False
    if b.center or a.radius!=15. or b.p[2]!=b.q[2]:return False
    if a.center[:2]==a.p[:2]:x,y=a.p,a.q
    elif a.center[:2]==a.q[:2]:x,y=a.q,a.p
    else:return False
    with localcontext()as ctx:
        ctx.prec=64
        def v(t):return tuple(D(str(i)) for i in t)
        def sub(p,q):return p[0]-q[0],p[1]-q[1]
        def cross(p,q):return p[0]*q[1]-p[1]*q[0]
        p,q,u,w=map(v,(x,y,b.p,b.q))
        s=sub(q,p);t=sub(w,u)
        e=abs(p[2]-u[2]);h=abs(p[2]-q[2])+D('1e-12')
        a0=cross(sub(p,u),t);a1=cross(s,t)
        n=t[0]**2+t[1]**2
        # Use q=p+lambda*s, lambda in [0,1], so the squared projection is quadratic.
        A=a1*a1/n-2*e*(s[0]**2+s[1]**2)/(30-h)
        B=2*a0*a1/n;C=a0*a0/n+e*e
        minimum=min(C,A+B+C)
        if A>0 and 0<-B<2*A:minimum=min(minimum,C-B*B/(4*A))
        return minimum>D(str(limit))**2+D('1e-15')
