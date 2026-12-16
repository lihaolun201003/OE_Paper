"""Post hoc test of a conditional process rule. Does not modify geometry.
For each design use only interior intersections of different flat straight segments.
Proof witnesses are rechecked with 50-digit decimal arithmetic on archived vertices.
"""
from pathlib import Path
import json,gzip,collections,math,hashlib,decimal,sys
import numpy as np
import pandas as pd
decimal.getcontext().prec=50
Dec=decimal.Decimal
P=Path(__file__).resolve().parents[2]
D=P/'02_Figures/data';S=P/'04_Supplementary/Data'
def sources(name):
    with gzip.open(D/f'F5_{name}.json.gz','rt',encoding='utf8') as f:return json.load(f,parse_float=Dec)
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def xc(u,v):return u[0]*v[1]-u[1]*v[0]
def diff(u,v):return [a-b for a,b in zip(u,v)]
def norm(v):return sum(x*x for x in v).sqrt()
def screen(name):
    lines=[]
    for r in sources(name):
        for i,p in enumerate(r['parts']):
            if p['kind']!='flat':continue
            for k,q in enumerate(p['primitives']):
                if q['kind']!='line':continue
                a,b=[list(map(Dec,q[t])) for t in ('p0','p1')]
                if norm(diff(b,a))>Dec('0.2'):
                    lines.append((r['route_id'],i,k,a,b,Dec(p['z_mm'])))
    n=len(lines)
    ids=np.array([r[0] for r in lines],dtype=int)
    x=np.array([r[3] for r in lines],float);v=np.array([r[4] for r in lines],float)-x
    z=np.array([r[5] for r in lines],float);length=np.linalg.norm(v,axis=1)
    witnesses={};eligible=0;minangle=np.sin(np.deg2rad(5))
    for j in range(0,n,80):
        sl=slice(j,j+80);a=x[sl,None,:];u=v[sl,None,:]
        den=cross(u,v);w=x-a
        good=(ids[sl,None]<ids)&(np.abs(den)>=minangle*length[sl,None]*length)
        den=np.where(good,den,1.)
        s=cross(w,v)/den;t=cross(w,u)/den
        ds=np.minimum(s,1-s)*length[sl,None];dt=np.minimum(t,1-t)*length
        jj,kk=np.where(good & (ds>.100000001)&(dt>.100000001))
        for r,k in zip(jj,kk):
            i=r+j
            assert abs(z[i]-z[k])>.04999999
            eligible+=1
            key=int(ids[i]),int(ids[k]),bool(z[i]<z[k])
            margin=min(ds[r,k],dt[r,k])
            # Deterministic choice of the most interior representative per precedence.
            if key not in witnesses or margin>witnesses[key][0]:
                witnesses[key]=(margin,int(i),int(k))
    cycles=sorted((a,b) for a,b,dir in witnesses if dir and (a,b,False) in witnesses)
    def verify(a,b,earlier,independent):
        m,i,k=witnesses[(a,b,earlier)]
        r,h=lines[i],lines[k]
        u=diff(r[4],r[3]);v=diff(h[4],h[3]);w=diff(h[3],r[3])
        den=xc(u,v);t=xc(w,v)/den;l=xc(w,u)/den
        xy=[r[3][k]+t*u[k] for k in range(2)]
        zz=[h[3][k]+l*v[k] for k in range(2)]
        ang=abs(den)/norm(u)/norm(v)
        assert 0<t<1 and 0<l<1 and max(map(abs,diff(xy,zz)))<Dec('1e-40')
        margin=min(min(t,1-t)*norm(u),min(l,1-l)*norm(v))
        assert margin>Dec('0.1') and (r[5]<h[5])==earlier and abs(r[5]-h[5])>Dec('0.04999999')
        assert ang>Dec('0.087155742747658')
        return [name,a,b,int(independent),a if earlier else b,b if earlier else a,
                    r[1],r[2],h[1],h[2],*map(float,xy),float(1000*r[5]),float(1000*h[5]),float(margin),
                    math.degrees(math.asin(min(1.,float(ang))))]

    used=set();out=[];disjoint=0
    for a,b in cycles:
        independent=not (a in used or b in used)
        if independent:used.update([a,b]);disjoint+=1
        for earlier in (True,False):out.append(verify(a,b,earlier,independent))
    # Deterministic greedy packing of vertex-disjoint directed triangles, independent
    # of the two-cycle count above. No maximization and no sampling of paths.
    adj=[set() for _ in range(1025)];rev=[set() for _ in range(1025)]
    for a,b,h in witnesses:
        i,j=(a,b) if h else (b,a)
        adj[i].add(j);rev[j].add(i)
    used3=set();triangles=[];examples=[]
    for i in range(1,len(adj)):
        if i in used3:continue
        for j in sorted(adj[i]-used3):
            possible=(adj[j]&rev[i])-used3
            if not possible:continue
            k=min(possible)
            assert len({i,j,k})==3
            used3.update([i,j,k]);triangles.append((i,j,k))
            for r,t in [(i,j),(j,k),(k,i)]:
                row=verify(min(r,t),max(r,t),r<t,True)
                assert row[4:6]==[r,t]
                examples.append([len(triangles)]+row)
            break
    assert len(used3)==len(triangles)*3==len(examples)
    return dict(board=name,segments=n,eligible_intersections=eligible,directed_pairs=len(witnesses),two_cycles=len(cycles),
                involved_channels=len({x for pair in cycles for x in pair}),disjoint_witnesses=disjoint,disjoint_triangles=len(triangles)),out,examples
sums=[];allrows=[];alltri=[]
for board in ['Z1778','O2']:
    r,w,ex=screen(board);print(r);alltri.extend(ex)
    assert len(w)==2*r['two_cycles']
    if board=='Z1778':assert any(t[1:3]==[9,341] for t in w)
    sums.append(r);allrows.extend(w)
pd.DataFrame(sums).to_csv(S/'order_screen.csv',index=False)
header='board route_a route_b in_disjoint_subset first_from_plus_z second_from_plus_z part_a line_a part_b line_b x_mm y_mm z_a_um z_b_um min_interior_margin_mm acute_angle_deg'.split()
pd.DataFrame(alltri,columns=['cycle_id']+header).to_csv(S/'order_triangles.csv',index=False,float_format='%.12g')
pd.DataFrame(allrows,columns=header).to_csv(S/'order_witnesses.csv',index=False,float_format='%.12g')



