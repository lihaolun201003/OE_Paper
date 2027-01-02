"""Reconcile native A sweep logs with exported geometry and the two-factor design."""
from wg import *
from experiment import CFG,check
import math
from collections import defaultdict,Counter
from validate import byid,pairs_file
from projections import NAMES
org=BASE/'09_Origin_Data';report=BASE/'10_Reports'
yes=lambda v:'ON' if v else 'OFF'
def emit(name,data):
    table(org/(name+'.csv'),data)
    write(org/(name+'.json'),data,True)
def arm(spec,cfg):
    g,method,layer,special,folder=spec;d=BASE/folder;n=d/'native';cat=d/'catalogue'
    task=read(d/'task.json');t=read(d/'timing.json');summary=read(cat/'summary.json')
    progress=rows(n/'progress.csv');terminal=progress[-1]
    valid=[read(d/step/'review.json')for step in ['first_full','reduce','best_diagnostic','terminal_all','final'] if(d/step/'review.json').is_file()]
    v=valid[-1];full=v['board_pass'];subs=v['scope']=='subset'
    raw=next((r for r in valid if r['stage']=='terminal_all'),v)
    first=next((r for r in valid if r['stage']=='first_full'),None)
    sel=byid(n/'selected.csv');labs=byid(d/'labels.csv');flats=byid(d/'final/channels.csv')
    allchannels=byid(d/('terminal_all'if subs else'final')/'channels.csv')
    rawpairs=pairs_file(n/'final.moves.conflicts')if subs else []
    checks={}
    def test(k,val):checks[k]=bool(val)
    test('config',sha(CFG/'locked.json')==task['config_sha256'] and task['seed']==cfg['seed'] and task['group']==g and task['input_sha256']==sha(NET)==RAW_SHA)
    test('binary',task['kernel_sha256']==sha(CODE/'weave.exe') and sha(CODE/'original_A/weave.cpp')=='dc1b31c3b0fd958c088984d81b2047deab3ee3166f4b479a7b5acbbce84f3879')
    test('cold',task['cold'] and task['command'][2:]==['best.moves','760','11','0.25','0.23',str(int(not layer)),'0.3','0.26','0','1.25'] and Path(task['command'][1]).resolve()==(cat/'paths.in').resolve())
    test('features',task['layer']==layer and task['special']==special and t['modules']==dict(weighted=layer,family=layer,free_shapes=special,model=False))
    test('wall',0<t['runtime_s']<=cfg['limit_s']and t['iteration']<=cfg['rounds'] and t['stop']in ('wall','round_limit','zero_then_polish'))
    test('stages',abs(sum(t[k]for k in ['input_s','layer_s','catalogue_s','native_load_s','construct_s','polish_s'])-t['runtime_s'])<1e-6)
    test('candidate_hashes',sha(cat/'paths.in')==summary['paths_sha'] and sha(cat/'catalog.json.gz')==summary['catalog_sha'])
    test('label_transfer',len(sel)==len(labs)==1024 and t['labels_sha256']==sha(d/'labels.csv') and all((s['init']==s['optimized_label'] if layer else s['init']==s['interface'] and not s['optimized_label']) and s['init']==sel[i]['initial_label'] for i,s in labs.items()))
    if layer:
        ass=read(d/'layer/assignment.json');records=byid(d/'layer/labels.csv')
        test('anneal',ass['structured'] and ass['iterations']==cfg['sa_steps'] and ass['method']=='sa' and ass['fixed_U_labels']==368 and ass['seed']==11 and ass['movable']==556 and all(records[i]['assigned_layer']==x['init'] for i,x in labs.items()))
        test('families',all(int(v['assigned_layer']) in ({'EW':[6,7,8],'NS':[4,5],'EN':[9,14],'ES':[15,16],'NW':[18],'SW':[17,19]}[v['group']]if not v['group'].startswith('U')else [int(v['group'][1:])])for v in records.values()))
    else:test('no_sa',not(d/'layer').exists())
    origin=read(cat/'catalog.json.gz')
    test('common_projections',len(origin)==1024 and key([origin[str(i)][0]for i in range(1,1025)])==summary['basic_sha']and all(bank[0][0]==0 for bank in origin.values()))
    test('orthogonal_only',all(min(abs(a-b)for a,b in zip(p['p0'],p['p1']))<1e-7 for bank in origin.values()for _,ps in bank for p in ps if p['kind']=='line'))
    test('class_gates',all((fam!=0)==(k!=0)and(special or k==0)and fam in (0,1,2,4)for bank in origin.values()for k,(fam,ps) in enumerate(bank)))
    opts={(int(x['route_id']),int(x['key'])):x for x in rows(cat/'catalog.csv')}
    test('catalog_complete',len(opts)==summary['options']and all(x['geometry_sha']==key(origin[str(i)][k][1]) and int(x['family'])==origin[str(i)][k][0] for (i,k),x in opts.items()))
    all_n=Counter();chosen=Counter();directs=Counter();dps=Counter();examined=Counter();key_counts=Counter();seen_first=set();count=0;nDP=0;ok=True
    checkpoints={(0 if x['stage']=='weave'else 1 if x['stage']=='reduce'else 2,int(x['iteration'])):x for x in progress if x['stage']in ('weave','reduce','length')}
    eval_marks={}
    with (n/'evaluations.csv').open(encoding='utf-8-sig',newline='')as f:
        for row in csv.DictReader(f):
            count+=1;i=int(row['route_id']);k=int(row['key']);family=int(row['family']);p=int(row['phase']);it=int(row['iteration']);calls=int(row['star_dp'])
            initial=p==it==0
            ok&=(int(row['call'])==count and row['family']==opts[i,k]['family'] and int(row['mode'])==(int(not layer)if initial else 1) and row['init']==labs[i]['init'])
            if initial:
                seen_first.add((i,k))
                if int(sel[i]['key'])==k:
                    ok&=(row['valid_schedule']=='1' and row['transitions']==sel[i]['initial_transitions'])
                    chosen[i]+=1
            else:ok&=(row['key']==sel[i]['key'] and row['valid_schedule']=='1')
            all_n[family]+=1;examined[i]+=1;dps[i]+=calls;directs[family]+=calls
            nDP+=calls;key_counts[i,k]+=1;eval_marks[p,it]=(count,nDP)
    test('native_calls',ok and nDP==t['dp_calls']==int(terminal['dp_calls']) and count==t['evaluations']==int(terminal['candidate_evaluations']))
    test('active_choices',seen_first==set(opts) and len(chosen)==1024 and all(v==1 for v in chosen.values())and all((all_n[k]>0)==special for k in [1,2,4]))
    test('sweeps',set(eval_marks)==set(checkpoints) and all(eval_marks[a]==(int(h['candidate_evaluations']),int(h['dp_calls']))for a,h in checkpoints.items()))
    test('actual_reroutes',int(terminal['reroutes_total'])==sum(int(h['revisited'])for h in progress if h['stage']=='weave') and int(terminal['reroutes_total'])>0)
    test('selected_geometry',len(allchannels)==1024 and all(allchannels[i]['projection_key']==s['key']and allchannels[i]['family']==NAMES[int(s['family'])]for i,s in sel.items()))
    test('raw_metrics',raw['routed']==1024 and int(terminal['transitions_all'])==raw['transitions'] and abs(float(terminal['length_all_m'])-raw['length_m'])<1.e-7)
    test('all_accepted_curves',v['geometry_valid'] and not v['crossings'] and v['violations']==v['unresolved']==0 and v['max_step_um']<=450.000001 and v['min_3d_radius_mm']>=15-1.e-8)
    test('trace_scope',len(flats)==v['routed']==int(terminal['uncontested']) and set(flats)==set(sel)-{i for pair in rawpairs for i in pair})
    test('first_zero',full==(first is not None)==(t['first_full_s'] is not None) and all(q['board_pass'] and q['geometry_valid'] for q in valid if q['stage'] in ('first_full','reduce')))
    test('no_hidden_success',full==raw['board_pass'] and len(rawpairs)==int(terminal['conflict_pairs']) and bool(rawpairs)==subs)
    test('signed_outputs',all(sha(d/r['stage']/'routes.json')==r['geometry_sha256']==read(BASE/'08_Validation'/g/r['stage']/'validation.json')['geometry_sha256']for r in valid))
    test('reconcile',sum(int(x['transitions'])for x in flats.values())==v['transitions'] and abs(math.fsum(float(x['length_mm'])for x in flats.values())/1000-v['length_m'])<1e-8)
    mask=[v['routed'] if layer else None,v['retained']/v['routed'] if layer and v['routed']else None]
    fixed=dict(group=g,method=method,layer_optimization=yes(layer),geometric_optimization=yes(special),crossing_free_routing='ON')
    row=dict(**fixed,routed_channels=v['routed'],crossings=v['crossings'],transitions=v['transitions']if full else None,length_m=v['length_m']if full else None,runtime_s=t['runtime_s'],seed=11,unrouted=v['unrouted'],routed_fraction=v['routed_fraction'],unique_pairs=v['unique_pairs'],max_transitions=v['max_transitions']if full else None,vertical_mm=v['vertical_mm']if full else None,min_3d_radius_mm=v['min_3d_radius_mm'],min_3d_clearance_um=v['min_3d_clearance_um'],geometry_violations=v['violations'],unresolved=v['unresolved'],first_full_s=t['first_full_s'] if full else None,dp_calls=nDP,candidate_evaluations=count,independent_geometry_pass=v['geometry_valid'],board_pass=full,scope=v['scope'],status='complete' if full else 'incomplete',retained_labels=v['retained'],label_fraction=mask[1],termination=t['stop'],terminal_all_routes=raw['routed'],terminal_all_crossings=raw['crossings'],terminal_all_unique_pairs=raw['unique_pairs'],terminal_all_violations=raw['violations'],terminal_all_unresolved=raw['unresolved'],native_pending_pairs=len(rawpairs),native_final_iteration=t['iteration'])
    module=dict(**fixed,seed=11,kernel_sha256=task['kernel_sha256'],original_weave_sha256=sha(CODE/'original_A/weave.cpp'),wall_cap_s=cfg['limit_s'],threads=1,round_limit=cfg['rounds'],phase1_pass=8,phase2_pass=9,initial_mode=int(not layer),sa_steps=cfg['sa_steps']if layer else 0,preferred_labels=1024 if layer else 0,retained=v['retained'],retention_denominator=mask[0],retention_fraction=mask[1],retained_from_first_full=v['retained_from_first'],labels_in_first_sweep=sum(x['initial_label']==x['initial_main']for x in sel.values()) if layer else None,all_plans_retained=raw['retained'],pre_routed=0,diagonal=False,optical=False,original_input_sha256=RAW_SHA,labels_sha256=t['labels_sha256'],ordinary_sha256=summary['basic_sha'],catalog_sha256=summary['catalog_sha'],u_depth_sha256=summary['u_arms_sha'])
    structures=[]
    for family in (0,1,4,2):
        bank=[x for x in opts.values() if int(x['family'])==family];keys={(int(x['route_id']),int(x['key'])) for x in bank}
        used={i for i,vv in sel.items()if int(vv['family'])==family}
        count_parts=lambda nets:sum(int(opts[i,int(sel[i]['key'])]['pieces']) for i in nets)
        structures.append(dict(group=g,structure=NAMES[family],unit={0:'projection',1:'reverse_arc_pair',2:'skew_turn',4:'variable_radius_arc'}[family],generated_candidates=len(bank),generated_components=sum(int(r['pieces'])for r in bank),candidate_channels=len({r['route_id']for r in bank}),dp_evaluations=directs[family],candidate_evaluations=all_n[family],distinct_evaluated_candidates=len(keys&seen_first),evaluated_channels=len({i for i,k in keys&seen_first}),installed_cumulative=len(used),selected_components_1024=count_parts(used),selected_channels_1024=len(used),adopted_components=count_parts(used&flats.keys()),adopted_channels=len(used&flats.keys()),scope=v['scope']))
    test('structures',sum(q['adopted_channels'] for q in structures)==v['routed'] and sum(q['selected_channels_1024']for q in structures)==1024 and sum(q['candidate_evaluations']for q in structures)==count and sum(q['dp_evaluations']for q in structures)==nDP)
    hist=[];best=None;clock=0
    for x in progress:
        sec=float(x['elapsed_s']);n0=int(x['uncontested'])
        if n0==1024 and full and x['stage']!='ready':
            value=int(x['transitions_all']),float(x['length_all_m']);best=min(best,value)if best else value
        hist.append(dict(group=g,stage=x['stage'],iteration=int(x['iteration']),elapsed_s=sec,dp_calls=int(x['dp_calls']),candidate_evaluations=int(x['candidate_evaluations']),routed_zero=n0,unrouted=1024-n0,native_conflict_pairs=int(x['conflict_pairs']),native_conflict_cells=int(x['conflict_cells']),removed_this_interval=0,cumulative_removed=0,rerouted_interval=int(x['revisited']) if x['stage']=='weave'else 0,cumulative_rerouted=int(x['reroutes_total']),first_full_s=t['first_full_s']if best else None,best_transitions=best[0]if best else None,best_length_m=best[1]if best else None))
        require(sec>=clock,'time ordering');clock=sec
    test('monotone',all(a['dp_calls']<=b['dp_calls']and a['candidate_evaluations']<=b['candidate_evaluations'] for a,b in zip(hist,hist[1:])))
    last=next(r for r in reversed(hist)if r['stage']=='weave')
    test('convergence',full==(best is not None)and(not full or(best[0]==row['transitions']and abs(best[1]-row['length_m'])<1e-7)))
    # A reroutes entire height sequences. It has no B-style eviction queue or transaction log.
    table(d/'Convergence_History.csv',hist)
    stage=dict(group=g,**{k:v for k,v in t.items()if k.endswith('_s')},generated=len(opts),construction_dp=last['dp_calls'],optimization_dp=nDP-last['dp_calls'],dp_calls=nDP,candidate_evaluations=count,preassigned=0,removed=0,height_reroutes=int(terminal['reroutes_total']),iteration=t['iteration'],stop_reason=t['stop'])
    attempts=[];blocked=Counter(i for pair in rawpairs for i in pair)
    for i,x in allchannels.items():
        attempts.append(dict(group=g,route_id=i,relation=x['relation'],routed=i in flats,scope='accepted'if i in flats else'pending',native_incident_pairs=blocked[i],dp_calls=dps[i],evaluations=examined[i],**{k:v for k,v in x.items() if k not in ('group','route_id','stage','relation')}))
    table(d/'route_status_1024.csv',attempts)
    print(g,'ok',v['routed'],'crossings_1024',raw['crossings'],'native residual',len(rawpairs),'time',t['runtime_s'],'checks',[k for k,v in checks.items()if not v],flush=True)
    return row,module,valid,structures,hist,stage,attempts,checks
