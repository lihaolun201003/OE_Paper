"""Recalculate component checks from archived field reductions and raw-endpoint replay.
The local status test is deterministic. A small change is not a confidence interval."""
from collections import Counter
from optical_sources import *

EPS=.005
LEVELS='CMFUXZ'
KIND=('skew_turn','through_ramp','long_ramp')
CONTROL=('wide','tbc','pml','pml5','pml75','pmlWide','ftbc','ports','shift','repeat')

def paired_endpoints():
    entries={}
    for e in stream(OUTPUT/'native_endpoints.csv'):
        key=e['group'],e['identifier'],e['tier']
        check(key not in entries,'duplicate native pair')
        for s in ['fund','guided','window']:
            a=float(e[s+'_device_out'])/float(e[s+'_reference_out'])
            if e['group']=='vertical':
                a*=float(e[s+'_reference_in'])/float(e[s+'_device_in'])
            near(-10*math.log10(a),e[s+'_db'],'archived raw endpoint dB')
        entries[key]=e
    check(len(entries)==808,'endpoint count')
    return entries

def grid(entries):
    launch={q['style']:q for q in stream(GRID/'excitation_tests.csv')}
    check(launch['standard']['sha']==launch['odd']['sha']==launch['gauss']['sha'],'legacy launch diagnostic')
    check(float(launch['cmd']['field0'])>.99999 and float(launch['cmd_odd']['field1'])>.99999,'global launch diagnostic')
    beam={(r['id'],r['tier']):r for r in stream(LOCAL/'beam_pairs.csv')}
    by_scope=defaultdict(list)
    uid={}
    for r in stream(V3/'numerical_convergence.csv'):
        sid,scope=r['id'],r['scope']
        main=[t for t in LEVELS if (sid,t) in beam]
        check('M' in main,'missing medium mesh')
        def power(t): return float(entries['frame',sid,t][scope+'_db'])
        for t in main: near(power(t),r['bpm_'+t+'_db'],'native grid level dB')
        a=power(main[-1])
        near(a,r['value_db'],'adopted mesh dB')
        check(main[-1]==r['adopted_tier'],'finest tier')
        def step(l,h):
            if l not in main or h not in main: return None
            dv=abs(power(h)-power(l))
            near(dv,r[l+h+'_abs_db'],'successive grid step dB')
            return dv
        mf,fu,ux,xz=[step(l,h) for l,h in ('MF','FU','UX','XZ')]
        errors=[x for x in [mf,fu,ux,xz] if x is not None]
        if len(main)>1: errors.append(abs(power(main[-2])-power(main[-1])))
        worst=max(errors+[0.])
        def q(t,k): return float(beam[sid,t][k])
        proj=max(abs(q(t,'normalized_shape_'+scope+'_db')) for t in main)
        plane=max(q(t,'monitor_shift_'+scope+'_db') for t in main)
        meter=max(proj,plane)
        excess=max(max(q(t,'max_power_excess'),q(t,'peak_window')-1) for t in main)
        controls=[abs(power(t)-power('wide' if t=='pmlWide' else 'M')) for t in CONTROL if (sid,t) in beam]
        spread=max([meter]+controls)
        near(spread,r['max_same_grid_control_db'],'grid control dB')
        near(excess,r['max_power_excess'],'power excess')
        if a<=meter: state='unresolved'
        elif excess>5e-4 or spread>EPS or worst>EPS: state='unconverged'
        elif set('CMFU')<=set(main): state='converged_tested_grids'
        else: state='candidate'
        check(state==r['status'],'status mismatch '+sid+' '+scope)
        cross=abs(a-float(r['scalar_F_db']))
        near(cross,r['fft_cross_difference_db'],'independent scalar disagreement dB')
        rec=dict(id=sid,scope=scope,kind=r['kind'],priority=r['priority']=='True',available=''.join(main),
                 adopted_db=a,MF_db=mf,FU_db=fu,UX_db=ux,max_test_db=spread,fft_difference_db=cross,status=state)
        uid[sid,scope]=rec
        by_scope[scope].append(rec)
    check(len(uid)==398,'component diagnostics')
    outputs=[]; steps=[]
    for s,values in by_scope.items():
        for key,group in [('priority',lambda x:x['priority']),('real',lambda x:x['kind'] in KIND),
                          ('traditional',lambda x:x['kind']=='traditional'),
                          ('real_and_controls',lambda x:x['kind'] in KIND+('traditional',)),
                          ('planar_anchors',lambda x:x['kind']=='planar_anchor'),
                          ('vertical_frame_anchors',lambda x:x['kind']=='vertical_anchor')]:
            subset=[x for x in values if group(x)]
            states=Counter(x['status'] for x in subset)
            outputs.append(dict(scope=s,set=key,n=len(subset),**{'n_'+g:sum(g in x['available'] for x in subset) for g in LEVELS},
                                **{k:states[k] for k in ['converged_tested_grids','candidate','unconverged','unresolved']}))
            for t in ['MF_db','FU_db','UX_db','max_test_db','fft_difference_db']:
                available=[x for x in subset if x[t] is not None]
                if not available:continue
                worst=max(available,key=lambda x:x[t])
                steps.append(dict(scope=s,set=key,metric=t,n=len(available),within_005=sum(x[t]<=EPS for x in available),
                                  max_abs_db=worst[t],worst_id=worst['id'],median_abs_db=quantile([x[t] for x in available],.5)))
    write_csv('grid_counts.csv',outputs)
    write_csv('grid_differences.csv',steps)
    write_csv('grid_components.csv',uid.values())
    return uid,outputs

