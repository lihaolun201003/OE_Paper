"""Independently re-evaluate the endpoint upper bound and finite-library integer certificate.

Uses only Python's standard library. The physical conflict witnesses are *inputs*
here. See Section S4 and geometry_verification.log for the separate archived geometry
test. The supplied replay_selection.py also verifies library membership and prices.
"""
from array import array
from collections import Counter, defaultdict
from itertools import combinations
from math import dist, isclose
import json, hashlib
from curve_metrics import check

D=150000 # side in micrometres
SPECIAL = (609,610,611,612)

def um(x):
    v=float(x)*1000.
    check(abs(v-round(v))<1e-5,('micrometre conversion',x))
    return round(v)

def perimeter(row,end):
    side=row[end+'_side']
    x,y=(um(row[end+'_'+axis+'_mm']) for axis in 'xy')
    offset,along={'S':(y,x),'E':(D-x,y),'N':(D-y,D-x),'W':(x,D-y)}[side]
    check(offset==0 and 0<along<D,'edge position')
    return 'SENW'.index(side)*D+along

def endpoints(ports):
    pairs={25:{},525:{}}
    for i,row in ports.items():
        level=um(row['interface_z_mm'])
        pairs[level][i]=tuple(sorted(perimeter(row,e) for e in ('source','target')))
    for table in pairs.values():
        check(len(table)==512 and len(set(x for s in table.values() for x in s))==1024,'port multiplicity')
    return pairs

def alternating(uv,xy):
    u,v=uv
    x,y=xy
    return (u<x<v)!=(u<y<v)

def independent_count(chords):
    """Leftmost-endpoint interval DP. Return optimum and number of distinct optimum sets.

    This formulation differs from the archive's right-endpoint sweep. The full
    triangular matrix uses O(n^2) memory and avoids recursion-depth dependence.
    """
    order=sorted((x,r) for r,pair in chords.items() for x in pair)
    n=len(order)
    last={r:i for i,(_,r) in enumerate(order)}
    best=[array('H',[0])*(n+1) for _ in range(n+1)]
    ways=[[1]*(n+1) for _ in range(n+1)]
    # Half-open intervals [i,j), so best[j][j]=0, ways[j][j]=1.
    for i in range(n-1,-1,-1):
        k=last[order[i][1]]
        for j in range(i+1,n+1):
            score,count=best[i+1][j],ways[i+1][j]
            if i<k<j:
                opt=1+best[i+1][k]+best[k+1][j]
                if opt>=score:
                    take=ways[i+1][k]*ways[k+1][j]
                    count=take+(count if opt==score else 0)
                    score=opt
            best[i][j],ways[i][j]=score,count
    return best[0][n],ways[0][n]

