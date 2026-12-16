"""Independent integer replay for selected v3 objectives. Python stdlib only.

Inputs are the archive's route hashes, conflict witnesses, objective tables,
integer cuts, branch decisions and leaf multipliers. Geometric validity of
the witness pairs is separately audited in the geometry supplement.
"""
from collections import Counter, deque
from functools import lru_cache
from itertools import combinations
from optical_sources import *

def natural(i):
    return type(i) is int and i>=0

def main():
    basis=doc(MILP/'basis.json')
    check(record(ZERO/'proof.json')==basis['proof_sha256']=='ba07754ba90c74519099e794993b133b79b7699eeff2ad7a3fe468f30234cc38','geometry proof')
    check(record(MILP/'candidate_costs.csv')==basis['costs_sha256']=='be15ca0bffd72a5a3d57a2545f57aa12c9b910e8e17b49527d2837e2e257f003','cost file')
    base=doc(ZERO/'proof.json')
    check(base['board_sha256']==record(ZERO/'routes_ramp.json')==basis['baseline_sha256'],'anchor')
    cost_rows=rows(MILP/'candidate_costs.csv')
    cost=[int(r['mean_cost_ndb']) for r in cost_rows]
    lifts=[int(r['lifts']) for r in cost_rows]
    guarded={j for j,r in enumerate(cost_rows) if int(r['guarded_blocks'])>0}
    groups=[]
    slot=[]
    bit=[]
    for i,group in enumerate(base['domains']):
        start=len(slot)
        groups.append(range(start,start+len(group)))
        for k,t in enumerate(group):
            j=start+k
            r=cost_rows[j]
            check((int(r['index']),int(r['route_id']),int(r['variant']),r['route_hash'],lifts[j])==
                  (j,i+1,k,t['sha256'],t['lifts']),'domain coordinates')
            check(float(r['fund_db'])>0 and round(float(r['fund_db'])*10**9)==cost[j] and int(r['unknown'])==0,'integer objective')
            slot.append(i)
            bit.append(1<<k)
    n=len(slot)
    check(len(groups)==N and len(guarded)==276 and n==len(cost)==9427,'catalogue dimensions')
    old=[g[k] for g,k in zip(groups,base['selected_indices'])]
    nominal_min=[min(map(cost.__getitem__,g)) for g in groups]
    peak=max(nominal_min)
    check(peak==1394420792 and nominal_min.index(peak)==609,'peak lower bound')
    write_csv('route610.csv',[dict(index=j,local_variant=int(cost_rows[j]['variant']),lifts=lifts[j],
              cost_ndb=cost[j],guarded=int(j in guarded),selected_O0=int(old[609]==j)) for j in groups[609]])

    # Each incoming rule says that all options in a second domain that
    # support candidate j have gone, so j may be deleted in the current node.
    edges=set()
    forbidden=[defaultdict(int) for _ in groups]
    for i,k,h,l,u,v in base['rounds'][0]['witnesses']:
        check(i<h and min(i,k,h,l)>=0,'witness numbering')
        j,t=groups[i][k],groups[h][l]
        edges.add((j,t))
        forbidden[h][j]|=bit[t]
        forbidden[i][t]|=bit[j]
    rules=[[(slot[j],bit[j],mask) for j,mask in d.items()] for d in forbidden]
    complete=[(1<<len(g))-1 for g in groups]
    def propagate(domain,modified):
        todo=deque(modified)
        while todo:
            i=todo.popleft()
            allowed=domain[i]
            if not allowed: return False
            for h,option,conflict in rules[i]:
                if not (allowed & ~conflict) and (domain[h] & option):
                    domain[h]^=option
                    todo.append(h)
        return True
    root=complete.copy()
    check(propagate(root,range(N)),'initial compatibility')
    @lru_cache(None)
    def implied_by(j):
        d=root.copy()
        d[slot[j]]&=bit[j]
        if not propagate(d,[slot[j]]):return (0,)*N
        return tuple(d)
    def clique(group,derived=False):
        check(group==sorted(set(group)) and all(natural(a) and a<n for a in group),'clique entries')
        for j,t in combinations(group,2):
            if slot[j]==slot[t]:continue
            if (j,t) in edges:
                if not derived:covered.add((j,t))
            else:
                check(derived and (not (implied_by(j)[slot[t]]&bit[t]) or not (implied_by(t)[slot[j]]&bit[j])),'unproven edge')
        return dict.fromkeys(group,1),1
    covered=set()
    basic=[clique(c) for c in doc(MILP/'cliques.json.gz')]
    check(covered==edges and len(edges)==62871 and len(basic)==15438,'clique coverage')
    basic.extend((dict.fromkeys(g,1),1) for g in groups)

    scenario=MILP/'ceilings'
    spec=doc(scenario/'spec.json')
    def load_table(path,sha256):
        check(record(path)==sha256,'profile table hash')
        table=rows(path)
        check(len(table)==n and all(int(t['index'])==j and t['route_hash']==cost_rows[j]['route_hash'] for j,t in enumerate(table)),'profile mapping')
        return table
    profiles=load_table(scenario/'profile_costs.csv.gz',spec['inputs_sha256'])
    check([int(r['v3']) for r in profiles]==cost and len(spec['profiles'])==22,'v3 profile')
    @lru_cache(None)
    def ceiling(tag):
        cfg=spec['groups'][tag]
        keys=spec['profiles']
        if tag=='R2':keys=[k for k in keys if k.startswith('h28w_') or k in ('v3','h28w','s28w','dynamic_U')]
        tops=[max(int(profiles[j][k]) for j in old) for k in keys]
        check(keys==cfg['cases'] and cfg['ceilings_ndb']==tops,'profile maxima')
        excess=[max(int(t[k])-z for k,z in zip(keys,tops)) for t in profiles]
        delta=0
        if tag=='R1':
            delta=max(min(excess[j] for j in g if cost[j]<=peak) for g in groups)
            check(delta==22490048,'minimum peak penalty')
        check(delta==cfg['delta_ndb'],'scenario slack')
        excluded={j for j,x in enumerate(excess) if x>delta or (tag=='R1' and cost[j]>peak)}
        if tag=='R3':
            path=scenario/'process_filter.json'
            check(record(path)==cfg['local_filter_sha256'],'local filter')
            filt=doc(path)
            table=load_table(scenario/'process_costs.csv.gz',filt['values_sha256'])
            excluded.update(guarded)
            for k,z in zip(filt['scenarios'],filt['maxima_ndb']):
                check(max(int(table[j][k]) for j in old)==z,'process ceiling')
                excluded.update(j for j,r in enumerate(table) if not r[k] or int(r[k])>z)
        check(sorted(excluded)==cfg['dropped'],'excluded candidates')
        lower=[min(cost[j] for j in g if j not in excluded) for g in groups]
        check(max(lower)==cfg['routewise_lower_max_ndb']==lower[cfg['binding_net']-1],'ceiling bottleneck')
        return excluded

    def replay(tag):
        folder=MILP/tag
        solution=doc(folder/'solution.json')
        validation=doc(folder/'validation.json')
        check(solution['source_sha256']==basis['costs_sha256'] and solution['proof_sha256']==basis['proof_sha256'],'solution provenance')
        check(record(folder/'solution.json')==validation['solution_sha256'] and validation['experimental_geometry_pass'] and
            validation['routes']==N and validation['same_plane_crossings']==validation['clearance']['violations']==0 and
            validation['clearance']['pass_'] and validation['min_3d_radius_mm']>=15-1.e-7,'archived validation')
        ix=solution['selected_indices']
        check(len(ix)==N and all(natural(k) for k in ix),'one variant per route')
        selected=[g[k] for g,k in zip(groups,ix)]
        pick=set(selected)
        check(len(pick)==N and not any(j in pick and t in pick for j,t in edges),'selection vs pair witnesses')
        routes=doc(folder/'routes_ramp.json')['routes']
        check(record(folder/'routes_ramp.json')==validation['board_sha256'] and len(routes)==N,'materialized board hash')
        for path,j in zip(routes,selected):
            check(identity(path)==cost_rows[j]['route_hash'],'materialized candidate hash')
        upper=sum(cost[j] for j in pick)
        maximum=max(cost[j] for j in pick)
        changes=sum(j!=t for j,t in zip(selected,old))
        used=sum(lifts[j] for j in pick)
        s=solution['statistics']
        check((used,upper,maximum,changes,len(pick&guarded))==(s['lifts'],s['sum_ndb'],s['max_ndb'],s['changed'],s['guarded_routes']),'selected statistics')
        result=dict(tag=tag,lifts=used,changed=changes,guarded_routes=len(pick&guarded),peak_ndb=maximum,
                 selected_sum_ndb=upper,mean_after_rounding_db=upper/(N*10**9),cap='',peak_cap_ndb='',admissible_columns='',
                 proved_sum_lower_ndb='',gap_ndb='',cuts='',implied_cliques='',states='',priced_leaves='',board_sha256=validation['board_sha256'])
        if tag=='O0':
            check(selected==old and validation['board_sha256']==base['board_sha256'] and used==1778,'anchor replay')
            return result
        cfg=solution['spec']
        cap=1778 if tag.startswith('R') or tag in ('O1','O2','E1','E2') else 1779 if tag in ('P1779','Q1779') else None
        threshold=peak if tag in ('O2','O4','E2','Q1779','R1') else None
        restricted=tag.startswith('E') or tag=='R3'
        excluded=guarded if restricted else set()
        if tag.startswith('R'):
            check(cfg==spec['groups'][tag],'ceiling specification')
            excluded=ceiling(tag)
        check((cfg['tag'],cfg['cap'],cfg['threshold'],cfg['full_planar_F'],cfg['cost'])==(tag,cap,threshold,restricted,'mean_cost_ndb'),'objective')
        check(upper==solution['integer_sum'] and (cap is None or used<=cap) and (threshold is None or maximum==peak),'upper bound')
        if tag=='O3':check(maximum==peak,'O3 simultaneous attainment')
        allowed=[sum(bit[j] for j in g if j not in excluded and (threshold is None or cost[j]<=threshold)) for g in groups]
        check(all(allowed[slot[j]]&bit[j] for j in pick),'admissible choices')
        allowed_count=sum(mask.bit_count() for mask in allowed)
        cert=doc(folder/'bound.json.gz')
        check(cert['tag']==tag and cert['solution_sha256']==validation['solution_sha256'] and
            cert['cliques_sha256']==record(MILP/'cliques.json.gz'),'lower bound provenance')
        scale=cert['price_scale']
        check(natural(scale) and scale>0,'price denominator')
        matrix=basic.copy()
        if cap is not None:matrix.append((dict(enumerate(lifts)),cap))
        check(len(matrix)==cert['base_rows'],'constraint count')
        implied=0
        for divisor,source in cert['cg']:
            if divisor==0:
                implied+=1
                matrix.append(clique(source,derived=True))
                continue
            check(natural(divisor) and divisor>1 and source,'cut divisor')
            a=Counter()
            rhs=0
            for k,w in source:
                check(natural(k) and k<len(matrix) and natural(w) and w,'cut multiplier')
                row,limit=matrix[k]
                rhs+=w*limit
                for j,t in row.items():a[j]+=w*t
            matrix.append(({j:t//divisor for j,t in a.items() if t>=divisor},rhs//divisor))
        for a,b in matrix[len(basic):]:
            check(sum(t for j,t in a.items() if j in pick)<=b,'selected vs derived inequalities')
        visits=Counter()
        def bound(tree,dom,changed):
            if not propagate(dom,changed):
                check(tree.get('infeasible')=='arc consistency','empty route domain')
                return math.inf
            visits['states']+=1
            if 'split' in tree:
                j=tree['split']
                check(natural(j) and j<n,'split index')
                i=slot[j]
                check(dom[i]&bit[j] and dom[i].bit_count()>1,'real partition')
                yes=dom.copy()
                yes[i]=bit[j]
                dom[i]^=bit[j]
                return min(bound(tree['yes'],yes,[i]),bound(tree['no'],dom,[i]))
            separated=tree.get('infeasible')=='positive separation'
            adjusted=[0]*n if separated else [x*scale for x in cost]
            lagrangian=0
            for k,w in tree['prices']:
                check(natural(k) and k<len(matrix) and natural(w) and w,'dual multiplier')
                row,limit=matrix[k]
                lagrangian-=limit*w
                for j,t in row.items():adjusted[j]+=t*w
            for g,mask in zip(groups,dom):
                lagrangian+=min(adjusted[j] for j in g if mask&bit[j])
            lower=-((-lagrangian)//scale)
            check(lower==tree['lower'],'integer leaf bound')
            if separated:
                check(lower>0,'infeasible branch')
                return math.inf
            check('infeasible' not in tree,'unknown certificate node')
            visits['leaves']+=1
            return lower
        lower=bound(cert['tree'],allowed,range(N))
        check(lower==upper and visits['states']==cert['states'],'matching lower bound')
        result.update(cap=cap or '',peak_cap_ndb=threshold or '',admissible_columns=allowed_count,proved_sum_lower_ndb=lower,
                      gap_ndb=upper-lower,cuts=len(cert['cg'])-implied,implied_cliques=implied,
                      states=visits['states'],priced_leaves=visits['leaves'])
        return result
    tags=('O0','O1','O2','O3','O4','E1','E2','P1779','Q1779','R0','R1','R2','R3')
    results=[replay(name) for name in tags]
    write_csv('integer_certificates.csv',results)
    finish('certificates',dict(routes=N,candidates=n,guarded_candidates=len(guarded),conflicting_pairs=len(edges),
         conflict_cliques=len(basic)-N,peak_lower_ndb=peak,peak_binding_route=nominal_min.index(peak)+1,
         materialized_boards=list(tags),sum_proofs=len(tags)-1,integer_gaps_ndb=[t['gap_ndb'] for t in results[1:]]))

if __name__=='__main__':main()
