"""Read-only comparison performed after the four searches. No input to the router."""
from pathlib import Path
import sys, re, itertools, math
from collections import Counter,defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'02_SourceCode'))
from experiment import *
locked=check()
A=BASE.parent/'Fig5a_Replication_20270102_201059'/'Znew'
old=BASE.parent/'Fig5b_Ablation_Seed11_20270102_202535'
D=BASE/'09_Origin_Data'
R=BASE/'10_Reports'
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def plans(f):
    out=defaultdict(list)
    with f.open('r',encoding='ascii') as stream:
        for header in stream:
            if not header.strip():continue
            i,src,ini,n,*family=map(int,header.split())
            pieces=[]
            for k in range(n):
                p=list(map(float,next(stream).split()))
                if p[0]==2:
                    for _ in range(int(p[-1])):next(stream)
                else:assert len(p)==11
                pieces.append(p)
            out[i].append((src,ini,family[0]if family else 0,pieces))
    return out
def same(u,v):
    # Check matching primitive sequences, directed endpoints, lengths, centers, radii and signed sweeps.
    # The arc start angle is determined modulo a full turn by the first point and center.
    return len(u)==len(v) and all(x[0]==y[0]!=2 and max(abs(x[j]-y[j]) for j in (1,2,3,4,5,6,7,8,10))<=1e-7 for x,y in zip(u,v))
def seq(l):
    data={}
    for line in l.read_text().splitlines():
        m=re.match(r'^(\d+) reroute \d+ conflicts (\d+) cells (\d+) jumps (\d+) best ',line)
        if m:
            i,a,b,c=map(int,m.groups());data[i]=(a,b,c)
    return data
def readpairs(p):
    return {tuple(sorted(map(int,line.split()))) for line in p.read_text().splitlines()if line.strip()}
