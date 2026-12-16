"""Recompute v3 budgets from released component tables and route recipes, stdlib only.
No call to the authors' budget functions, optimizer, or optical solver.
"""
from bisect import bisect_left
from collections import Counter
from optical_sources import *

TERMS=('propagation','planar_bend','vertical_transition','skew_turn','through_ramp','long_ramp','crossing')
STATES=('n_proxy','n_unresolved','n_unconverged','n_converged','n_candidate')
RECIPE=V3/'01_geometry_extraction/route_recipes.csv.gz'
GATE=V3/'09_board_evaluation'
CEIL=MILP/'ceilings'
AUDIT=('variable_radius','Z1778','Z8204','Z2177','Z2188','O0','O1','O2','O3','R0','E2','P1779','Q1779','R4')
def reconcile(value,source,label):
    for k,v in value.items():
        if k not in source: continue
        if isinstance(v,str): check(v==source[k],(k,v,source[k]))
        else: near(v,source[k],label+': '+k)

def inputs():
    release=doc(DB/'release.json')
    gate=doc(GATE/'optical_gate.json')
    basis=doc(MILP/'basis.json')
    check(release['release_id']==gate['release']==basis['release']==identity(release['sha256'])==
          'e9629879503dfdd9ee49d91f2e7c95dfa7af3d15cdacd8f13f3315b8c0c18379','v3 release')
    for root,table in [(DB,release['sha256']),(V3,release['sources']),(V3,gate['sha256'])]:
        for src,ref in table.items(): check(record(root/src)==ref,'hash '+src)
    check(release['baseline_sha256']==basis['baseline_sha256']==record(ZERO/'routes_ramp.json'),'Z1778')
    for name,path in [('costs',MILP/'candidate_costs.csv'),('recipe',RECIPE),('proof',ZERO/'proof.json')]:
        check(record(path)==basis[name+'_sha256'],name)
    check(basis['gate_utc']==gate['utc']<basis['after_gate_utc'],'recorded sequence')
    check(release['alpha_db_cm']==.05 and basis['unit_db']==1e-9,'units')
    return release,basis

def crossing(catalog):
    nodes=rows(CROSS/'file_mode/node_validation.csv')
    f={s:{float(r['angle_deg']):float(r['through_db']) for r in nodes if r['scope']==s} for s in SCOPES}
    x=sorted(f['fund'])
    check(x==sorted(f['guided']) and len(x)==75,'angular support')
    events=defaultdict(dict)
    cost=Counter()
    counts=Counter()
    for r in stream(CROSS/'event_charges.csv.gz'):
        b=r['board']
        a,c=int(r['source']),int(r['neighbor'])
        e=events[b,r['event']]
        theta=float(r['charge_angle_deg'])
        check(a!=c and a not in e and x[0]<=theta<=x[-1],'invalid directed arm')
        e[a]=(c,theta)
        k=bisect_left(x,theta)
        l=x[k] if x[k]==theta else x[k-1]
        u=x[k]
        t=0. if l==u else (theta-l)/(u-l)
        for num,col in [(l,'left_deg'),(u,'right_deg'),(t,'fraction')]: near(num,r[col],col)
        counts[b,a]+=1
        for s in SCOPES:
            val=(1-t)*f[s][l]+t*f[s][u]
            near(val,r[s+'_db'],'angle interpolant')
            cost[b,a,s]+=val
    for pair in events.values():
        check(len(pair)==2 and all(pair[j]==(i,angle) for i,(j,angle) in pair.items()),'reciprocal arms')
    frozen=set()
    for r in stream(DB/'frozen_crossings.csv'):
        k=r['board'],int(r['route_id'])
        check(k not in catalog and int(r['events'])==counts[k],'crossing support')
        for s in SCOPES: near(cost[k+(s,)],r[s+'_db'],'route crossing sum')
        catalog[k]=r
        frozen.add(k)
    check(len(frozen)==5*N and counts.keys()<=frozen and len(events)==15616,'physical events')
    return len(events)

