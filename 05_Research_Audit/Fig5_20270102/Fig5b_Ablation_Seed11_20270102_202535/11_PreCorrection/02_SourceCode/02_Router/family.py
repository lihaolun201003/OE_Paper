"""Port-only reconstruction of the family-pure E3 hierarchy. No imported plan."""
from wg import require
import netlist
import numpy as np
from collections import defaultdict
ALLOC=dict(NS=(4,5),EW=(6,7,8),EN=(9,14),ES=(15,16),NW=(18,),SW=(19,17))
def family(r):
    s=r['source_side']
    if r['relation']!='same':return ''.join(sorted(s+r['target_side']))
    x,y=netlist.ports(r);j=int(s in 'EW')
    centered=abs(x[j]+y[j]-150)<1e-6
    return 'U'+str(2*j+int(not centered) if r['source_row']==1 else 10+j+2*int(centered))
def plan(rr):
    tags=[family(r) for r in rr]
    g=defaultdict(list);fixed={};z=np.full(len(rr),-1,dtype=int)
    for i,tag in enumerate(tags):
        if tag.startswith('U'):fixed[i+1]=z[i]=int(tag[1:])
        else:
            choices=ALLOC[tag]
            z[i]=choices[len(g[tag])%len(choices)]
            g[tag].append(i)
    require(len(fixed)==368 and len(g)==6 and sorted(map(len,g.values()))==[100]*4+[128]*2,'group sizes')
    require(all(abs(round((r['start_z_mm']+.325)*20)-h)<=9 for r,h in zip(rr,z)),'max travel')
    # Single-label families never admit two-color exchanges.
    movable={k:v for k,v in g.items() if len(ALLOC[k])>1}
    require(sum(map(len,movable.values()))==556,'family variables')
    return z,movable,tags,fixed

