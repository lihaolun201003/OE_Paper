"""The sole netlist reader used by the router. The validator reconstructs ports separately."""
from wg import *
from collections import defaultdict
from returns import best,ids
from primitives import line
from tangents import INWARD,tangent

def endpoint(row,tag):
    d,c=row[tag+'_side'],row[tag+'_connector'];i,j=map(int,(row[tag+'_row'],row[tag+'_column']))
    require(c[0]==d and 1<=int(c[1:])<=16 and i in (1,2) and 1<=j<=16 and int(row[tag+'_channel'])==16*(i-1)+j,'port')
    u=(5625+9000*(int(c[1:])-1)+250*(j-1))/1000
    return f'{c}:{i}:{j}',d,i,{'S':[u,0.],'W':[0.,u],'N':[u,150.],'E':[150.,u]}[d]
def load():
    p=read(INP/'physics.json')
    require(sha(NET)==p['input_sha256']==RAW_SHA,'incorrect netlist')
    require(p['levels_um']==list(range(-325,626,50)) and p['interfaces_um']==[25,525] and p['board_mm']==[150,150,1] and p['min_3d_radius_mm']==15 and p['max_rise_um']==450 and p['coplanar_clearance_um']==80 and p['other_clearance_um']==50 and p['crossing_angle_floor_deg']==5,'This kernel is specialized to the official physics')
    rr=[];used=set()
    for row in rows(NET):
        a,s,h,p0=endpoint(row,'source');b,d,k,p1=endpoint(row,'target')
        require(a!=b and a not in used and b not in used and h==k and int(row['route_id'])==len(rr)+1,'pair')
        rel='same' if s==d else 'opposite' if all(x==-y for x,y in zip(INWARD[s],INWARD[d])) else 'adjacent'
        require(row['relation']==rel,'relation')
        z=(.025,.525)[h-1];used.update((a,b))
        r=dict(route_id=len(rr)+1,source_endpoint=a,target_endpoint=b,source_side=s,target_side=d,source_row=h,target_row=k,plane='z'+str(h),manual_group='',relation=rel,start_z_mm=z,end_z_mm=z,parts=[dict(kind='flat',z_mm=z,primitives=[line(p0,p1)])])
        rr.append(r)
    require(len(rr)==1024 and len(used)==2048,'coverage')
    return rr
def ports(r):
    return r['parts'][0]['primitives'][0]['p0'],r['parts'][-1]['primitives'][-1]['p1']
def locks(rr):return {}
def nesting_templates(rr):
    grouped=defaultdict(dict);fixed={}
    for r in rr:
        if r['relation']!='same':continue
        s=r['source_side'];dim=int(s in 'EW')
        grouped[s,r['source_row']][r['route_id']]=sorted(round(1000*p[dim]) for p in ports(r))
    for g in grouped.values():
        chosen=ids(best(g)[4][0])
        for rank,i in enumerate(sorted(chosen,key=lambda i:(g[i][1]-g[i][0],i))):
            fixed[i]=tangent(rr[i-1],.01,.01,15.005+.085*rank)
    require(len(fixed)==208,'nonalternating return count')
    return fixed
def describe(rr,fixed):
    for r in rr:
        a,b=ports(r)
        yield dict(**{k:v for k,v in r.items() if k!='parts'},sx_mm=a[0],sy_mm=a[1],tx_mm=b[0],ty_mm=b[1],in_dx=INWARD[r['source_side']][0],in_dy=INWARD[r['source_side']][1],out_dx=-INWARD[r['target_side']][0],out_dy=-INWARD[r['target_side']][1],locked=int(r['route_id']in fixed))