def recipe(r,catalog):
    b,i=r['board'],int(r['route_id'])
    p,v,a=[json.loads(r[k]) for k in ('planar_ids','vertical_ids','special')]
    check(len(v)+len(a)==int(r['lifts']) and len(p)==int(r['n_planar_blocks']),'recipe partition')
    parts=[('planar_bend',k) for k in p]+[('vertical_transition',k) for k in v]+a
    eve=0
    if (b,i) in catalog:
        check(catalog[b,i]['route_hash']==r['route_hash'],'crossing route hash')
        parts.append(('crossing',(b,i)))
        eve=int(catalog[b,i]['events'])
    for name,k in parts:
        check(catalog[k]['kind']=={'planar_bend':'planar_block','vertical_transition':'transition',
              'crossing':'frozen_crossings'}.get(name,name),'component kind')
    common=dict(route_hash=r['route_hash'],route_id=i,length_mm=float(r['length_mm']),lifts=int(r['lifts']),
                planar_blocks=len(p),vertical_transitions=len(v),spatial_parts=len(a),crossing_events=eve,
                n_charged=len(p)+len(v)+len(a)+eve,unknown_terms=0,variant=int(r['variant']),
                guarded_blocks=sum(catalog[k]['tier']=='scalar_M_guarded' for k in p),
                spatial_M_only=sum(catalog[k]['tier']=='M' for _,k in a))
    return common,parts

def price(common,parts,catalog,s):
    numbers={k+'_db':0. for k in TERMS}
    prop=numbers['propagation_db']=common['length_mm']/200.
    state=Counter()
    lower=upper=prop
    for name,k in parts:
        d=catalog[k]
        x,l,u=[float(d[s+y]) for y in ('_db','_lo_db','_hi_db')]
        check(l<=x<=u,'support')
        lower+=l
        upper+=u
        numbers[name+'_db']+=x
        state[d[s+'_status']]+=int(d['events']) if name=='crossing' else 1
    exposure=dict(n_proxy=state['engineering_proxy'],n_unresolved=state['unresolved']+state['unresolved_upper_charge'],
        n_unconverged=state['unconverged'],n_converged=state['converged_tested_grids'],n_candidate=state['candidate'])
    check(sum(exposure.values())==common['n_charged'],'component coverage')
    return dict(**common,**numbers,**exposure,scope=s,total_db=math.fsum(numbers.values()),lo_db=lower,hi_db=upper,
                stress_lo_with_alpha_db=lower-.2*prop,stress_hi_with_alpha_db=upper+.2*prop)

def hkey(r): return r['board'],int(r['index'] if r['board']=='LIB' else r['route_id'])

def priced(catalog,basis):
    values={}
    comps={}
    for raw in stream(RECIPE):
        k=hkey(raw)
        check(k not in values,'duplicate recipe')
        meta,parts=recipe(raw,catalog)
        values[k]={s:price(meta,parts,catalog,s) for s in SCOPES}
        comps[k]=[j for _,j in parts]
    check(len(values)==12*N+basis['candidates']==21715,'frozen recipes')
    used=set()
    for src in (V3/'per_route_loss.csv',MILP/'library_budgets.csv.gz'):
        for r in stream(src):
            k=hkey(r)
            reconcile(values[k][r['scope']],r,'recipe')
            used.add((k,r['scope']))
    check(len(used)==len(values)*2,'per-route coverage')
    guarded=coarse=0
    for j,r in enumerate(stream(MILP/'candidate_costs.csv')):
        q=values['LIB',j]
        fund=q['fund']
        v=dict(**fund,special=fund['spatial_parts'],unconverged=fund['n_unconverged'],unresolved=fund['n_unresolved'],
               fund_db=fund['total_db'],guided_db=q['guided']['total_db'],n_terms=fund['n_charged'],index=j,unknown=0)
        reconcile(v,r,'candidate')
        for key,col in [('fund_db','mean_cost_ndb'),('hi_db','upper_cost_ndb')]:
            check(round(float(r[key])*1e9)==int(r[col]),'integer scaling')
        guarded+=v['guarded_blocks']>0
        coarse+=v['spatial_M_only']>0
    check((j+1,guarded,coarse)==(basis['candidates'],basis['guarded'],basis['spatial_M_only']),'cost counts')
    return values,comps