def endpoint_bounds(ports, direct_ids, rules):
    pairs=endpoints(ports)
    R=um(rules['min_bend_radius_mm'])
    d0=min(dist([um(row['source_'+axis+'_mm']) for axis in 'xy'],
                [um(row['target_'+axis+'_mm']) for axis in 'xy']) for row in ports.values())
    check(d0>2*R,'insufficient curve length for corner argument')
    q=pairs[525]
    findings=[]
    for i,j in combinations(SPECIAL,2):
        alt=alternating(q[i],q[j])
        forced=[]
        for t,name in enumerate(('SW','SE','NE','NW')):
            rel=lambda p:(p-t*D+2*D)%(4*D)-2*D
            for x in map(rel,q[i]):
                for y in map(rel,q[j]):
                    if x*y<0 and (max(abs(x),abs(y))+R)**2<2*R**2:
                        forced.append([name,x,y])
        check(alt or forced,('unproven exclusivity',i,j))
        findings.append(dict(route_a=i,route_b=j,alternating=alt,corner_and_signed_offsets_um=forced))
    lo=independent_count(pairs[25])
    hi=independent_count(q)
    rest={i:e for i,e in q.items() if i not in SPECIAL}
    rest_best=independent_count(rest)
    branches={}
    for i in SPECIAL:
        s,n=independent_count({j:e for j,e in rest.items() if not alternating(e,q[i])})
        branches[str(i)]=[1+s,n]
    direct=lo[0]+rest_best[0]+1
    bound=2*(len(ports)-direct)
    check((lo[0],hi[0],rest_best[0],direct,bound)==(134,82,80,215,1618),'endpoint bound')
    check(all(x==[81,1] for x in branches.values()) and lo[1]==32,'maximum-set count')
    check(len(direct_ids)==92 and set(direct_ids)<=set(ports),'direct net membership')
    frozen=[]
    for level in (25,525):
        sub={i:e for i,e in pairs[level].items() if i in direct_ids}
        inter=sum(alternating(a,b) for a,b in combinations(sub.values(),2))
        m,_=independent_count(sub)
        frozen.append(dict(interface_um=level,kept_flat=len(sub),forced_pairs=inter,
                           maximum_non_alternating=m,min_must_change=len(sub)-m))
    check(sum(x['forced_pairs'] for x in frozen)==143 and
          sum(x['min_must_change'] for x in frozen)==41,'frozen direct routes')
    return dict(side_um=D,min_chord_um=d0,min_radius_um=R,alternation_only_z25=list(lo),
                alternation_only_z525=list(hi),alternation_only_bound=2*(len(ports)-lo[0]-hi[0]),
                quartet=original_quartet(q),quartet_pair_checks=findings,
                z525_excluding_quartet=list(rest_best),z525_including_one=branches,
                max_flat=direct,route_count=len(ports),transition_lower=bound,
                candidate_subsets_at_equality=lo[1]*sum(v[1] for v in branches.values()),
                frozen_V2=frozen)

def original_quartet(q):
    return {str(i):list(q[i]) for i in SPECIAL}

