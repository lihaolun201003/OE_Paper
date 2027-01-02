"""Physical-port alternation graph and exactly load-matched partitions."""
from wg import *
from collections import defaultdict,Counter
import random,math
import numpy as np
import netlist

def perimeter(p):
    x,y=p
    return round(1000*(x if y==0 else 150+y if x==150 else 450-x if y==150 else 600-y))
def graph(rr):
    ends=np.asarray([sorted(map(perimeter,netlist.ports(r))) for r in rr])
    l,h=ends.T
    # Strict interleaving on the boundary, including returns, excluding shared projections.
    conflict=(l[:,None]<l)&(l<h[:,None])&(h[:,None]<h)
    return conflict|conflict.T
def orbit(r):
    p,q=netlist.ports(r);items=[]
    for _ in range(4):
        items.append(tuple(sorted((tuple(p),tuple(q)))))
        p,q=(150-p[1],p[0]),(150-q[1],q[0])
    return (r['source_row'],min(items))
def symmetric(rr,fixed):
    g=defaultdict(list);groups=defaultdict(list)
    z=np.full(len(rr),-1,dtype=int)
    for i,r in enumerate(rr):
        g[orbit(r)].append(i)
        if i+1 in fixed:z[i]=round((r['start_z_mm']+.325)*20)
        else:groups[r['source_row']].append(i)
    require(len(g)==256 and all(len(t)==4 for t in g.values()),'C4')
    # All guides free. Ten levels per interface, including its own.
    domain={1:list(range(10)),2:list(range(10,20))}
    count=Counter()
    for (row,_),inds in sorted(g.items()):
        if z[inds[0]]>=0:
            require(len(set(z[inds]))==1,'non-symmetric locks')
            continue
        z[inds]=domain[row][count[row]%10]
        count[row]+=1
    require((z>=0).all(),'symmetric partition')
    return z,groups

def assign(rr,fixed,method,seed,dest,steps=60000,T0=6.,Tf=.03,weights=None,structured=False):
    t=time.perf_counter();dest=ensure(dest)
    A=graph(rr) if weights is None else weights
    if structured:
        import family
        ref,group,tags,fixed=family.plan(rr)
    else:
        ref,group=symmetric(rr,fixed)
        tags=[r['source_row'] for r in rr]
    z=ref.copy();gen=random.Random(seed)
    lo,hi=np.where(np.triu(A,1))
    def energy(a):return int(A[lo,hi][a[lo]==a[hi]].sum())
    def check(a):
        for v in group.values():require(Counter(ref[v])==Counter(a[v]),'load changed')
        for i in fixed:require(ref[i-1]==a[i-1],'locked change')
    def counters(z):return A.astype(np.int16) @ np.eye(20,dtype=np.int16)[z]
    hist=[];accepted=0;iters=0
    if method in ('random','sa'):
        for v in group.values():
            labels=list(z[v]);gen.shuffle(labels);z[v]=labels
    elif method=='greedy':
        for v in group.values():z[v]=-1
        deg=A.sum(axis=1)
        for v in group.values():
            cap=Counter(ref[v]);jitter={i:gen.random() for i in v}
            for i in sorted(v,key=lambda i:(-deg[i],jitter[i])):
                neighbor=z;used=neighbor>=0;scores=np.bincount(neighbor[used],weights=A[i,used],minlength=20)
                pick=min((int(a)for a in cap if cap[a]>0),key=lambda j:(int(scores[j]),-cap[j],gen.random()))
                cap[pick]-=1;z[i]=pick
    else:require(method=='symmetric',method)
    check(z)
    initial=energy(z) if method!='greedy' else energy(ref)
    starting=z.copy() if method!='greedy' else ref.copy()
    end=best=energy(z);best_z=z.copy();best_at=0
    if method=='sa':
        # Moving two vertices of unlike colors changes only incident edges. Their shared
        # edge remains bichromatic; remove the two spurious contributions in the update.
        counts=counters(z);nbr=[np.flatnonzero(r) for r in A]
        ids=sum(group.values(),[]);iters=steps
        hist.append((0,T0,0,0,0,0,0,initial,initial,0))
        for k in range(1,steps+1):
            i=gen.choice(ids);v=group[tags[i]]
            j=gen.choice(v)
            while z[i]==z[j]:j=gen.choice(v)
            a,b=z[i],z[j]
            delta=int(counts[i,b]-counts[i,a]+counts[j,a]-counts[j,b])-2*int(A[i,j])
            temp=T0*(Tf/T0)**((k-1)/max(steps-1,1))
            take=delta<=0 or gen.random()<math.exp(-delta/temp)
            if take:
                accepted+=1;end+=delta
                counts[nbr[i],a]-=A[i,nbr[i]];counts[nbr[i],b]+=A[i,nbr[i]]
                counts[nbr[j],b]-=A[j,nbr[j]];counts[nbr[j],a]+=A[j,nbr[j]]
                z[i],z[j]=b,a
                if end<best:best=end;best_z=z.copy();best_at=k
            if k%1000==0 or k==steps:require(end==energy(z),'incremental energy drift')
            hist.append((k,temp,i+1,j+1,delta,int(take),accepted,end,best,best_at))
        z=best_z
        fields='iteration temperature route_i route_j delta accepted accepted_total current_score best_score best_iteration'.split()
        table(dest/'history.csv.gz',(dict(zip(fields,row))for row in hist),fields)
    check(z);require(energy(z)==best,'best replay')
    require(Counter(ref)==Counter(z),'all capacities')
    stats=dict(method=method,seed=seed,graph_edges=len(lo),initial_score=initial,final_score=best,terminal_score=end,iterations=iters,accepted_moves=accepted,best_iteration=best_at,temperature_start=T0 if iters else None,temperature_end=Tf if iters else None,assignment_s=time.perf_counter()-t,layer_load=[int(x)for x in np.bincount(z,minlength=20)],labels_sha256=key(z.tolist()),movable=sum(map(len,group.values())),c4_orbits=0 if structured else 256,structured=structured,fixed_U_labels=len(fixed))
    table(dest/'labels.csv',[dict(route_id=i+1,group=tags[i],locked=int(i+1 in fixed),interface=r['source_row'],relation=r['relation'],degree=int(A[i].sum()),symmetric_layer=int(ref[i]),start_layer=int(starting[i]),assigned_layer=int(z[i]),assigned_um=int(z[i])*50-325) for i,r in enumerate(rr)])
    table(dest/'loads.csv',[dict(layer=j,z_um=50*j-325,load=n)for j,n in enumerate(stats['layer_load'])])
    write(dest/'assignment.json',stats)
    return z,stats