def selections(values):
    selected=defaultdict(dict)
    for r in stream(MILP/'selection_map.csv.gz'):
        k=('LIB',int(r['index']))
        v=values[k]['fund']
        check((v['route_id'],v['variant'],v['route_hash'])==(int(r['route_id']),int(r['variant']),r['route_hash']),'selection')
        selected[r['board']][int(r['route_id'])]=k
    for b in {b for b,_ in values if b!='LIB'}:
        selected[b]={i:(b,i) for i in range(1,N+1)}
    check(len(selected)==85 and all(len(s)==N for s in selected.values()),'selection maps')
    extra=MILP/'robust32/R4'
    opts=doc(extra/'solution.json')['selected_indices']
    pos={(v['fund']['route_id'],v['fund']['variant']):k for k,v in values.items() if k[0]=='LIB'}
    check(len(opts)==N and len(pos)==9427,'R4 positions')
    selected['R4']={i:pos[i,t] for i,t in enumerate(opts,1)}
    for i in range(1,N+1):
        check(values['Z1778',i]['fund']['route_hash']==values[selected['O0'][i]]['fund']['route_hash'],'anchor')
    for src in (MILP/'per_route_loss.csv',CEIL/'per_route_loss.csv',extra/'per_route_loss.csv'):
        for r in stream(src):
            k=selected[r['board']][int(r['route_id'])]
            reconcile(values[k][r['scope']],r,'selected')
    return {b:[sel[i] for i in range(1,N+1)] for b,sel in sorted(selected.items())}

def board_total(b,s,q):
    def col(k): return [r[k] for r in q]
    losses=col('total_db')
    w=losses.index(max(losses))
    n=sum(col('crossing_events'))
    check(n%2==0,'arms')
    a=dict(board=b,scope=s,channels=N,lifts=sum(col('lifts')),crossings=n//2,mean_length_mm=mean(col('length_mm')),
           total_length_m=math.fsum(col('length_mm'))/1000,**stats(losses),min_db=min(losses),worst_route_id=w+1,
           mean_pressure_lo_db=mean(col('lo_db')),mean_pressure_hi_db=mean(col('hi_db')),
           n_routes_unconverged=sum(t>0 for t in col('n_unconverged')),n_routes_unresolved=sum(t>0 for t in col('n_unresolved')),
           n_terms=sum(col('n_charged')),n_vertical=sum(col('vertical_transitions')),n_planar=sum(col('planar_blocks')),
           n_spatial=sum(col('spatial_parts')),guarded_routes=sum(t>0 for t in col('guarded_blocks')),
           spatial_M_only_routes=sum(t>0 for t in col('spatial_M_only')))
    a['mean_through_power']=a.pop('mean_power')
    for k in STATES:a[k]=sum(col(k))
    for term in TERMS:a[term+'_mean_db']=mean(col(term+'_db'))
    return a

def contrast(a,b,s,summary,expressions,losses,catalog):
    left,right=summary[a,s],summary[b,s]
    dprop=left['propagation_mean_db']-right['propagation_mean_db']
    d=expressions[a].copy()
    d.subtract(expressions[b])
    lo=hi=val=dprop
    for k,t in d.items():
        if t==0: continue
        y,z,c=[float(catalog[k][s+j])*t/N for j in ('_lo_db','_hi_db','_db')]
        lo+=min(y,z)
        hi+=max(y,z)
        val+=c
    near(val,left['mean_db']-right['mean_db'],'net contrast')
    pairs=list(zip(losses[a,s],losses[b,s]))
    diffs=[r['total_db']-q['total_db'] for r,q in pairs]
    y=dict(left=a,right=b,scope=s,difference_db=val,shared_lo_db=lo,shared_hi_db=hi,net_keys=sum(t!=0 for t in d.values()),
           with_alpha_lo_db=lo-.2*abs(dprop),with_alpha_hi_db=hi+.2*abs(dprop),
           delta_p95_db=left['p95_db']-right['p95_db'],delta_p99_db=left['p99_db']-right['p99_db'],
           delta_max_db=left['max_db']-right['max_db'],mean_power_ratio_left_right=left['mean_through_power']/right['mean_through_power'],
           different_hashes=sum(r['route_hash']!=q['route_hash'] for r,q in pairs),
           n_better=sum(t< -1.e-9 for t in diffs),n_worse=sum(t>1.e-9 for t in diffs),median_delta_db=quantile(diffs,.5))
    for name in TERMS:y[name+'_difference_db']=left[name+'_mean_db']-right[name+'_mean_db']
    return y

