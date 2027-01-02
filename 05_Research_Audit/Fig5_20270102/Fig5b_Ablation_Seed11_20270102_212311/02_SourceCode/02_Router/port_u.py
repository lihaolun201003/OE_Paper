"""Port-only specialization to the original 1024-route board. Units are mm.

Source algorithm: OpticalWaveguideRouter2D/four_side_1024/fanout1024
coldstart20/model20.py MANUAL_GROUP_SPECS, layer2d.py _same_side_specs,
_ladder, _candidate_phase, _task_difficulty. The 8 historical U groups of
this particular port table partition into strictly nested disjoint chains.
Within each chain the first legal rung is the number of enclosed returns.
This is a deterministic specialization, not a general obstacle search.
The returned arm lengths include the .25 port lead and the XY ramp span.
"""
import math
from collections import Counter,defaultdict

def endpoint(s):
    plug,row,pin=s.split(':')
    side=plug[0]; n=int(plug[1:])
    return side,int(row),n,5625+9000*(n-1)+250*(int(pin)-1)

def u_layers(rr):
    """route_id -> zero-based physical z-index; same-side paths only."""
    levels={}
    for route in rr:
        if route['relation']!='same': continue
        side,row,a,x=endpoint(route['source_endpoint'])
        side2,row2,b,y=endpoint(route['target_endpoint'])
        if side!=side2 or row!=row2 or row not in (1,2) or abs(x-y)<=30000:raise ValueError('not the supported U netlist')
        ew=int(side in 'EW')
        full=int(a+b==17)
        layer=2*ew+1-full if row==1 else 10+ew+2*full
        levels[int(route['route_id'])]=layer
    if Counter(levels.values())!={0:64,1:64,2:64,3:64,10:16,11:16,12:40,13:40}:raise ValueError('historical group mismatch')
    return levels

def u_arms(rr,lead=.25,ordering_seed=1):
    """Return {route_id: equal_arm_length_from_port_mm} for the 368 U's."""
    rr=list(rr)
    heights=u_layers(rr);intervals=defaultdict(list)
    for route in rr:
        i=int(route['route_id'])
        if i not in heights: continue
        side,row,_,x=endpoint(route['source_endpoint'])
        y=endpoint(route['target_endpoint'])[-1]
        intervals[heights[i],side,row].append((min(x,y),max(x,y),i))
    out={}
    for (layer,side,row),chain in intervals.items():
        dz=abs((7 if row==1 else 17)-layer)*.05
        landing=lead+math.sqrt(dz*(60-dz))
        limit=135-landing-1e-6
        step=limit/min(159,math.ceil(limit/1.5))
        phase=(ordering_seed*.37)%1.
        for a,b,i in chain:
            if any(a<c<b<d or c<a<d<b for c,d,_ in chain):raise ValueError('interleaved intervals')
            rank=sum(a<c<d<b for c,d,_ in chain)
            extra=round(rank*step+phase*step,9) if rank else 0.
            out[i]=landing+extra
    return out