def component_library(entries,grids):
    archive={r['id']:r for r in stream(DB/'library.csv')}
    cats=Counter((r['kind'],r['tier']) for r in archive.values())
    check(len(archive)==13597 and cats['planar_block','scalar_M_guarded']==257,'v3 component inventory')
    for r in archive.values():
        for s in SCOPES:
            cost=float(r[s+'_db'])
            check(0<=float(r[s+'_lo_db'])<=cost<=float(r[s+'_hi_db']),'cost envelope')
            if r['kind'] in KIND:
                sid=r['id']
                near(cost,grids[sid,s]['adopted_db'],'spatial charge dB')
                check(r[s+'_status']==grids[sid,s]['status'],'spatial status')
    bends=[]; planar=defaultdict(list)
    for r in stream(GRID/'planar_checks.csv'):
        key,s=r['group_id'],r['scope']
        if r['anchor']=='True':
            bends.append({k:r[k] for k in ['group_id','scope','arc_mm','R_min_mm','n_arcs','scalar_F_db','scalar_M_db','BPM_M_isolated_db','BPM_U_isolated_db']})
            continue
        v=archive[key]
        tagged=v['tier']=='scalar_M_guarded'
        check(tagged==(not r['scalar_F_db']),'missing planar fine result')
        near(v[s+'_db'],v[s+'_hi_db'] if tagged else r['scalar_F_db'],'planar pricing dB')
        check(v[s+'_status']==r['status'],'planar validity')
        if not tagged: near(float(r['scalar_F_db'])-float(r['scalar_M_db']),r['F_minus_M_db'],'scalar F minus M dB')
        planar[s,r['family']].append((r,tagged))
    out=[]
    for (s,b),rr in sorted(planar.items()):
        ag=[abs(float(q['F_minus_M_db'])) for q,f in rr if not f]
        out.append(dict(scope=s,family=b,n=len(rr),n_F=len(ag),n_guarded=len(rr)-len(ag),
                        n_unresolved=sum(q['status']=='unresolved' for q,f in rr),n_over_005=sum(x>EPS for x in ag),
                        median_FM_db=quantile(ag,.5),max_FM_db=max(ag)))
    write_csv('planar_by_family.csv',out)
    write_csv('planar_R15_anchors.csv',bends)
    vertical=[]
    for q in stream(GRID/'vertical_reconciliation.csv'):
        idx,s=q['id'],q['scope']
        nominal=float(entries['vertical',idx,'Cartesian'][s+'_db'])
        near(nominal,q['lab_db'],'Cartesian monitor dB')
        near(nominal,archive[idx][s+'_db'],'Cartesian charge dB')
        near(q['frame_db'],grids[idx,s]['adopted_db'],'moving-frame vertical dB')
        gap=abs(nominal-float(q['frame_db']))
        controls=[abs(nominal-y) for y in json.loads(q['additional_lab_db'])]
        ds=max(controls+[float(q['monitor_or_projection_db']),float(q['prior_stress_db']),gap,.0005])
        state='candidate' if ds<=EPS and grids[idx,s]['status']!='unconverged' else 'unconverged'
        check(state==q['status']==archive[idx][s+'_status'],'vertical classification')
        vertical.append(dict(height_um=int(idx[1:]),scope=s,v3_Cartesian_db=nominal,
                             v1_historical_db=q['previous_v1_db'],frame_db=q['frame_db'],frame_max_control_db=grids[idx,s]['max_test_db'],
                             interval_lo_db=archive[idx][s+'_lo_db'],interval_hi_db=archive[idx][s+'_hi_db'],status=state))
    write_csv('vertical_R15.csv',vertical)
    return out