def profiles(selected,values):
    table=rows(CEIL/'profile_costs.csv.gz')
    keys=list(table[0])[3:]
    check(len(keys)==22 and len(table)==9427,'profile dimensions')
    for j,row in enumerate(table):
        v=values['LIB',j]['fund']
        check(int(row['index'])==j and row['route_hash']==v['route_hash'],'profile map')
        near(float(row['v3'])/1e9,v['total_db'],'integer v3 profile',5.01e-10)
    numbers={}
    for r in rows(CEIL/'evaluation.csv'):
        b,p=r['board'],r['profile']
        costs=[int(table[i][p]) for _,i in selected[b]]
        mean_db=sum(costs)/(N*1e9)
        peak=max(costs)
        a=dict(board=b,profile=p,mean_db=mean_db,peak_db=peak/1e9,p95_db=quantile(costs,.95)/1e9,worst_id=costs.index(peak)+1)
        numbers[b,p]=a
        base=numbers['O0',p]
        a.update(delta_mean_db=mean_db-base['mean_db'],delta_peak_db=peak/1e9-base['peak_db'])
        for k in ['mean_db','peak_db','p95_db','delta_mean_db','delta_peak_db']:near(a[k],r[k],'integer scenario '+k,1.01e-9)
        check(a['worst_id']==int(r['worst_id']),'profile bottleneck')
    check(len(numbers)==22*12,'scenario coverage')
    write_csv('profiles_22.csv',numbers.values())
    return {b:dict(lower_mean=sum(numbers[b,p]['delta_mean_db']<0 for p in keys),
                   higher_peak=sum(numbers[b,p]['delta_peak_db']>0 for p in keys),
                   max_peak_increase_db=max(numbers[b,p]['delta_peak_db'] for p in keys)) for b in ('O1','O2','O3','R0')}

