"""Read-only analysis of archived routing runs. See README.md for input roots.

By default results are recomputed and checked against the files in this folder.
Use --write to regenerate tables. No search, optimization or optical solve is run.
"""
import argparse, csv, hashlib, io, json, sys, statistics
from pathlib import Path
from collections import Counter, defaultdict
from itertools import combinations
sys.dont_write_bytecode=True
from curve_metrics import board_metrics, check
import certificate_audit as cert

HERE=Path(__file__).resolve().parent
DEFAULT_WORKTREE=Path.home()/'.codex/worktrees/sp3d/1217-report-materials'
OPTICAL='experiments/RSoft_SPATIAL_BEND_LOSS_AND_OPTIMAL_ROUTING_1024/11_loss_aware_milp'

def run(argv=None):
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--project',type=Path,default=HERE.parents[2],help='Graduation Project root')
    ap.add_argument('--spatial-dir',type=Path,default=DEFAULT_WORKTREE/OPTICAL,help='11_loss_aware_milp folder')
    ap.add_argument('--write',action='store_true',help='Regenerate the evidence tables in the script folder')
    args=ap.parse_args(argv)
    project=args.project.resolve()
    optical=args.spatial_dir.resolve()
    raw=project/'OpticalWaveguideRouter2D'
    cold=raw/'experiments/COLD_START_20_HEIGHT_1024'
    nc=cold/'04_initial_3d_and_e5_repair/nonc4_programme'
    g4=cold/'10_best_valid'
    arc=raw/'experiments/20H_G4_MULTI_ARC_ABLATION_FINAL_1024'
    variable=project/'1217-report-materials/experiments/variable_bend_radius_1024'
    bank=project/'LOSS_AWARE_NATIVE_3D_ROUTING_1024'
    zero=project/'experiments/zero_crossing_1024'
    turns=project/'experiments/direct_8204'
    optimize=project/'experiments/optimize_1024'
    inputs={}
    def name(f):
        if f.is_relative_to(optical):
            return '@spatial/'+f.relative_to(optical).as_posix()
        if f.is_relative_to(HERE):
            return '@here/'+f.relative_to(HERE).as_posix()
        return f.relative_to(project).as_posix()
    def content(f):
        data=f.read_bytes()
        h=hashlib.sha256(data).hexdigest()
        if f in inputs:
            check(inputs[f][0]==h,'file changed during audit '+name(f))
        inputs[f]=h,len(data)
        return data
    def sha(f):
        if f not in inputs:
            content(f)
        return inputs[f][0]
    def read(f):
        return json.loads(content(f).decode('utf-8-sig'))
    def table(f):
        return list(csv.DictReader(io.StringIO(content(f).decode('utf-8-sig'))))

    ports={int(r['route_id']):r for r in table(g4/'assignment_1024.csv')}
    source=raw/'outputs/manual_c4_new_connectivity/NEW_MANUAL_CSV_1024_FULL_CAMPAIGN/inputs/connectivity_1024.csv'
    check(sha(source)=='a4c9333742e46dbd3531b35ede0aa411c493515a2e57c33f8c30af06224f5dd1','port table hash')
    records=table(source)
    check(sorted(int(r['route_id']) for r in records)==sorted(ports)==list(range(1,1025)),'port count')
    used=set()
    for r in records:
        p=ports[int(r['route_id'])]
        check(p['relation']==r['relation'],'relationship')
        for e in ('source','target'):
            label=':'.join(r[e+'_'+k] for k in ('connector','row','column'))
            check(label==p[e+'_endpoint'] and p[e+'_side']==r[e+'_side'],'endpoint ID')
            used.add(label)
    check(len(used)==2048,'duplicate physical port')
    rules=read(g4/'process_rules.json')
    check(sorted(round(z*1000) for z in rules['plane_heights_mm'].values())==list(range(-325,626,50)),
          'platform list')

    layouts=[]
    levels=[]
    per_route=[]
    transitions=[]
    crosscheck=[]
    def measure(id,series,role,f,ref,status):
        routes=read(f)['routes']
        totals,rows,events=board_metrics(routes,ports)
        check(totals['route_incidence']==2*totals['same_height_events'],'event accounting')
        layouts.append(dict(layout=id,series=series,role=role,**totals,validation_evidence=status,
                            geometry=name(f),evidence=name(ref),sha256=sha(f)))
        by_z=Counter(e[0] for e in events)
        by_n=Counter(r['transitions'] for r in rows.values())
        levels.extend(dict(layout=id,z_um=z,events=by_z[z]) for z in range(-325,626,50))
        transitions.extend(dict(layout=id,transitions=k,routes=by_n[k]) for k in sorted(by_n))
        for i in sorted(rows):
            q=rows[i].copy()
            q['length_mm']=round(q['length_mm'],8)
            per_route.append(dict(layout=id,**q))
        return totals,events
    def compare_counts(t,v):
        for ours,theirs in [('same_height_events','same_plane_crossings'),('unordered_pairs','same_plane_crossing_pairs'),
                ('transitions','transitions'),('flat_routes','direct_routes'),('routed','routed'),('failed','failed')]:
            if theirs in v:
                check(t[ours]==v[theirs],(ours,t[ours],v[theirs]))
        if 'total_length_mm' in v:
            check(abs(t['length_mm']-v['total_length_mm'])<=2e-5,'board length')
    def compare_events(id,events,f):
        data=sorted((round(float(r['z_mm'])*1000),*sorted((int(r['route_a']),int(r['route_b']))),
                     float(r['x_mm']),float(r['y_mm']),float(r['angle_deg'])) for r in table(f))
        recomputed=sorted(events)
        check(len(recomputed)==len(data),'event length')
        check(all(a[:3]==b[:3] for a,b in zip(data,recomputed)),'event IDs')
        errors=[max(abs(a[k]-b[k]) for a,b in zip(data,recomputed)) for k in range(3,6)]
        check(max(errors)<1e-6,('event disagreement',id,errors))
        crosscheck.append(dict(layout=id,events=len(data),matched_route_ids_and_levels=len(data),
                           max_abs_x_error_mm=f'{errors[0]:.3e}',max_abs_y_error_mm=f'{errors[1]:.3e}',
                           max_abs_angle_error_deg=f'{errors[2]:.3e}',events_csv=name(f)))
    def old(id,series,role,folder,ref=None):
        f=folder/'routes_l3d.json'
        ref=ref or folder/'validation/validation.json'
        validation=read(ref)
        check(validation['routes_file_sha256']==sha(f) and validation['validation_pass'] and
              validation['violation_count']==0,('recorded validator mismatch',id))
        t,e=measure(id,series,role,f,ref,'archived pass')
        compare_counts(t,validation['counts'])
        return t,e
    init=cold/'03_fanout_and_xy/run_initial_20h'
    old('C4','assignment','fourfold reference',init,init/'validation.json')
    topology=[]
    replay=read(HERE/'assignment_replay.json')
    for tag in ('E1','E2_seed11','E3_seed11','E3_seed23','E3_seed37','E3_seed51'):
        info=read(nc/(tag.replace('_','_summary_')+'.json' if '_' in tag else 'E1_summary.json'))
        folder=nc/info['experiment']
        f=folder/'routes_l3d.json'
        ref=folder/'crossing_stats.json'
        stats=read(ref)
        check(stats['routes_file_sha256']==sha(f),'event file hash')
        v=None
        if tag=='E3_seed11':
            v=read(folder/'validation.json')
            status='archived pass'
        elif folder.name in replay:
            v=replay[folder.name]
            status='validator replay passed'
        else:
            status='incomplete, descriptive only'
        role=('selected for local search' if tag=='E3_seed11' else 'assignment alternative')
        t,e=measure(tag,'assignment',role,f,ref,status)
        if v:
            check(v['routes_file_sha256']==sha(f) and v['validation_pass'] and not v['violation_count'],tag)
            compare_counts(t,v['counts'])
        else:
            check(t['failed']>0,'unexpected completed alternative')
        check(t['same_height_events']==stats['totals']['crossings']==info['crossing']['crossings']
              and t['unordered_pairs']==stats['totals']['crossing_pairs']==info['crossing']['crossing_pairs']
              and t['failed']==info['failed'],('assignment count',tag))
        grouped=defaultdict(list)
        for r in table(folder/'assignment_1024.csv'):
            label=''.join(x for x in 'NSEW' if x in (r['source_side'],r['target_side']))
            if len(label)==2:
                chord=tuple(sorted(cert.perimeter(r,k) for k in ('source','target')))
                grouped[label].append((int(r['target_layer']),chord))
        proxy=0
        for family in ('NS','EW','NE','SE','NW','SW'):
            assignments=grouped[family]
            within=sum(a==b and cert.alternating(x,y) for (a,x),(b,y) in combinations(assignments,2))
            sizes=Counter(a for a,x in assignments)
            topology.append(dict(layout=tag,family=family,nets=len(assignments),levels=len(sizes),
                             layer_id_and_load=' '.join(f'{a}/{sizes[a]}' for a in sorted(sizes)),
                             all_alternating_pairs=sum(cert.alternating(x,y) for (_,x),(_,y) in combinations(assignments,2)),
                             within_layer_alternating_pairs=within))
            proxy+=within
        check(sum(map(len,grouped.values()))==656 and
              proxy==info.get('plan_predicted_crossings',5835),('topology score',tag))
    check(sha(nc/'E5_joint_repair_final/routes_l3d.json')==sha(nc/'E3_family_pure_sa_seed11/routes_l3d.json'),
          'E5 handoff')
    stage5=cold/'05_native3d_abc/run_native3d_phase1'
    stage6=cold/'06_native3d_def/run_native3d_phase2'
    old('ABC','local','local height changes',stage5,stage5/'validation.json')
    old('DEF','local','combined search',stage6/'best_valid',stage6/'validation/final/validation.json')
    trace5=read(stage5/'summary.json')
    trace6=read(stage6/'summary.json')
    check(read(stage5/'experiment_A/summary.json')['total_crossings']==trace5['history'][0]['start_total']==3275
          and trace5['start_total']==2606 and trace5['final_crossings']==3103
          and sha(stage5/'experiment_C/routes_l3d.json')==sha(stage5/'routes_l3d.json'),'phase C history')
    check(read(stage6/'experiment_D/summary.json')['blocker_screen']['screened']==46 and
          trace6['experiment_D']['accepted']==0 and trace6['final_crossings']==3061,'phase D history')
    e_log=content(stage6/'logs/experiment_E.log').decode('utf-8-sig')
    check('ACCEPT route 148 E_A' in e_log and 'net=-5 total=3098' in e_log,'phase E accept')
    check(read(stage6/'experiment_F/near_miss_results.json')['final_total']==3061,'phase F history')
    g123=cold/'07_g123/run_xyz_joint_1024_20h'
    for key in ['G1_manual_frozen','G2a_manual_group_reheight','G2b_manual_route_reheight','G3_manual_full_xyz']:
        old(key.split('_')[0],'joint',key.split('_manual_')[1],g123/key)
    chain=cold/'08_g4/08_progressive_chain'
    old('G4ab','joint','linked search',chain/'01_link_best_G4ab')
    folder=chain/'02_link_G4c'
    old('G4c','joint','linked search',folder/'best_valid',folder/'validation/validation.json')
    t,events=old('G4','joint','frozen G4d endpoint',g4)
    check(sha(g4/'routes_l3d.json')==sha(chain/'03_link_G4d/routes_l3d.json')==
          sha(variable/'00_baseline_frozen/routes_l3d.json')==sha(bank/'00_baseline_audit/G4/routes_l3d.json'),
          'G4 handoffs')
    for folder in (chain/'02_link_G4c',chain/'03_link_G4d'):
        check(read(folder/'routes_l3d.json')['routes']==read(folder/'best_valid/routes_l3d.json')['routes'],
              'G4 metadata change')
    compare_events('G4',events,bank/'00_baseline_audit/G4/crossing_events.csv')
    other=g123/'fair_comparison/G3_cold'
    check(read(other/'summary.json')['start_crossings']==3061,'G3 independent start')
    old('G3_cold','joint','separate run from DEF',other)
    for arm in ['01_arm_C0','02_arm_G4a','03_arm_G4b','04_arm_G4c_frozen','05_arm_G4c_free','06_arm_G4d']:
        folder=cold/'08_g4'/arm
        check(read(folder/'summary.json')['start_crossings']==1395,'G4 common start')
        if arm=='03_arm_G4b':
            check(sha(folder/'best_valid/routes_l3d.json')==sha(chain/'01_link_best_G4ab/routes_l3d.json'),
                  'selected G4b')
            continue
        layout=arm.split('_arm_')[1]
        old(layout if layout!='G4d' else 'G4d_separate','joint','separate arm from G3',
            folder/'best_valid',folder/'validation/validation.json')
    for child,initial,final in [('02_link_G4c',1371,1309),('03_link_G4d',1309,1283)]:
        step=read(chain/child/'summary_g4.json')
        check(step['start_crossings']==initial and step['final_crossings']==final,'linked G4 history')

    start=arc/'common_start_off'
    conv=read(start/'conversion_report.json')
    check(conv['start_sha256']==sha(g123/'G3_manual_full_xyz/routes_l3d.json')
          and conv['routes_sha256']==sha(start/'routes_l3d.json') and conv['feasible']
          and conv['non_target_routes_unchanged'],'common conversion')
    common,_=old('arc_start','paired arcs','converted shared start',start,start/'validation_xyz/validation.json')
    check(common['same_height_events']==conv['crossings_after']==4548 and common['opposite_arc_regions']==0,
          'arc starting condition')
    pairs=defaultdict(dict)
    for run in table(arc/'tables/runs.csv'):
        folder=arc/'runs'/run['arm']/run['tag']
        ledger=read(folder/'budget_ledger.json')
        f=folder/'best_valid/routes_l3d.json'
        t,_=old(run['tag'],'paired arcs',run['kind'],folder/'best_valid',folder/'validation_final/validation.json')
        check(sha(f)==run['routes_sha256'] and run['all_gates_pass']=='True' and
              int(run['start_crossings'])==4548 and t['same_height_events']==int(run['final_crossings']) and
              t['unordered_pairs']==int(run['crossing_pairs']) and
              t['opposite_arc_regions']==int(run['multi_arc_regions']),('arc effect',run['tag'],t))
        for key in ('route_3d_checks','d56_candidate_evals','wall_seconds'):
            check(ledger[key]==float(run[key]),('budget',key))
        pairs[run['kind'],int(run['seed'])][run['arm']]=run
    paired=[]
    summary=[]
    for kind in ['primary','auxiliary']:
        subset=[]
        for group,seed in sorted(pairs):
            if kind!=group:continue
            q=pairs[group,seed]
            off,on=[int(q[k]['final_crossings']) for k in ['off','on']]
            row=dict(group=group,seed=seed,start_events=4548,off=off,on=on,off_minus_on=off-on,
                     decrease_pct=round(100*(1-on/off),6))
            for arm in ('off','on'):
                for k in ('total_length_mm','d56_candidate_evals','route_3d_checks','wall_seconds','multi_arc_regions'):
                    row[arm+'_'+k]=q[arm][k]
            subset.append(row)
        paired.extend(subset)
        check(len(subset)==3,'missing paired run')
        mean=lambda field: statistics.mean(float(q[field]) for q in subset)
        summary.append(dict(group=kind,pairs=len(subset),off_mean=round(mean('off'),6),on_mean=round(mean('on'),6),
                            mean_difference=round(mean('off_minus_on'),6),
                            sd_difference=round(statistics.stdev(q['off_minus_on'] for q in subset),6),
                            decrease_pct_ratio_of_means=round(100*(1-mean('on')/mean('off')),6),
                            mean_pair_decrease_pct=round(mean('decrease_pct'),6),
                            off_mean_length_mm=round(mean('off_total_length_mm'),6),
                            on_mean_length_mm=round(mean('on_total_length_mm'),6)))
    radius=[]
    for run in table(variable/'comparison.csv'):
        if run['arm'] not in ('V0_fixed_R15','V2_multi_radius'):continue
        q=variable/'03_experiments/E2_variable_radius'/(run['arm']+'_s'+run['seed'])
        initial=read(q/'layout_summary.json')['summary']
        final=read(q/'repaired_summary.json')
        check(final['audit_valid'] and final['crossings']==int(run['crossings']) and
              initial['crossings']==int(run['crossings_search_pre_repair']) and
              final['repaired_bodies']==int(run['bodies_repaired']) and
              initial['crossing_pairs']==int(run['crossing_pairs']),'radius summary')
        radius.append(dict(arm=run['arm'],seed=run['seed'],movable_bodies=run['routed_bodies'],
                      d56_evaluations=run['d56_evaluations'],pre_repair_events=initial['crossings'],
                      pre_repair_pairs=initial['crossing_pairs'],bodies_repaired=final['repaired_bodies'],after_repair_events=final['crossings'],
                      after_repair_pairs=final['crossing_pairs'],planar_length_mm=final['total_body_length_mm'],
                      has_complete_geometry_in_audit=(run['arm']=='V2_multi_radius' and run['seed']=='1')))
    check(len(radius)==6,'missing radius arms')
    f=variable/'routes_l3d.json'
    ref=variable/'validation.json'
    v=read(ref)['candidates'][1]
    check(sha(f)==sha(bank/'00_baseline_audit/variable_radius/routes_l3d.json') and
          hashlib.sha256(content(f).replace(b'\n',b'\r\n')).hexdigest()==v['routes_sha256'],
          'variable hash or line endings')
    t,events=measure('V2','variable','repaired seed 1',f,ref,'minimum-radius pass, fixed-R15 fail')
    compare_counts(t,v['summary'])
    check(not v['frozen_validator_pass'] and v['supplementary_pass'] and
          v['frozen_violation_counts_by_check']==dict(radius=t['non_R15_arcs']),'radius acceptance')
    compare_events('V2',events,bank/'00_baseline_audit/variable_radius/crossing_events.csv')
    variable_direct={q['route_id'] for q in per_route if q['layout']=='V2' and q['transitions']==0}
    endpoint=cert.endpoint_bounds(ports,variable_direct,rules)
    archived=read(zero/'frozen_bound.json')
    check(archived['lower_bound_if_direct_frozen']==143 and archived['min_direct_routes_to_change_for_zero']==41,
          'archived fixed-flat comparison')
    keep_fields=['route_id','interface_z_mm','source_side','source_x_mm','source_y_mm',
                 'target_side','target_x_mm','target_y_mm']
    endpoint_data=[dict(**{k:r[k] for k in keep_fields},direct_V2=int(i in variable_direct))
                   for i,r in sorted(ports.items())]
    observed=Counter((i,j) for z,i,j,*rest in events if i in variable_direct and j in variable_direct)
    pairs_v2=[]
    for level,chords in cert.endpoints(ports).items():
        subset=sorted(variable_direct & chords.keys())
        for a,b in combinations(subset,2):
            forced=cert.alternating(chords[a],chords[b])
            n=observed[a,b]
            check(n>=forced,('alternating direct routes with no event',a,b))
            if n:pairs_v2.append(dict(z_um=level,route_a=a,route_b=b,events=n,alternating=int(forced)))
    check(sum(observed.values())==165 and sum(r['alternating'] for r in pairs_v2)==143,'fixed-flat events')
    f=bank/'routes_l3d.json'
    ref=bank/'validation.json'
    v=read(ref)
    t,events=measure('L1296','loss-aware','historical geometry',f,ref,'minimum-radius pass, fixed-R15 fail')
    compare_counts(t,v['independent_11_summary'])
    check(sha(f)==v['geometry_sha256'] and v['independent_11_check_pass'] and
          v['raw_violation_kinds']==dict(flat_arc_radius_not_r15=t['non_R15_arcs']),'loss geometry')
    compare_events('L1296',events,bank/'crossing_events.csv')
    result=zero/'result'
    ref=result/'validation.json'
    v=read(ref)
    c=read(result/'clearance.json')
    f=result/'routes_l3d.json'
    t,_=measure('Z8204','zero','first generation, polished',f,ref,'archived pass and schedule replay')
    compare_counts(t,v['counts'])
    check(v['zero_crossing_pass'] and v['geometry_sha256']==c['geometry_sha256']==sha(f)
          and c['clearance_pass'] and c['violation_pairs']==c['unresolved_pairs']==0,'zero validation')
    baseline=read(turns/'study/A/baseline.json')
    check(baseline['board_sha256']==sha(f),'turn baseline')
    runs=Counter()
    for r in read(f)['routes']:
        peaks=[]
        for q in r['parts']:
            if q['kind']=='flat':continue
            dz=round((q['z1']-q['z0'])*1000)
            if peaks and peaks[-1]*dz>0:peaks[-1]+=dz
            else:peaks.append(dz)
        runs.update(abs(x) for x in peaks)
    peak_lower=sum(n*((x+449)//450) for x,n in runs.items())
    check(sum(runs.values())==baseline['monotone_runs']==6280 and
          peak_lower==baseline['min_lifts_preserving_extrema']==6416,'fixed extrema bound')
    peaks_table=[dict(height_change_um=x,runs=n,transitions_per_run_at_least=(x+449)//450,
                 contribution=n*((x+449)//450)) for x,n in sorted(runs.items())]
    def spatial(id,series,role,f):
        ref=f.parent/'validation.json'
        v=read(ref)
        t,_=measure(id,series,role,f,ref,'archived spatial pass')
        check(sha(f)==v['board_sha256'] and v['experimental_geometry_pass'] and
              t['same_height_events']==v['same_plane_crossings']==v['clearance']['violations']==v['clearance']['unresolved']==0
              and v['lifts']==t['transitions'] and abs(t['length_mm']-v['length_mm'])<1e-5
              and abs(t['vertical_travel_mm']-v['total_abs_dz_mm'])<1e-5,('spatial layout',id))
        return t
    turn=[]
    frontier=[]
    for row in table(turns/'results.csv'):
        name_id=row['run']
        folder=turns/'study'/name_id
        settings=read(folder/'settings.json')
        trace=[line.split() for line in content(folder/'routing.log').decode('utf-8-sig').splitlines()
               if ' changes ' in line and ' lifts ' in line]
        check(settings['source_sha256']==sha(zero/'result/routes_l3d.json') and settings['seed']==int(row['seed'])
              and settings['step']==float(row['step']) and settings['limit']==2177
              and int(trace[0][0])==-1 and int(trace[0][4])==int(row['constructed'])
              and int(trace[-1][0])+1==int(row['sweeps']) and int(trace[-1][4])==int(row['planar']),
              'turn search history')
        plan=folder/'planar/routes_spatial.json'
        control=folder/'result/control/routes_ramp.json'
        target=folder/'target/routes_ramp.json'
        open_board=folder/'result/routes_ramp.json'
        budget=read(folder/'budget.json')
        ablation=read(folder/'result/ablation.json')
        check(sha(plan)==ablation['source_sha256'] and sha(control)==ablation['control_sha256']
              and sha(target)==budget['board_sha256']==row['target_sha256']
              and sha(open_board)==ablation['open_sha256'],'four-way board hashes')
        for key,f in [('planar',plan),('control',control),('target',target),('open',open_board)]:
            t=spatial(name_id+'_'+key,'turns',key,f)
            check(t['transitions']==int(row[key]),(name_id,key))
        arms=ablation['arms']
        check(budget['solution']['curved_lifts']==int(row['min_curved']) and
              arms['control']['lifts']==int(row['control']) and arms['open']['lifts']==int(row['open']),
              'turn counts')
        vals={k:row[k] for k in ('run','seed','step','sweeps','baseline','constructed','planar','windows',
              'candidates','control','target','open','min_curved','curved_open','control_dz_mm','target_dz_mm','open_dz_mm')}
        vals.update(max_sweeps=settings['sweeps'],stop_lifts=settings['stop'],biarc_only_from_catalog=arms['biarc']['lifts'],through_only_from_catalog=arms['through']['lifts'],
                    savings_target=int(row['control'])-int(row['target']),
                    savings_open=int(row['control'])-int(row['open']),**ablation['window_eligibility'])
        candidates=table(folder/'result/options.csv')
        options={int(r['id']):r for r in candidates}
        windows=table(folder/'result/windows.csv')
        eligible=Counter((int(r['control'])>0,int(r['open_turn'])>0) for r in windows)
        check(len(candidates)==int(row['candidates']) and len(windows)==int(row['windows'])
              and eligible[0,0]==vals['neither'] and eligible[1,1]==vals['both'] and
              eligible[0,1]==vals['turn_only'] and eligible[1,0]==vals['control_only'],'catalogue')
        for a in budget['frontier']:
            used=[options[i] for i in a['selected']]
            check(len(set(a['selected']))==len(used) and
                  sum(q['family'] in ('biarc','turn_bridge') for q in used)==a['curved_lifts'] and
                  int(row['planar'])-sum(int(q['lifts_saved']) for q in used)==a['lifts'],'frontier costs')
        if name_id=='A':
            ctrl_ids={int(r['id']) for r in candidates if int(r['control'])}
            selected=set(budget['solution']['selected'])
            bends=table(turns/'bends.csv')
            extra=selected-ctrl_ids
            check(ctrl_ids<=selected and extra=={int(r['option_id']) for r in bends} and
                  len(set(r['route_id'] for r in bends))==len(extra)==11,'A control retention')
            for r in bends:
                option=options[int(r['option_id'])]
                check(option['route_id']==r['route_id'] and option['family']==r['method'] and
                      int(option['lifts_saved'])==1,'bend selection')
            check(Counter(r['method'] for r in bends)==dict(biarc=3,turn_bridge=8),'bend types')
        turn.append(vals)
        for a in budget['frontier']:
            frontier.append(dict(run=name_id,curved_lifts=a['curved_lifts'],lifts=a['lifts']))
    spatial('s1','library','attains 215 flat routes',optimize/'runs/s1/routes_spatial.json')
    winning=optimize/'result/routes_ramp.json'
    spatial('H1778','library','certified finite selection',winning)
    sources,bounds=cert.finite_bounds(optimize/'result',read,sha)
    for key in ['O0','O1','O2','O3']:
        f=optical/key/'routes_ramp.json'
        spatial(key,'optical','discrete library',f)
        check(read(f.parent/'validation.json')['baseline_sha256']==sha(winning),'optical handoff')
        if key=='O0':
            check(sha(f)==sha(winning),'baseline geometry')

    proof=read(optimize/'result/proof.json')
    stage=proof['rounds'][0]
    edges={(i,k,j,l):(u,v) for i,k,j,l,u,v in stage['witnesses']}
    needed=set()
    for clique,weight in stage['tree']['positive_prices']:
        for (i,k),(j,l) in combinations(sorted(clique),2):
            if i!=j:needed.add((i,k,j,l))
    reduced=dict(scope='Reduced arithmetic certificate. Zero-based routes, options and piece indices.',
                 proof_sha256=sha(optimize/'result/proof.json'),scale=stage['scale'],
                 costs=[[r['lifts'] for r in row] for row in proof['domains']],selected=proof['selected_indices'],
                 priced_cliques=stage['tree']['positive_prices'],
                 witnesses=[list(edge)+list(edges[edge]) for edge in sorted(needed)])
    retained=[]
    for b in layouts:
        if b['failed']:continue
        other={q['route_id'] for q in per_route if q['layout']==b['layout'] and q['transitions']==0}
        retained.append(dict(layout=b['layout'],original_direct=len(variable_direct),
                        remain_direct=len(variable_direct&other),changed_to_nonflat=len(variable_direct-other),
                        newly_direct=len(other-variable_direct),total_direct=len(other)))
    products={'reduced_certificate.json':json.dumps(reduced,separators=(',',':'))+'\n'}
    def as_csv(filename,rows):
        data=io.StringIO()
        w=csv.DictWriter(data,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
        products[filename+'.csv']=data.getvalue()
    for key,rows in [('layouts',layouts),('per_height_events',levels),('topology',topology),
                     ('transition_histograms',transitions),('event_crosscheck',crosscheck),
                     ('ablation_pairs',paired),('ablation_summary',summary),('radius_controls',radius),
                     ('turn_controls',turn),('turn_frontier',frontier),('library_inputs',sources),
                     ('route_metrics',per_route),('endpoint_map',endpoint_data),('direct_pairs_V2',pairs_v2),
                     ('direct_retention',retained),('Z8204_extrema',peaks_table),('A_turn_windows',bends)]:
        as_csv(key,rows)
    products['bound_audit.json']=json.dumps(dict(endpoint=endpoint,finite_library=bounds),indent=2)+'\n'
    # Record exact implementations and chronology used to interpret the tables.
    code=raw/'four_side_1024/fanout1024'
    code_files=[]
    for stage,folder,names in [
        ('assignment',code,'coldstart20/bootstrap.py coldstart20/model20.py coldstart20/run_initial.py coldstart20/run_nonc4.py nonc4/assign_opt.py nonc4/validate_nc.py'),
        ('local',code,'coldstart20/run_native3d_phase1.py coldstart20/run_native3d_phase2.py native3d/single_route.py native3d/joint_reroute.py native3d/global_optimizer.py native3d/validate_native3d.py'),
        ('joint',code,'coldstart20/run_g123.py coldstart20/run_g4.py xyzrouter/optimizer.py xyzrouter/xyz_search.py xyzrouter/local_reroute.py xyzrouter/g4/alns.py xyzrouter/g4/joint_world.py xyzrouter/g4/ledger.py'),
        ('pairs',code,'layer2d.py coldstart20/convert_multiarc20.py coldstart20/run_multiarc.py'),
        ('pairs',arc,'PROTOCOL.md'),
        ('radius',variable,'02_engine/vbr/router.py 02_engine/vbr/experiment.py 03_experiments/run_e2_variable_radius.py 04_validation/validate_candidate.py 99_manifest/annotate_repaired.py 99_manifest/batch_repair.py'),
        ('zero',zero,'paths.py weave.cpp reproduce.py certify.py frozen_bound.py evidence/repeatability.json evidence/u3.log evidence/p1.log evidence/p6.log evidence/first_zero.txt evidence/low_loss.txt evidence/final.txt'),
        ('turns',turns,'run.py board.py tangents.py bundle.py evidence.py'),
        ('library',optimize,'METHOD.md proof/corner.py proof/certificate.json verify.py master/check.py master/fast.py master/solve.py search.cpp chain.cpp duo.cpp pivot.cpp geometry.py rebuild.py')]:
        for file in names.split():
            path=folder/file
            code_files.append(dict(section=stage,file=name(path),sha256=sha(path)))
    as_csv('algorithm_sources',code_files)
    as_csv('source_manifest',[dict(path=name(f),bytes=n,sha256=h) for f,(h,n) in sorted(inputs.items(),key=lambda x:name(x[0]))])
    mismatches=[]
    for filename,text in products.items():
        path=HERE/filename
        if args.write:
            path.write_bytes(text.encode('utf-8'))
        elif not path.exists() or path.read_text(encoding='utf-8-sig')!=text:
            mismatches.append(filename)
    check(not mismatches,('archived result changed',mismatches))
    print('Audited',len(layouts),'layouts,',len(inputs),'inputs and',len(per_route),'routed paths.')
    print('Conditional direct-route limits',endpoint['frozen_V2'])
    print('General lower bound',endpoint['transition_lower'],'finite-library optimum',bounds['integer_lower'])
    print('Wrote' if args.write else 'Matched',len(products),'data products.')

if __name__=='__main__':
    run()