def angular(entries):
    nodes=rows(CROSS/'file_mode/node_validation.csv')
    paired=rows(CROSS/'file_mode/bpm_native.csv')
    for r in paired:
        check(entries['crossing',r['angle_deg'],r['tier']]['device_monitor_sha256']==r['monitor_sha256'],'crossing input hash')
    summary=[]; node_table=[]
    for s in SCOPES:
        subset=sorted([q for q in nodes if q['scope']==s],key=lambda r:float(r['angle_deg']))
        theta=[float(r['angle_deg']) for r in subset]
        check(len(theta)==len(set(theta))==75 and min(theta)==5 and max(theta)==90,'angular knots')
        cost=[float(q['through_db']) for q in subset]
        by_bin=defaultdict(list)
        for i,q in enumerate(subset):
            for g in ('M','F','U','pad','lead'):
                if not q[g+'_db']: continue
                value=entries['crossing',q['angle_deg'],g][s+'_db']
                near(value,q[g+'_db'],'crossing charge dB')
            near(cost[i],q['F_db'],'nominal crossing F dB')
            held=None
            if i%2:
                w=(theta[i]-theta[i-1])/(theta[i+1]-theta[i-1])
                held=abs(cost[i-1]*(1-w)+cost[i+1]*w-cost[i])
            row=dict(angle_deg=theta[i],scope=s,bucket=q['bucket'],M_db=q['M_db'],F_db=cost[i],U_db=q['U_db'],
                     abs_MF_db=abs(float(q['M_db'])-cost[i]),abs_holdout_db=held,
                     max_observed_control_db=q['control_range_from_F_db'],width_db=q['width_db'])
            by_bin[q['bucket']].append(row)
            node_table.append(row)
        for bucket,rr in by_bin.items():
            errors=[q['abs_holdout_db'] for q in rr if q['abs_holdout_db'] is not None]
            summary.append(dict(scope=s,bucket=bucket,n=len(rr),n_U=sum(bool(q['U_db']) for q in rr),n_held=len(errors),
                                max_abs_MF_db=max(q['abs_MF_db'] for q in rr),max_abs_holdout_db=max(errors),
                                holdout_rmse_db=math.sqrt(mean([x*x for x in errors])),node_width_db=rr[0]['width_db']))
    ref={(r['scope'],r['angle_group']):r for r in stream(CROSS/'file_mode/validation_summary.csv')}
    for q in summary:
        r=ref[q['scope'],q['bucket']]
        near(q['max_abs_MF_db'],r['max_MF_db'],'crossing max MF dB')
        near(q['max_abs_holdout_db'],r['max_held_out_db'],'crossing held-out dB')
        near(q['holdout_rmse_db'],r['rmse_db'],'crossing hold-out RMSE dB')
    write_csv('crossing_nodes.csv',node_table)
    write_csv('crossing_grid.csv',summary)
    fw=[]
    for q in stream(CROSS/'fullwave_file/fullwave_through.csv'):
        if q['mode']!='tm' or q['observable']!='fund_pair' or q['port']!='P2' or float(q['distance_um'])!=10:continue
        a=float(q['angle_deg'])
        il=-10*math.log10(float(q['pair_ratio'])/float(q['ref_ratio']))
        near(il,q['relative_db'],'FullWAVE file injection diagnostic dB')
        bpm=next(float(r['F_db']) for r in node_table if r['scope']=='fund' and r['angle_deg']==a)
        fw.append(dict(angle_deg=a,grid_um=q['grid_um'],full_y=q['full_y'],FW_fund_pair_db=il,BPM_F_db=bpm,FW_minus_BPM_db=il-bpm))
    write_csv('crossing_fullwave_file.csv',fw)
    clusters=rows(CROSS/'actual_positions/clusters/summary.csv')
    diagnostic={}
    for scope in SCOPES:
        a=[r for r in clusters if r['scope']==scope]
        for q in a:
            near(q['adopted_db'],q[q['finest']+'0_db'],'cluster reported tier dB')
        diagnostic[scope]=dict(clusters=len(a),above_005=sum(float(r['adopted_db'])>EPS for r in a),
                               below_minus_005=sum(float(r['adopted_db'])< -EPS for r in a),
                               channel_699={r['board']:float(r['adopted_db']) for r in a if int(r['source'])==699})
    curve=next(q for q in stream(CROSS/'curvature_panel/native/response.csv') if q['tag']=='jG4_29a' and float(q['dx'])==.25)
    near(float(curve['fund_arc_db'])-float(curve['fund_tangent_db']),curve['fund_delta_db'],'curvature example dB')
    diagnostic['shape_example']={k:float(curve[k]) for k in ['incident','angle_deg','fund_arc_db','fund_tangent_db','fund_delta_db']}
    return diagnostic