def xy(r):return float(r['x_mm']),float(r['y_mm'])
assert (R/'validate.log').exists() and read(R/'fairness.json')['pass_all']
status=rows(D/'Channel_Status.csv')
main=rows(D/'Fig5b.csv')
cols=rows(D/'Module_Switches.csv')
assert len(main)==len(cols)==4 and len(status)==4096 and len(set(x['kernel_sha256']for x in cols))==1
missing={(x['group'],int(x['route_id'])) for x in rows(D/'Missing_Channels.csv')}
assert missing=={(x['group'],int(x['route_id'])) for x in status if x['routed']=='False'}
allids=set(range(1,1025));observed={};coarse=[]
for (g,name,on,geo,d),m in zip(G,main):
    assert m['group']==g and m['seed']=='11' and m['termination']=='round_limit'
    assert m['transitions']==m['length_m']==m['first_full_s']==''and m['board_pass']=='False'
    v=BASE/d; n=v/'native'
    prog=rows(n/'progress.csv')
    sw={int(t['iteration']):t for t in prog if t['stage']=='weave'}
    assert sorted(sw)==list(range(761))
    wlog=seq(n/'weave.log')
    assert all(wlog[i]==tuple(int(sw[i][k]) for k in ['conflict_pairs','conflict_cells','transitions_all']) for i in sw)
    b=min(sw,key=lambda i:wlog[i][0]*3+wlog[i][1]+wlog[i][2]*.00001)
    ids={int(t['route_id']) for t in status if t['group']==g}
    assert ids==allids
    marked={i for group,i in missing if group==g}
    assert marked==set(read(v/'failure_record.json')['pending_ids'])==set(read(v/'incomplete.json')['pending_ids'])
    assert len(marked)==int(m['unrouted'])==1024-int(m['routed_channels'])
    assert len(rows(v/'Convergence_History.csv'))==len(prog)
    for ts,i in [('best_diagnostic',b),('terminal_all',760),('final',760)]:
        folder=BASE/'08_Validation'/g/ts
        ref=read(folder/'validation.json');out=read(v/ts/'review.json')
        assert sha(v/ts/'routes.json')==ref['geometry_sha256']==out['geometry_sha256']
        assert ref['source_sha256']==RAW_SHA
        assert ref['geometry_valid']==(ts=='final') and not ref['passed'] and ref['unresolved']==0
        channels=rows(folder/'channels.csv')
        nets={int(t['route_id'])for t in channels}
        assert nets==(ids-marked if ts=='final' else ids)
        assert len(channels)==len(nets)==ref['routed'] and ref['ports_checked']==len(nets)*2
        assert sum(int(t['transitions'])for t in channels)==out['transitions']
        assert abs(sum(float(t['length_mm'])for t in channels)/1000.-out['length_m'])<1e-7
        events=rows(folder/'events.csv');events_by=defaultdict(list)
        for t in events:
            a,c=sorted([int(t['route_a']),int(t['route_b'])])
            assert a!=c and a in nets and c in nets
            ck=events_by[a,c,int(t['z_um'])]
            assert all(math.dist(k,xy(t))>1e-4 for k in ck)
            ck.append(xy(t))
        ev={(a,c)for a,c,z in events_by}
        issues=read(folder/'issues.json') if (folder/'issues.json').exists() else []
        assert (len(issues)==0)==(ref['violations']==0)
        fails={tuple(sorted((e['a'][0],e['b'][0]))) for e in issues if 'a'in e and 'b'in e and e['status']=='violation'}
        assert len(events)==out['crossings']==ref['crossings'] and len(ev)==out['unique_pairs']==ref['crossing_pairs']
        if ts=='final':
            assert out['min_3d_clearance_um']>=50 and out['min_3d_radius_mm']>=15 and not issues and not events
            continue
        pairs=readpairs(n/('best.moves.conflicts'if ts=='best_diagnostic'else'final.moves.conflicts'))
        assert len(pairs)==wlog[i][0] and out['transitions']==wlog[i][2] and abs(out['length_m']-float(sw[i]['length_all_m']))<1e-7
        pending={k for pair in pairs for k in pair}
        assert len(pending)==int(sw[i]['pending'])
        assert (ev|fails)<=pairs, (g,ts,(ev|fails)-pairs)
        if ts=='terminal_all':
            assert marked==pending and int(m['terminal_all_crossings'])==len(events)
            assert int(m['terminal_all_unique_pairs'])==len(ev) and len(pairs)==int(m['native_pending_pairs'])
        row=dict(group=g,stage=ts,iteration=i,sweep_s=sw[i]['elapsed_s'],native_pairs=len(pairs),affected=len(pending),uncontested=1024-len(pending),real_events=len(events),real_pairs=len(ev),clearance_failing_pairs=len(fails),clearance_only_pairs=len(fails-ev),native_only_pairs=len(pairs-(ev|fails)),verified_violations=ref['violations'],board_pass=ref['passed'])
        coarse.append(row);print(row)
    observed[g]=wlog
table(D/'Saved_States.csv',coarse)
print('channel validation and log audit passed',len(status),len(missing))
a_src=A/'paths.in';a_log=A/'first_zero.log'
d4=BASE/G[-1][-1]
b_src=d4/'catalogue/paths.in'
h=plans(a_src);j=plans(b_src)
assert set(h)==set(j)==allids
pick={int(t['route_id']):t for t in rows(d4/'native/selected.csv')}
relation={int(t['route_id']):t['relation']for t in status if t['group']=='B4'}
match=[]
for i in sorted(h):
    a0,a1,af,az=h[i][0]
    x=pick[i];kk=int(x['key'])
    b0,b1,bf,bz=j[i][kk]
    assert b0==a0 and int(x['family'])==bf and int(x['initial_label'])==b1
    match.append(dict(route_id=i,relation=relation[i],same_initial_level=a1==b1,matched_by_catalogue=any(same(az,p[-1])for p in j[i]),same_selected_path=same(az,bz),selected_family=bf,same_level_and_path=a1==b1 and same(az,bz)))
