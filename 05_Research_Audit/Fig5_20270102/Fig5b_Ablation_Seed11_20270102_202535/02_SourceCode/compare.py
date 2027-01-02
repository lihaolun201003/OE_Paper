"""Read-only reconciliation of the four runs. Missing channels cannot supply a board metric."""
from wg import *
from freeze import verify_frozen,C
from collections import Counter,defaultdict
import math,statistics
cfg=verify_frozen()
out=BASE/'09_Origin_Data'
reports=BASE/'10_Reports'
def export(name,data):
    table(out/(name+'.csv'),data)
    write(out/(name+'.json'),data)
yes=lambda b:'ON' if b else 'OFF'
families=['ordinary','short_s','skew_turn','unused','variable_radius']
def group(g,method,layer,geom,folder):
    d=BASE/folder;t=read(d/'timing.json');task=read(d/'task.json')
    nat=d/'native';catalog=d/'catalogue'
    cat=read(catalog/'catalog.json');stat=rows(nat/'counts.csv')[0]
    flags=dict(group=g,method=method,layer_optimization=yes(layer),geometric_optimization=yes(geom),crossing_free_routing='ON')
    tests={}
    def check(k,b):tests[k]=bool(b)
    check('locked_inputs',task['config_sha256']==sha(C/'locked.json') and task['input_sha256']==cat['input_sha256']==RAW_SHA and all(task[k]==v for k,v in cfg.items()))
    check('active_switches',t['flags']==dict(layer=layer,special=geom,zero=True) and task['special']==geom and task['layer']==layer)
    check('modules',t['module_loads']==dict(family=layer,weighted=layer,free_shapes=geom,model=False))
    check('no_restore_no_locks',t['command'][-2]=='-' and cat['locked']==0 and int(stat['fixed_installs'])==0 and int(stat['recovery_entries'])==0)
    check('kernel',sha(CODE/'02_Router/router.exe')==t['kernel_sha256'])
    check('catalog_sha',sha(catalog/'catalog.bin')==cat['sha256']==t['catalogue_sha256'])
    # Hard compute cap covers reading the raw input up through saving final.moves.
    # Host wait/cleanup was previously included in this check. Keep BOTH results in Timing_Audit.
    steps=rows(nat/'progress.csv')
    check('time_cap',steps[-1]['stage']=='final' and float(steps[-1]['elapsed_s'])==t['solver_runtime_s'] and all(0<=float(z['elapsed_s'])<=cfg['wall_limit_s'] for z in steps) and t['including_process_exit_s']>=t['solver_runtime_s'])
    check('no_more_search',int(steps[-1]['calls'])==t['calls']==int(stat['calls']))
    check('stop',t['optimization_dp']<=cfg['post_dp_calls'] and t['stop_reason'] in ['wall','post_dp','round_limit'])
    labs=dict(tuple(map(int,row.split()))for row in (d/'labels.in').read_text().splitlines())
    check('label_file',len(labs)==1024 and sha(d/'labels.in')==t['labels_sha256'] and all((0<=h<20)if layer else h==-1 for h in labs.values()))
    if layer:
        info=read(d/'layer/assignment.json');un=rows(d/'layer/labels.csv')
        check('direction_families',info['structured'] and info['method']=='sa' and info['seed']==11 and info['fixed_U_labels']==368 and info['movable']==556 and info['iterations']==cfg['sa_steps'] and all(int(r['assigned_layer'])==labs[int(r['route_id'])]for r in un))
        check('family_domain',all(labs[int(r['route_id'])] in {'NS':[4,5],'EW':[6,7,8],'EN':[9,14],'ES':[15,16],'NW':[18],'SW':[19,17]}.get(r['group'],[int(r['group'][1:]) if r['group'].startswith('U') else -1])for r in un))
    else:check('no_assignment',not(d/'layer').exists())
    cg=Counter();cc=Counter();nparts=Counter();evaluation=Counter();evalnets=defaultdict(set);evkeys=defaultdict(set);digest=hashlib.sha256();no_diagonal=True
    with gzip.open(catalog/'bodies.jsonl.gz','rb')as src:
        for rid,record in enumerate(src,1):
            opts=json.loads(record)
            digest.update(encoded([o for o in opts if o[0]==0]))
            for fam in set(o[0]for o in opts):cc[fam]+=1
            for fam,ps in opts:
                cg[fam]+=1
                if fam==1:nparts[fam]+=sum(p['kind']==q['kind']=='arc' and p['sweep']*q['sweep']<0 for p,q in zip(ps,ps[1:]))
                elif fam==2:nparts[fam]+=sum(p['kind']=='device'for p in ps)
                elif fam==4:nparts[fam]+=sum(p.get('radius',0)>15+1e-8 for p in ps)
                no_diagonal&=all(min(abs(a-b)for a,b in zip(p['p0'],p['p1']))<1e-7 for p in ps if p['kind']=='line')
    check('all_candidates',rid==1024 and cg.total()==cat['options'] and all(cg[i]==cat['by_family'][k]for i,k in enumerate(families)) and cc[0]==1024)
    check('orthogonal',no_diagonal)
    # The pre-completion transaction uses no label penalty, identical to chain after completion.
    joint_intervals=[];prev=0
    for trace in rows(nat/'progress.csv'):
        k=int(trace['calls'])
        if trace['stage']=='joint_pack':joint_intervals.append((prev,k))
        prev=k
    check('joint_exercised',bool(joint_intervals)and int(stat['multi_attempted'])>0)
    attempts=Counter();bias_ok=True;mode_ok=True
    with (nat/'evaluations.csv').open(encoding='utf-8-sig',newline='')as f:
        for j,row in enumerate(csv.DictReader(f),1):
            i=int(row['route_id']);fam=int(row['family']);evaluation[fam]+=1;evalnets[fam].add(i);evkeys[fam].add((i,int(row['key'])))
            attempts[i]+=1
            mode_ok&=(int(row['mode'])==0 and int(row['call'])==j)
            bias_ok&=(int(row['assigned'])==labs[i] and abs(float(row['bias'])-(cfg['label_fee']if layer and j<=t['construction_dp'] and not any(start<j<=end for start,end in joint_intervals) else 0.))<1e-8)
    check('calls',int(stat['calls'])==t['calls']==j==int(stat['ordinary_dp'])+int(stat['spatial_dp']) and all(int(stat['evaluated'+str(k)])==evaluation[k]for k in range(5)))
    check('dp_mode',mode_ok);check('label_consumption',bias_ok)
    check('geometry_use',all((cg[k]>0 and evaluation[k]>0)if geom else (cg[k]==evaluation[k]==0) for k in [1,2,4]) and cg[3]==0)
    check('native_command',t['command'][4:]==['factorial','11','0.286','100','20480','1','1','0','1',str(23 if geom else 1),'0.12' if layer else '0','0','0','-','4'])
    prog=rows(nat/'progress.csv')
    rawfinal=read(d/'final/review.json')
    valid=rawfinal['passed'] and rawfinal['complete'] and rawfinal['crossings']==0
    first=read(d/'first_full/review.json')if(d/'first_full/review.json').exists()else None
    vs=[]
    for phase in ['first_full','construction_partial','final']:
        path=d/phase/'review.json'
        if not path.exists():continue
        r=read(path);v=read(BASE/'08_Validation'/g/phase/'validation.json')
        check(phase+'_verified_hash',r['geometry_sha256']==v['geometry_sha256']==sha(d/phase/'routes.json') and v['source_sha256']==RAW_SHA)
        check(phase+'_reconcile',all(r['checks'].values()))
        m=v if v['passed']else v['subset_only']
        vs.append(dict(group=g,stage=phase,scope='board' if v['complete'] else 'subset',routed=v['routed'],unrouted=v['missing'],routed_fraction=v['success_rate'],crossings=v['crossings'],unique_pairs=v['crossing_pairs'],transitions=m['transitions'],max_transitions=m['max_transitions'],vertical_mm=m['vertical_mm'],length_m=m['length_m'],min_3d_radius_mm=v['min_radius_mm'],min_3d_clearance_um=v['min_clearance_um'] if v['geometry_valid'] else None,levels_used=len(v['levels_um']),max_step_um=v['max_step_um'],ports_checked=v['ports_checked'],violations=v['violations'],unresolved=v['unresolved'],geometry_valid=v['geometry_valid'],board_pass=v['passed'],validation_s=v['validation_s'],geometry_sha256=v['geometry_sha256']))
    vf=vs[-1];chan=rows(d/'final/channels.csv')
    phase_ok=first and first['passed'] and first['crossings']==0
    check('first_and_final',bool(first)==(t['first_full_s']is not None) and (not first or first['routed']==1024) and len(chan)==vf['routed']==int(stat['routed'])==t['routed'])
    check('optimizer_if_complete',t['optimization_dp']==(cfg['post_dp_calls'] if valid and t['stop_reason']=='post_dp' else 0) or t['stop_reason']=='wall')
    check('unique_channels',len(set(int(x['route_id'])for x in chan))==len(chan))
    check('all_transitions',sum(int(x['transitions'])for x in chan)==vf['transitions'] and abs(math.fsum(float(x['length_mm'])for x in chan)/1000-vf['length_m'])<1e-9)
    byid={int(x['route_id']):x for x in chan}
    circuits=[]
    for row in rows(NET):
        i=int(row['route_id'])
        circuits.append(dict(group=g,stage='final',route_id=i,relation=row['relation'],routed=i in byid,dp_calls=attempts[i],assigned_layer=labs[i] if layer else None,**{k:v for k,v in byid.get(i,{}).items() if k not in ('group','stage','route_id','relation','assigned_layer')}))
    table(d/'route_status_1024.csv',circuits)
    missing=[x for x in circuits if not x['routed']]
    write(d/'failure_record.json',dict(board_pass=valid,termination=t['stop_reason'],routed=vf['routed'],missing_ids=[x['route_id']for x in missing],missing_by_relation=dict(Counter(x['relation']for x in missing)),validation_violations=vf['violations'],validation_unresolved=vf['unresolved'],full_board_metric_eligible=valid))
    det=[]
    for k in [0,1,2,4]:
        fam=families[k];used=[x for x in chan if x['family']==fam]
        units={1:'reverse_arc_pair',2:'skew_turn',4:'variable_radius_arc'}
        num= sum(int(x[{1:'short_s_joins',2:'inclined',4:'non_r15'}[k]])for x in used) if k else len(used)
        det.append(dict(group=g,structure=fam,unit=units.get(k,'projection'),generated_candidates=cg[k],generated_components=nparts[k] if k else cg[k],candidate_channels=cc[k],dp_evaluations=evaluation[k],distinct_evaluated_candidates=len(evkeys[k]),evaluated_channels=len(evalnets[k]),installed_cumulative=int(stat['installed'+str(k)]),adopted_components=num,adopted_channels=len(used),scope=vf['scope']))
        check('adoption_'+fam,len(used)==int(stat['retained'+str(k)]))
    retained=rawfinal['retained']
    status='complete' if valid else 'partial' if not vf['board_pass'] and vf['routed']<1024 else 'failed validation'
    switches=dict(**flags,seed=cfg['seed'],kernel_sha256=t['kernel_sha256'],wall_cap_s=cfg['wall_limit_s'],threads=1,round_limit=cfg['construction_rounds'],post_dp_cap=cfg['post_dp_calls'],label_penalty=cfg['label_fee']if layer else 0,sa_steps=cfg['sa_steps'] if layer else 0,preferred_labels=1024 if layer else 0,retained=retained,retention_denominator=len(chan) if layer else None,retention_fraction=rawfinal['retained_fraction'],retained_from_first_full=rawfinal['match_from_first'],pre_routed=0,diagonal=False,optical=False,original_input_sha256=RAW_SHA,labels_sha256=t['labels_sha256'],ordinary_sha256=digest.hexdigest(),catalog_sha256=cat['sha256'])
    result=dict(**flags,routed_channels=vf['routed'],crossings=vf['crossings'],transitions=vf['transitions']if valid else None,length_m=vf['length_m']if valid else None,runtime_s=t['solver_runtime_s'],seed=11,unrouted=vf['unrouted'],routed_fraction=vf['routed_fraction'],unique_pairs=vf['unique_pairs'],max_transitions=vf['max_transitions']if valid else None,vertical_mm=vf['vertical_mm']if valid else None,min_3d_radius_mm=vf['min_3d_radius_mm'],min_3d_clearance_um=vf['min_3d_clearance_um'],geometry_violations=vf['violations'],unresolved=vf['unresolved'],first_full_s=t['first_full_s'] if phase_ok else None,dp_calls=t['calls'],candidate_evaluations=j,independent_geometry_pass=vf['geometry_valid'],board_pass=valid,scope=vf['scope'],status=status,retained_labels=retained,label_fraction=rawfinal['retained_fraction'],termination=t['stop_reason'])
    runtime=dict(group=g,**{k:v for k,v in t.items()if k.endswith('_s')or k.endswith('_dp')},dp_calls=j,construction_joint_dp=sum(b-a for a,b in joint_intervals),generated=cat['options'],evaluated=j,ejected=int(stat['ejected']),joint_attempts=int(stat['multi_attempted']),committed=int(stat['multi_committed']),rollbacks=int(stat['rolled_back']),stop_reason=t['stop_reason'])
    hist=[];prev=0;prevk=0;best=None
    for x in prog:
        sec=float(x['elapsed_s']);n=int(x['routed']);calls=int(x['calls']);rm=int(x['ejected'])+int(x['joint_displaced'])
        if n==1024 and int(x['crossings'])==0 and phase_ok:
            v=(int(x['transitions']),float(x['length_mm'])/1000)
            best=min(best,v)if best else v
        hist.append(dict(group=g,stage=x['stage'],iteration=int(x['pass']),elapsed_s=sec,dp_calls=calls,routed_zero=n,unrouted=1024-n,crossings=int(x['crossings']),removed_this_interval=rm-prev,cumulative_removed=rm,construction_ejected=int(x['ejected']),joint_blockers=int(x['joint_displaced']),joint_committed=int(x['multi_committed']),first_full_s=t['first_full_s']if best else None,best_transitions=best[0]if best else None,best_length_m=best[1]if best else None))
        prev=rm
    check('monotone',all(a['elapsed_s']<=b['elapsed_s'] and a['dp_calls']<=b['dp_calls'] for a,b in zip(hist,hist[1:]))and hist[-1]['dp_calls']==j)
    check('no_crossings',all(h['crossings']==0 for h in hist)and vf['crossings']==0)
    table(d/'Convergence_History.csv',hist)
    return result,switches,vs,det,runtime,hist,circuits,tests
