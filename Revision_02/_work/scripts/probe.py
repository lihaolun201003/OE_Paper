from roots import *
import math,cmath
sys.path.insert(0,str(S/'Geometry'))
from curve_metrics import Segment,roots,cross
def cuts(data):
 def prim(q):
    for pi,u in enumerate(q['parts']):
        if u['kind']=='flat':
            for k,p in enumerate(u['primitives']):
                yield (pi,k,Segment(q['route_id'],p),round(u['z_mm']*1000))
 def detail(a,t):
    if not a.c: return abs(t-a.p)
    return a.radius*abs(cmath.phase((t-a.c)/(a.p-a.c)))
 for pi,k,a,h in prim(data[740]):
    for r in data:
        if r['route_id']==741:continue
        for pj,m,b,g in prim(r):
            for pt in roots(a,b):
                if not(a.contains(pt) and b.contains(pt)):continue
                ang=math.degrees(math.asin(min(1,abs(cross(a.tangent(pt),b.tangent(pt))))))
                if ang<1e-5:continue
                u,v=detail(a,pt),detail(b,pt)
                yield dict(part=pi,prim=k,route=741,z=h,other=r["route_id"],other_part=pj,other_prim=m,other_z=g,kind=''.join(('C' if i.c else 'L')for i in (a,b)),x=pt.real,y=pt.imag,angle=ang,u=u,v=v,edge=min(u,v,a.length()-u,b.length()-v),dz=g-h)
def data(tag):
 with gzip.open(Y/'data'/('F5_'+tag+'.json.gz'),'rt') as f:return json.load(f)
if __name__=='__main__':
 for tag in ['Base','V','Z8204','Z1778']:
    a=list(cuts(data(tag)))
    print(tag,len(a),len({x['other']for x in a}),len([x for x in a if not x['dz']]))
    if tag=='Z1778':
        seq=[q for q in sorted(a,key=lambda r:r['u']) if q['kind']=='LL' and q['z']==375 and q['edge']>2]
        for x in seq:
            near=[y for y in seq if abs(y['u']-x['u'])<4 and y['other_z'] in [325,425,525]]
            if len(set(y['other_z']for y in near))==3:
                print([(round(y['u'],2),y['other_z'],y['other'],round(y['angle']),round(y['edge'],2),round(y['x'],2),round(y['y'],2)) for y in near]);break
        print('range',[(round(q['u'],2),q['other_z'],q['other'],round(q['angle'])) for q in seq if q['other_z'] in [325,425,525]][:30])
    if tag=='Base':
        print('same',[(x['other'],round(x['x'],3),round(x['y'],3),round(x['angle']),x['kind']) for x in a if x['dz']==0 and x['edge']>3][:12])