table(D/'A_B4_Input_Comparison.csv',match)
summary=[]
for g in ['all','same','opposite','adjacent']:
    sub=[r for r in match if r['relation']==g or g=='all']
    r=dict(relation=g,total=len(sub),**{k:sum(p[k]for p in sub)for k in ['same_initial_level','matched_by_catalogue','same_selected_path','same_level_and_path']})
    print(r);summary.append(r)
table(D/'A_B4_Input_Counts.csv',summary)
a=seq(a_log);assert min(i for i in a if a[i][0]==0)==462
trajectory=[]
for i in range(761):
    row=dict(iteration=i,A_native_pairs=a[i][0] if i in a else None,A_cells=a[i][1] if i in a else None)
    for g in observed:row[g+'_native_pairs']=observed[g][i][0]
    trajectory.append(row)
table(D/'A_B_Conflict_Trace.csv',trajectory)
for i in [0,50,100,200,300,400,462,536,760]: print(trajectory[i])
oldlog=old/'09_Origin_Data/Fig5b.csv'
aB={'note':'Comparison only after independent verification. A and previous B were not inputs to the four searches.','old_B4':rows(oldlog)[-1],'A_sources':{str(p):sha(p)for p in [a_src,a_log,oldlog]},'matched_primitives':'Compare corresponding directed primitive endpoints, length, radius, center, signed sweep to 1e-7. Only the projected path primitives are compared. Height plans excluded.','B4_files':{rel(p):sha(p)for p in [b_src,d4/'native/selected.csv',d4/'native/progress.csv']},'matched':summary,'saved':coarse}
write(R/'postcheck.json',aB)

b3=BASE/G[2][-1]
pick3={int(t['route_id']):t for t in rows(b3/'native/selected.csv')}
assert sha(b3/'catalogue/catalog.json.gz')==sha(d4/'catalogue/catalog.json.gz')
changed=[dict(route_id=i,relation=relation[i],B3_key=pick3[i]['key'],B4_key=pick[i]['key'],B3_family=pick3[i]['family'],B4_family=pick[i]['family'],changed=pick3[i]['key']!=pick[i]['key'])for i in sorted(h)]
print('changed projections when layer enabled',sum(q['changed']for q in changed))
table(D/'B3_B4_Choices.csv',changed)
detail=[];track=[]
for ts,what in [('best_diagnostic','best'),('terminal_all','final')]:
    folder=BASE/'08_Validation'/'B4'/ts
    occurrences=Counter(tuple(sorted([int(t['route_a']),int(t['route_b'])]))for t in rows(folder/'events.csv'))
    fails=Counter(tuple(sorted([t['a'][0],t['b'][0]]))for t in read(folder/'issues.json') if 'a'in t and 'b'in t and t['status']=='violation')
    pairs=readpairs(d4/'native'/(what+'.moves.conflicts'));track.append(pairs)
    for x,y in sorted(pairs):
        e,f=occurrences[x,y],fails[x,y]
        detail.append(dict(stage=ts,route_a=x,route_b=y,relation_a=relation[x],relation_b=relation[y],kind='same_level_crossing' if e else ('clearance_only' if f else 'native_only'),crossing_events=e,clearance_witnesses=f))
table(D/'B4_Residual_Pairs.csv',detail)
print('native overlap',len(track[0]&track[1]),sorted(track[0]&track[1]))
old_timing=old/'07_B4_FullMethod/timing.json'
old_trace=old/'07_B4_FullMethod/Convergence_History.csv'
assert read(old_timing)['stop_reason']=='wall' and rows(old_trace)[-1]['routed_zero']=='868'
aB.update(B4_shared_native_pairs=len(track[0]&track[1]),B3_B4_choice_changes=sum(q['changed']for q in changed),old_source_hashes={str(p):sha(p)for p in [old_trace,old_timing,old/'02_SourceCode/02_Router/kernel.cpp']})
write(R/'postcheck.json',aB)

