"""Post hoc geometric diagnostic for the compact board. Read-only by default.
No rerouting. No field results. Standard library, Python 3.10+.
The input is the exact recorded centreline subset included with the figures.
Use --write to regenerate the four CSVs. All decisions are integer comparisons.
"""
from collections import Counter,defaultdict
from decimal import Decimal
from pathlib import Path
from math import hypot,sqrt,asin,degrees
import gzip,json,csv,io,sys
HERE=Path(__file__).resolve().parent
DATA=HERE.parents[1]/'02_Figures'/'data'
Z=tuple(range(-325,626,50))
def lines():
    with gzip.open(DATA/'F5_Z1778.json.gz','rt',encoding='utf-8-sig') as f:
        obj=json.load(f,parse_float=Decimal,parse_int=Decimal)
    assert len(obj)==1024
    seq=[]
    for i,r in enumerate(obj,1):
        assert r['route_id']==i
        for j,p in enumerate(r['parts']):
            if p['kind']!='flat':continue
            z=round(1000*p['z_mm'])
            assert z in Z and abs(1000*p['z_mm']-z)<Decimal('0.00001')
            for k,v in enumerate(p['primitives']):
                if v['kind']=='line':seq.append((i,j,k,z,*v['p0'],*v['p1']))
    # Embed the decimal strings of every recorded coordinate into a common
    # integer lattice. No geometric resampling or rounding of the coordinates.
    places=max(0,-min(d.as_tuple().exponent for r in seq for d in r[4:]))
    scale=10**places
    def integer(v):
        a,b=v.as_integer_ratio();assert scale%b==0
        return a*(scale//b)
    groups=defaultdict(list)
    for i,j,k,z,*values in seq:
        x,y,u,v=map(integer,values)
        a=u-x;b=v-y;d=a*a+b*b
        assert d>0
        groups[i].append((i,j,k,z,x,y,a,b,d,min(x,u),min(y,v),max(x,u),max(y,v)))
    assert len(groups)==1024
    return groups,scale
def calc():
    groups,scale=lines()
    other=[r for g in groups.values() for r in g]
    stats=[];hits=[];counts=[];examples=[]
    limits=[0,1,2,5]
    for i in range(1,1025):
        # Ties at exact length are settled in archived path order.
        src=max(groups[i],key=lambda r:r[8])
        i,j,k,z,x,y,a,b,d,L,B,R,T=src
        seen={m:defaultdict(set) for m in limits}
        all_events=0
        for idx,part,prim,height,u,v,c,e,s,left,btm,right,top in other:
            if idx==i or L>right or B>top or R<left or T<btm:continue
            det=a*e-b*c
            # Reject near-parallel/nominally collinear lines (sin of acute angle <= 0.01).
            if 10000*det*det<=d*s:continue
            t=(u-x)*e-(v-y)*c
            h=(u-x)*b-(v-y)*a
            if det<0:det,t,h=-det,-t,-h
            if not (0<t<det and 0<h<det):continue
            assert z!=height,(src,idx,part,prim)
            # Strict interior on both finite segments. Closest endpoint distance
            # squared = min(U,V)/det^2 in squared integer coordinate units.
            U=min(t,det-t)**2*d;V=min(h,det-h)**2*s
            sep2=min(U,V);den2=(scale*det)**2
            # Exclude borderline hits within 1e-7 mm of the cutoff.
            for margin in limits:
                if sep2*10**14>(margin*10**7+1)**2*den2:seen[margin][height].add(idx)
            if sep2*10**14<=(10**7+1)**2*den2:continue
            all_events+=1
            if i==741:
                hits.append(dict(other_route=idx,part0=part,primitive0=prim,z_um=height,
                    x_mm=(x*det+a*t)/(scale*det),y_mm=(y*det+b*t)/(scale*det),
                    along_mm=sqrt(d)/scale*t/det,nearest_end_mm=sqrt(sep2/den2),
                    acute_deg=degrees(asin(min(1,det/sqrt(d*s)))),gap_um=abs(z-height)))
        assert all(len(g)<=19 and z not in g for g in seen.values())
        stats.append(dict(route_id=i,part0=j,primitive0=k,level_um=z,
                       length_mm=sqrt(d)/scale,intersections_m1=all_events,
                       other_channels_m1=len(set().union(*seen[1].values())),
                       **{f'excluded_m{m}':len(seen[m]) for m in limits},
                       excluded_heights_um_m1=' '.join(map(str,sorted(seen[1])))))
    assert len(stats)==1024 and len(hits)==len({h['other_route'] for h in hits})==367
    assert stats[740]['excluded_m1']==19 and stats[740]['level_um']==375
    for level in Z:
        v=sorted([q for q in hits if q['z_um']==level],key=lambda a:(-a['nearest_end_mm'],a['other_route']))
        examples.append(dict(z_um=level,channels=len(v),witness=v[0]['other_route'] if v else '',
                    x_mm=v[0]['x_mm'] if v else '',y_mm=v[0]['y_mm'] if v else '',
                    margin_mm=v[0]['nearest_end_mm'] if v else ''))
    for m in limits:
        freq=Counter(q[f'excluded_m{m}'] for q in stats)
        counts.extend(dict(end_exclusion_mm=m,excluded_levels=k,channels=freq[k]) for k in range(20))
        print('Endpoint exclusion',m,'mm. All 19 alternatives blocked on',freq[19],'of',len(stats),'routes.')
    return {'longest_lines':stats,'level_summary':counts,'r741_intersections':sorted(hits,key=lambda x:x['along_mm']),'r741_levels':examples}
def main():
    for name,d in calc().items():
        f=io.StringIO(newline='')
        w=csv.DictWriter(f,list(d[0]),lineterminator='\n')
        w.writeheader();w.writerows(d)
        dest=HERE/(name+'.csv')
        if '--write' in sys.argv:dest.write_text(f.getvalue(),encoding='utf-8-sig',newline='')
        else:
            with dest.open(encoding='utf-8-sig',newline='') as inp:
                a=list(csv.DictReader(inp))
            assert len(d)==len(a)
            for x,y in zip(a,d):
                for k,v in y.items():
                    if type(v) is float:assert abs(float(x[k])-v)<2.e-9
                    else:assert str(v)==x[k]
    print('Pass. One longest archived straight per channel. This is a fixed-neighbour test.')
if __name__=='__main__':main()