def main():
    allrows=[group(*g) for g in cfg['groups']]
    data,mods,valid,det,times,hist,channels,tests=zip(*allrows)
    def flat(groups):return [x for g in groups for x in g]
    control={}
    for a,b,what in [(0,1,'layer'),(0,2,'geometry'),(1,3,'geometry'),(2,3,'layer')]:
        x,y=mods[a],mods[b];name=x['group']+' vs '+y['group']
        control[name]=all(x[k]==y[k] for k in ['kernel_sha256','threads','seed','wall_cap_s','round_limit','post_dp_cap','pre_routed','diagonal','optical','ordinary_sha256','original_input_sha256','crossing_free_routing']) and ((x['layer_optimization']!=y['layer_optimization'] and x['catalog_sha256']==y['catalog_sha256'] and x['geometric_optimization']==y['geometric_optimization']) if what=='layer'else (x['layer_optimization']==y['layer_optimization']and x['labels_sha256']==y['labels_sha256'] and x['geometric_optimization']!=y['geometric_optimization'] and x['catalog_sha256']!=y['catalog_sha256']))
    ok=all(control.values())and all(all(r.values()) for r in tests)
    watch=[]
    for t in times:
        elapsed=t['solver_runtime_s'];host=t['including_process_exit_s'];limit=cfg['wall_limit_s']
        watch.append(dict(group=t['group'],cap_s=limit,final_after_snapshot_s=elapsed,including_process_exit_s=host,exit_and_notification_s=host-elapsed,overhead_beyond_cap_s=max(0,host-limit),solver_within_cap=elapsed<=limit,original_host_and_solver_check=host<=limit and elapsed<=limit))
    export('Timing_Audit',watch)
    write(reports/'fairness.json',dict(pass_all=ok,scope='routing and written solution through final checkpoint inclusive',groups=dict(zip([x[0]for x in cfg['groups']],tests)),comparisons=control,host_exit_diagnostics=watch,all_host_exits_under_cap=all(x['original_host_and_solver_check'] for x in watch)))
    for name,items in [('Fig5b',data),('Module_Switches',mods),('Validation_Summary',flat(valid)),('Structure_Counts',flat(det)),('Stage_Times',times),('Convergence_History',flat(hist))]:
        export(name,list(items))
    table(out/'Channel_Status.csv',flat(channels))
    table(out/'Missing_Channels.csv',[x for x in flat(channels) if not x['routed']],list(dict.fromkeys(k for r in flat(channels) for k in r)))
    for r in data:print(r['group'],r['status'],r['routed_channels'],r['crossings'],r['transitions'],r['length_m'],r['runtime_s'])
    print('fairness',ok,control,[[k for k,b in r.items()if not b]for r in tests])
    require(ok,'check fairness report')
if __name__=='__main__':main()

