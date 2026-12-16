"""Independent sweep over straight interiors to reproduce Table S9.
The whole-guide, single-face, deeper-first rule is conditional. This test
does not address a specific machine, interrupted writing or process yield.
"""
from pathlib import Path
from math import sin, radians, isclose
from collections import defaultdict
import json, csv, gzip
S=Path(__file__).resolve().parents[1]
D=S/'Data'
def rows(path):
    with path.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def cross(u,v):
    return u.real*v.imag-u.imag*v.real
def close(a,b):
    assert isclose(float(a),float(b),rel_tol=1.e-10,abs_tol=1.e-9),(a,b)
def replay(rec):
    name=rec['board']
    f=S.parent/'02_Figures/data'/('F5_'+name+'.json.gz')
    routes=json.loads(gzip.decompress(f.read_bytes()))
    segs={}
    for r in routes:
        for k,p in enumerate(r['parts']):
            if p['kind']!='flat':continue
            for j,line in enumerate(p['primitives']):
                if line['kind']!='line':continue
                x=complex(*line['p0']);y=complex(*line['p1'])
                if abs(y-x)<=.2:continue
                segs[r['route_id'],k,j]=(min(x.real,y.real),max(x.real,y.real),min(x.imag,y.imag),max(x.imag,y.imag),
                                         x,y-x,abs(y-x),round(1000*p['z_mm']))
    assert len(segs)==int(rec['segments'])
    adj=defaultdict(set);rev=defaultdict(set)
    active=[];count=0;sine=sin(radians(5))
    def test(q,w):
        a,b=q[4],w[4];u,v=q[5],w[5]
        det=cross(u,v)
        if abs(det)<sine*q[6]*w[6]:return
        t=cross(b-a,v)/det
        if not .100000001<t*q[6]<q[6]-.100000001:return
        h=cross(b-a,u)/det
        if not .100000001<h*w[6]<w[6]-.100000001:return
        return a+t*u
    for idx,q in sorted(segs.items(),key=lambda kv:kv[1][0]):
        active=[(j,b) for j,b in active if b[1]>=q[0]]
        for j,b in active:
            if j[0]==idx[0] or b[2]>q[3] or b[3]<q[2]:continue
            if test(q,b) is None:continue
            assert abs(q[7]-b[7])>=50
            src,tgt=(idx[0],j[0]) if q[7]<b[7] else (j[0],idx[0])
            adj[src].add(tgt);rev[tgt].add(src)
            count+=1
        active.append((idx,q))
    assert count==int(rec['eligible_intersections']) and sum(map(len,adj.values()))==int(rec['directed_pairs'])
    cyc={(i,j)for i in range(1,1025)for j in adj[i] if i<j and i in adj[j]}
    assert len(cyc)==int(rec['two_cycles'])
    used=set();tri={}
    for i in range(1,1025):
        if i in used:continue
        for j in sorted(adj[i]-used):
            possible=(adj[j]&rev[i])-used
            if not possible:continue
            k=min(possible)
            tri[1+len(tri)]={(i,j),(j,k),(k,i)}
            used.update([i,j,k])
            break
    assert len(tri)==int(rec['disjoint_triangles'])
    for filename in ('order_witnesses.csv','order_triangles.csv'):
        witness=[w for w in rows(D/filename) if w['board']==name]
        arcs=set()
        for t in witness:
            i,j=[int(t['route_'+s])for s in 'ab']
            q,w=[segs[int(t['route_'+s]),int(t['part_'+s]),int(t['line_'+s])]for s in 'ab']
            z=test(q,w)
            assert z is not None
            close(z.real,t['x_mm']);close(z.imag,t['y_mm'])
            assert [q[7],w[7]]==[int(t['z_a_um']),int(t['z_b_um'])]
            edge=(i,j) if q[7]<w[7] else (j,i)
            assert edge==(int(t['first_from_plus_z']),int(t['second_from_plus_z']))
            if 'cycle_id'in t:
                assert edge in tri[int(t['cycle_id'])]
            else:assert (i,j) in cyc
            arcs.add(edge)
        assert len(arcs)==len(witness)==(3*len(tri) if filename=='order_triangles.csv' else 2*len(cyc))
    print(name,'verified sites',count,'directed pairs',rec['directed_pairs'],'two-cycles',len(cyc),'disjoint triangles',len(tri))
for r in rows(D/'order_screen.csv'):replay(r)