def digest(r):
    return hashlib.sha256(json.dumps(r,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()

def finite_bounds(folder,read,sha):
    data=read(folder/'proof.json')
    val=read(folder/'validation.json')
    check(sha(folder/'proof.json')==val['proof_sha256'],'certificate hash')
    check(sha(folder/'routes_ramp.json')==val['board_sha256']==data['board_sha256'],'winner hash')
    sources=[]
    options=[{} for _ in range(1024)]
    for number,record in enumerate(data['inputs']):
        parent=(folder/record['directory']).resolve()
        filename=parent/record['file']
        h=sha(filename)
        status=read(parent/'validation.json')
        check(h==record['board_sha256']==status['board_sha256'] and status['experimental_geometry_pass'],
              ('source geometry or validation',number))
        routes=read(filename)['routes']
        check(sorted(r['route_id'] for r in routes)==list(range(1,1025)),('source coverage',number))
        total=0
        for r in routes:
            n=sum(p['kind']!='flat' for p in r['parts'])
            h_route=digest(r)
            opt=options[r['route_id']-1].setdefault(h_route,dict(sha256=h_route,lifts=n,sources=[]))
            opt['sources'].append(number)
            total+=n
        check(total==status['lifts']==record['lifts'],('source cost',number))
        sources.append(dict(input_index=number,source_from_result=record['directory']+'/'+record['file'],
                            transitions=total,length_mm=round(status['length_mm'],6),
                            same_height_events=status['same_plane_crossings'],sha256=h))
    domains=data['domains']
    check(len(domains)==1024 and len(sources)==24 and len({s['sha256'] for s in sources})==24,'input library')
    for i,row in enumerate(domains):
        check(len(row)==len(options[i]) and all(options[i][a['sha256']]==a for a in row)
              and len(set(a['sha256'] for a in row))==len(row),('domain mismatch',i))
    noptions=sum(map(len,domains))
    check(noptions==9427,'option count')
    selected=data['selected_indices']
    chosen=read(folder/'routes_ramp.json')['routes']
    check(len(selected)==len(chosen)==1024,'selected length')
    for i,k in enumerate(selected):
        check(0<=k<len(domains[i]) and chosen[i]['route_id']==i+1
              and digest(chosen[i])==domains[i][k]['sha256'],('winner mismatch',i))
    costs=[[q['lifts'] for q in row] for row in domains]
    optimistic=sum(min(row) for row in costs)
    incumbent=sum(costs[i][k] for i,k in enumerate(selected))
    check(optimistic==data['routewise_lower_bound'],'route-wise lower')
    check(len(data['rounds'])==1,'this audit applies to the frozen one-round certificate')
    stage=data['rounds'][0]
    check(stage['states']==1 and 'branch' not in stage['tree'],'expected root-only bound')
    edges=set()
    incompatible=defaultdict(lambda:defaultdict(set))
    for i,k,j,l,u,v in stage['witnesses']:
        check(0<=i<j<len(domains) and 0<=k<len(domains[i]) and 0<=l<len(domains[j])
              and u>=0 and v>=0,'witness indices')
        check(selected[i]!=k or selected[j]!=l,'selected pair is incompatible')
        edges.add((i,k,j,l))
        incompatible[i,k][j].add(l)
        incompatible[j,l][i].add(k)
    check(len(edges)==val['witnessed_conflicts']==62871,'recorded witnesses')
    # Iteratively remove an option if one other net has no compatible option left.
    alive=[set(range(len(opts))) for opts in domains]
    drops=[]
    while True:
        removed=[(i,k) for i,dom in enumerate(alive) for k in dom
                 if any(alive[j].issubset(bad) for j,bad in incompatible[i,k].items())]
        if not removed:break
        drops.append(len(removed))
        for i,k in removed:
            check(selected[i]!=k,'support pruning removed a chosen route')
            alive[i].remove(k)
    priced=stage['tree']['positive_prices']
    scale=stage['scale']
    check(type(scale)==int and scale>0,'price scale')
    price=Counter()
    for clause,p in priced:
        members=sorted(map(tuple,clause))
        check(len(set(members))==len(members)>0 and type(p)==int and p>0,'invalid price')
        for (i,k),(j,l) in combinations(members,2):
            check(i==j or (i,k,j,l) in edges,'unsupported clique')
        for i,k in members:
            check(0<=i<len(domains) and 0<=k<len(domains[i]),'clique index')
            price[i,k]+=p
    unpriced=sum(min(costs[i][k] for k in dom) for i,dom in enumerate(alive))
    subtotal=sum(min(scale*costs[i][k]+price[i,k] for k in dom) for i,dom in enumerate(alive))
    deduction=sum(p for c,p in priced)
    exact=-(-(subtotal-deduction)//scale)
    check(exact==incumbent==stage['tree']['lower']==data['lower_bound']==data['upper_bound']
          ==val['lifts']==1778,'bounds differ')
    hist=Counter(costs[i][k] for i,k in enumerate(selected))
    check(dict(hist)=={0:209,2:675,3:132,4:8},'transition histogram')
    changed=sum(0 not in domains[i][k]['sources'] for i,k in enumerate(selected))
    check(changed==val['changed_routes'],'changed route count')
    return sources, dict(raw_options=1024*len(sources), unique_by_net=noptions,selection_size=len(selected),
               witnessed_edges=len(edges),certified_with_original_replay='See geometry_verification.log',
               unpriced_bound_before_propagation=optimistic,propagation_removals=drops,
               unpriced_bound_after_propagation=unpriced,nonzero_clique_prices=len(priced),
               price_scale=scale,priced_minima_sum=subtotal,price_deduction=deduction,
               integer_lower=exact,selected_cost=incumbent,root_nodes=stage['states'],
               best_input=min(s['transitions'] for s in sources),changed_vs_first_input=changed,
               selected_histogram=dict(sorted(hist.items())),
               difference_to_general_bound=incumbent-1618,direct_deficit_cost=2*(215-hist[0]),
               excess_above_two=hist[3]+2*hist[4],board_sha256=val['board_sha256'],
               proof_sha256=val['proof_sha256'])