def collect():
    cfg=check()
    data,mods,valid,structures,history,times,channels,checks=zip(*(arm(s,cfg)for s in cfg['groups']))
    flat=lambda items:[x for r in items for x in r]
    for name,values in [('Fig5b',data),('Module_Switches',mods),('Validation_Summary',flat(valid)),('Structure_Counts',flat(structures)),('Convergence_History',flat(history)),('Stage_Times',times)]:
        emit(name,list(values))
    table(org/'Channel_Status.csv',flat(channels))
    missing=[r for r in flat(channels)if not r['routed']]
    table(org/'Missing_Channels.csv',missing,list(channels[0][0]))
    comparisons={};delta=[]
    for a,c,feature in ((0,1,'layer'),(0,2,'geometry'),(1,3,'geometry'),(2,3,'layer')):
        x,y=mods[a],mods[c];key=x['group']+' vs '+y['group']
        same=all(x[k]==y[k]for k in ('seed','kernel_sha256','original_weave_sha256','wall_cap_s','threads','round_limit','phase1_pass','phase2_pass','pre_routed','diagonal','optical','original_input_sha256','ordinary_sha256','u_depth_sha256','crossing_free_routing'))
        same&=((x['labels_sha256']==y['labels_sha256'])==(feature=='geometry') and (x['catalog_sha256']==y['catalog_sha256'])==(feature=='layer'))
        same&=((x['layer_optimization']==y['layer_optimization'])==(feature=='geometry')and (x['geometric_optimization']==y['geometric_optimization'])==(feature=='layer'))
        comparisons[key]=same
        m=data[a];n=data[c];both=m['board_pass'] and n['board_pass']
        delta.append(dict(module=feature,off=x['group'],on=y['group'],delta_uncontested=n['routed_channels']-m['routed_channels'],delta_native_pairs=n['native_pending_pairs']-m['native_pending_pairs'],delta_all_events=n['terminal_all_crossings']-m['terminal_all_crossings'],both_full=both,delta_transitions=n['transitions']-m['transitions']if both else None,delta_length_m=n['length_m']-m['length_m'] if both else None,delta_first_full_s=n['first_full_s']-m['first_full_s']if both else None))
    table(org/'Pairwise_Differences.csv',delta)
    ok=all(comparisons.values())and all(all(test.values())for test in checks)
    write(report/'fairness.json',dict(pass_all=ok,groups=dict(zip([r['group'] for r in mods],checks)),comparisons=comparisons,locked_sha256=sha(CFG/'locked.json')))
    print('controls',comparisons,'OK',ok)
    require(ok,'inspect checks')
if __name__=='__main__':collect()