def whole(losses):
    items=[]
    distinct=set()
    for path in (V3/'06_physical_mechanism/whole/native_whole.csv',LOCAL/'supplement/whole_routes.csv'):
        for r in stream(path):
            b,i,s=r['board'],int(r['route_id']),r['scope']
            w=losses[b,s][i-1]
            total=w['total_db']
            near(total,r.get('v3_isolated_db',r.get('v3_db')),'whole reference')
            result=float(r['native_with_propagation_db'])
            near(result-total,r['BP_minus_sum_db'],'whole difference')
            distinct.add((b,i))
            items.append(dict(board=b,route_id=i,tier=r['tier'],scope=s,whole_db=result,additive_db=total,
                    difference_db=result-total,inside_local_range=w['lo_db']<=result<=w['hi_db']))
    check(len(items)==30 and len(distinct)==11,'whole-route coverage')
    write_csv('whole_route_checks.csv',items)
    return {'distinct_board_routes':len(distinct),'grid_records_per_scope':len(items)//2}

def constraints():
    robust=V3/'12_robustness'
    xt=rows(V3/'crosstalk_coverage.csv')
    check(all(int(x['directed_pairs'])==N*(N-1) and int(x['direct_native_resolved'])==0 and
              not x['direct_native_worst_db'] for x in xt),'XT unresolved')
    keep=['board','directed_pairs','within_screen','direct_native_resolved','parallel_partial_pairs']
    write_csv('xt_scope.csv',[{k:r[k] for k in keep} for r in xt])
    local=[r for r in stream(robust/'registration/local/summary.csv') if float(r['bump_um'])==.25 and float(r['support_mm'])==2.]
    for r in local:
        near(float(r['trial_gap_at_center_um']),50-2*float(r['bump_um']),'center spacing')
        check(int(r['simultaneous_shortfalls_at_least'])*2==int(r['distinct_disturbed_routes']),'disjoint pairs')
    write_csv('registration_example.csv',local)
    out=[]
    process={(r['board'],r['scenario']):r for r in stream(robust/'board/process_board_summary.csv') if r['scope']=='fund'}
    for r in stream(robust/'board/process_coverage.csv'):
        key=r['board'],r['scenario']
        complete=int(r['complete_routes'])==N
        check(int(r['complete_routes'])+int(r['omitted_routes'])==N and complete==(r['full_board_reported']=='True'),'process coverage')
        check((key in process)==complete,'full-board process table')
        out.append(dict(board=key[0],scenario=key[1],available=int(r['complete_routes']),missing=int(r['omitted_routes']),
                     mean_delta_db=process[key]['mean_change_db'] if complete else '',
                     peak_delta_db=process[key]['change_of_max_db'] if complete else ''))
    write_csv('process_scope.csv',out)
    return dict(xt_boards=len(xt),xt_resolved_per_board=0,process_complete=len(process),process_attempts=len(out))

def main():
    release,basis=inputs()
    catalog={r['id']:r for r in stream(DB/'library.csv')}
    check(len(catalog)==release['records']==13597,'catalog')
    events=crossing(catalog)
    values,comps=priced(catalog,basis)
    selected=selections(values)
    expressions={b:Counter(k for h in entries for k in comps[h]) for b,entries in selected.items()}
    losses={(b,s):[values[h][s] for h in entries] for b,entries in selected.items() for s in SCOPES}
    summary={k:board_total(*k,q) for k,q in losses.items()}
    archived=rows(V3/'board_comparison.csv')+rows(MILP/'all_statistics.csv')+[r for r in stream(MILP/'robust32/comparison.csv') if r['board']=='R4']
    check({(r['board'],r['scope']) for r in archived}==set(summary),'summary coverage')
    for r in archived: reconcile(summary[r['board'],r['scope']],r,'board')
    diffs={}
    for r in rows(GATE/'mean_contrasts.csv')+rows(MILP/'shared_pressure.csv'):
        a,b,s=r.get('board',r.get('left')),r.get('minus',r.get('right')),r['scope']
        d=contrast(a,b,s,summary,expressions,losses,catalog)
        diffs[a,b,s]=d
        reconcile(d,r,'contrast')
        if 'board' in r: near(d['difference_db'],r['baseline_minus_reference_db'],'historical contrast')
    for a,b in [('Z8204','variable_radius'),('Z2177','Z2188'),('O2','Z1778'),('O2','E2'),('R0','O0'),('R0','O2'),('Q1779','O0')]:
        for s in SCOPES: diffs[a,b,s]=contrast(a,b,s,summary,expressions,losses,catalog)
    for r in stream(MILP/'robust32/shared.csv'):
        a,b,s=r['left'],r['right'],r['scope']
        d=diffs[a,b,s]=contrast(a,b,s,summary,expressions,losses,catalog)
        for k,v in [('mean_change_db','difference_db'),('lo_mean_change_db','shared_lo_db'),('hi_mean_change_db','shared_hi_db')]:
            near(d[v],r[k],'R4 shared pressure')
    write_csv('v3_boards.csv',summary.values())
    write_csv('v3_contrasts.csv',diffs.values())
    write_csv('v3_route_totals.csv',(dict(board=b,route_id=q['route_id'],scope=s,total_db=q['total_db'],
        unconverged=q['n_unconverged'],unresolved=q['n_unresolved'],guarded_blocks=q['guarded_blocks'])
        for b in AUDIT for s in SCOPES for q in losses[b,s]))
    write_csv('unconverged_uses.csv',(dict(board=b,route_id=i,scope=s,part=k,kind=catalog[k]['kind'],
        tier=catalog[k].get('tier',''),db=catalog[k][s+'_db']) for b in AUDIT for i,key in enumerate(selected[b],1)
        for s in SCOPES for k in comps[key] if catalog[k][s+'_status']=='unconverged'))
    finish('budgets',dict(release=release['release_id'],physical_events=events,directed_arms=events*2,
           records=release['records'],recipes=len(values),scope_evaluations=len(values)*2,summary_rows=len(summary),
           contrasts=len(diffs),profiles=profiles(selected,values),whole_routes=whole(losses),coverage=constraints()))

if __name__=='__main__':main()
