"""Independent double-precision intersection replay from original O0 bytes, no imported plotting code."""
from roots import *
import numpy as np,math
from shapely.geometry import LineString
from shapely.strtree import STRtree
f=M/'O0/routes_ramp.json'
r=j(f)['routes']
with gzip.open(Y/'data/F5_Z1778.json.gz','rt') as inp: plot=json.load(inp)
assert [x['parts'] for x in r]==[x['parts'] for x in plot]
ids=[];z=[];ls=[];dom=collections.defaultdict(list)
for a in r:
 for p in a['parts']:
    if p['kind']=='flat':
        for q in p['primitives']:
            if q['kind']=='line':
                dom[a['route_id']].append(len(ls));ids.append(a['route_id']);z.append(round(p['z_mm']*1000))
                ls.append(LineString([q['p0'],q['p1']]))
tree=STRtree(ls)
import shapely
a=np.array(ls,dtype=object)
c=rows(S/'Geometry/longest_lines.csv')
srcidx=[max(dom[i],key=lambda x:ls[x].length) for i in range(1,1025)]
I1,I2=tree.query(a[srcidx],predicate='crosses')
p=np.array(srcidx)[I1];q=I2
other=np.asarray(ids)[p]!=np.asarray(ids)[q]
v=np.array([np.asarray(t.coords)[1]-np.asarray(t.coords)[0] for t in ls]); v/=np.linalg.norm(v,axis=1)[:,None]
other &= (np.abs(v[p,0]*v[q,1]-v[q,0]*v[p,1])>0.01)
p=p[other];q=q[other]
pt=shapely.intersection(a[p],a[q]);assert shapely.is_valid(pt).all()
minimum=np.min([shapely.distance(pt,shapely.get_point(a[ix],end)) for ix in [p,q] for end in [0,1]],axis=0)
for k in (1,2,5):
 ranges=collections.defaultdict(set);events=Counter()
 for i,m in zip(np.asarray(ids)[p[minimum>k+1e-7]],np.asarray(z)[q[minimum>k+1e-7]]):ranges[i].add(m);events[i]+=1
 d=[i for i in range(1,1025) if len(ranges[i])!=int(c[i-1][f'excluded_m{k}'])]
 print('threshold',k,'mm / disagreements',len(d),'all heights except current excluded',sum(len(x)==19 for x in ranges.values()),'route 741',events[741])
 if d: print([(i, sorted(ranges[i]),c[i-1]['excluded_heights_um_m1'],str(ls[srcidx[i-1]]),c[i-1]['part0'],c[i-1]['primitive0'],[(t,round(ls[t].length,7))for t in dom[i]])for i in d[:2]])
 assert not d
 if k==1:
    assert all(events[i]==int(c[i-1]['intersections_m1']) for i in range(1,1025))
    tag=np.logical_and(minimum>1+1e-7,np.array(ids)[p]==741)
    xy={ids[r]:[t.x,t.y] for r,t in zip(q[tag],pt[tag])}
    exact=rows(S/'Geometry/r741_intersections.csv')
    print('Max point error (mm)',max(math.dist(xy[int(h['other_route'])],[float(h['x_mm']),float(h['y_mm'])]) for h in exact))
    assert len(xy)==len(exact)==367
print('Verified cross-check from',hashlib.sha256(f.read_bytes()).hexdigest(),len(ls),'straight records.')