def matched(entries,grid):
    result=[]; metrics={}
    for scope in SCOPES:
        rows_to_compare=[q for q in stream(V3/'14_tables/local_pairs.csv') if q['grid']=='observed' and q['scope']==scope]
        check(len(rows_to_compare)==11,'matched count')
        for q in rows_to_compare:
            a,b=q['traditional_id'],q['installed_id']
            common=set(grid[a,scope]['available'])&set(grid[b,scope]['available'])
            t=max(common,key=LEVELS.index)
            check(t==q['compared_tier'],'paired grid identity')
            old=float(entries['frame',a,t][scope+'_db'])
            new=float(entries['frame',b,t][scope+'_db'])
            near(old,q['traditional_db'],'paired traditional dB')
            near(new,q['spatial_db'],'paired spatial dB')
            near(new-old,q['delta_db'],'paired delta dB')
            result.append(dict(route=int(q['route_id']),scope=scope,common=t,traditional_db=old,installed_db=new,
                               delta_db=new-old,propagation_delta_db=float(q['propagation_delta_db']),
                               traditional_status=grid[a,scope]['status'],installed_status=grid[b,scope]['status']))
        both=[q for q in result if q['scope']==scope]
        strict=[q for q in both if all(q[t]=='converged_tested_grids' for t in ('traditional_status','installed_status'))]
        for label,subset in [('all',both),('both_pass_screen',strict)]:
            metrics[scope+'_'+label]=dict(n=len(subset),improved=sum(q['delta_db']<0 for q in subset),
                worse_ids=[q['route'] for q in subset if q['delta_db']>0],
                traditional_db=mean([q['traditional_db'] for q in subset]),installed_db=mean([q['installed_db'] for q in subset]),
                delta_db=mean([q['delta_db'] for q in subset]),
                sum_including_length_over_1024_db=math.fsum(q['delta_db']+q['propagation_delta_db'] for q in subset)/N)
    write_csv('matched_turns.csv',result)
    return metrics

def main():
    for f in ['numerics.py','build_db.py','lab.py','postbeam.py','cross_final.py','cross_verified.py','real_tables.py']:
        record(V3/'scripts'/f)
    for f in [GRID/'README.md',V3/'02_native_rsoft_models/README.md',CROSS/'README.md',V3/'08_optical_database_v3/README.md']: record(f)
    e=paired_endpoints()
    g,coverage=grid(e)
    planar=component_library(e,g)
    interaction=angular(e)
    paired=matched(e,g)
    finish('components',dict(n_component_grades=len(g),matched_turns=paired,angular_diagnostics=interaction,
           default_launch_overlap=float(next(r['monitor0'] for r in stream(GRID/'excitation_tests.csv') if r['style']=='standard'))))
if __name__=='__main__': main()
