"""Verify the portable numerical exhibits in Revision 02. Python 3.10+ standard library.
This is a replay of existing geometry, lookup prices and certificates. No optimization,
electromagnetic simulation, new routing, or fabrication test is performed. Read-only.
"""
import sys, math, hashlib, csv, json, bisect, gzip, subprocess
from pathlib import Path
from collections import Counter
if not __debug__:
    raise SystemExit('Audit requires assertions. Run without -O or PYTHONOPTIMIZE.')
sys.dont_write_bytecode=True
S=Path(__file__).resolve().parent
Q=S.parent/'05_Research_Audit'
D=S/'Data'
Y=S.parent/'02_Figures'
sys.path.insert(0,str(S/'Geometry'))
from curve_metrics import board_metrics

def rows(f):
    with (gzip.open if f.suffix=='.gz' else open)(f,'rt',encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))
def read(f):
    return json.loads(gzip.decompress(f.read_bytes()) if f.suffix=='.gz' else f.read_bytes())
def tag(r):
    return hashlib.sha256(json.dumps(r,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def near(a,b,eps=1.e-10):
    assert abs(float(a)-float(b))<=eps,(a,b,eps)
def avg(a):
    assert len(a)==1024
    return math.fsum(a)/1024
def p95(a):
    s=sorted(a)
    return .15*s[971]+.85*s[972]
def data(stem):
    return rows(D/stem)
def info(*args):
    print(*args,flush=True)
N=set(range(1,1025))
ports=rows(Y/'data/F1_ports.csv')
pd={}
for i,r in enumerate(ports,1):
    a,b=r['side0'],r['side1']
    rel='same' if a==b else 'opposite' if {a,b} in ({'N','S'},{'E','W'}) else 'adjacent'
    pd[i]=dict(source_endpoint=r['src'],target_endpoint=r['dst'],source_side=a,target_side=b,
               source_x_mm=r['x0_mm'],source_y_mm=r['y0_mm'],target_x_mm=r['x1_mm'],
               target_y_mm=r['y1_mm'],interface_z_mm=int(r['z_um'])/1000,relation=rel)

assert len(pd)==1024 and {int(r['route_id']) for r in ports}==N
assert len({r[k] for r in ports for k in ('src','dst')})==2048
assert all(p['source_endpoint']==r['src'] and p['target_endpoint']==r['dst'] for r in ports for p in [pd[int(r['route_id'])]])
assert sum(p['relation']=='same' for p in pd.values())==368
assert pd[741]['source_endpoint']=='E02:2:8' and pd[741]['target_endpoint']=='N08:2:2'
groups={int(t['route_id']):t['manual_group'] for t in data('initial_assignment.csv')}
assert set(groups)==N and sorted(Counter(groups.values()).values())==[16,16,40,40,64,64,64,64,656]
for i in N:assert bool(groups[i])==(pd[i]['relation']=='same')
history=data('initial_repair.csv')
assert [(int(r['budget']),int(r['world_valid']),json.loads(r['failed_route_ids']))for r in history]==[(600,1021,[219,220,221]),(1200,1024,[])]
leads=data('lead_repair.csv')
assert {(int(r['route_id']),r['side']) for r in leads}=={(k,s)for k in (219,220,221)for s in ('source','target')}
assert len(leads)==6
for r in leads:
    near(r['lead_before_mm'],.25)
    near(r['lead_after_mm'],8.)
    near(math.dist([float(r[c+'_before_mm']) for c in 'xy'],[float(r[c+'_after_mm']) for c in 'xy']),7.75)
cr=data('construction_routes.csv.gz')
runs={r['case']:r for r in data('construction_runs.csv')}
assert len(cr)==5120 and set(runs)=={'initial','seed11','seed23','seed37','seed51'}
for name,r in runs.items():
    q=read(Q/'checks'/f'{name}_receipt.json')
    counts=q['counts']
    assert r['route_file_sha256']==q['routes_file_sha256']
    assert q['geometry_pass'] and q['contract_pass'] and q['validator_consistency_passed']
    assert int(r['violations_on_routed'])==q['violation_count']==0
    assert not r['matched_v3_mean_db']
    assert int(r['fixed_groups'])==368 and int(r['frozen_curves'])==368*(name!='initial')
    if name!='initial':assert q['manual_geometry_mismatches']==0
    t=[a for a in cr if a['case']==name]
    assert len(t)==1024 and {int(a['route_id']) for a in t}==N
    assert all(a['manual_group']==groups[int(a['route_id'])] for a in t)
    miss=sorted(int(a['route_id']) for a in t if a['valid_geometry']=='0')
    assert miss=={'seed23':[201,228],'seed37':[225]}.get(name,[])
    hist=Counter(int(a['lifts']) for a in t if int(a['valid_geometry']))
    assert sum(hist.values())==int(r['routed'])==q['routed']==counts['routed']
    assert 1024-q['routed']==int(r['missing'])==q['failed']==len(miss)
    assert int(r['complete'])==int(q['routed']==1024)
    assert hist=={0:int(r['direct']),2:int(r['two'])}
    assert hist[0]==counts['direct_routes'] and 2*hist[2]==int(r['lifts_on_routed'])==counts['transitions']
    assert int(r['crossings_on_routed'])==counts['same_plane_crossings']
    near(r['length_mm_on_routed'],counts['total_length_mm'],1.e-6)
    info(name,'connected',q['routed'],'missing IDs',miss,'height changes',dict(hist),'violations on routed paths',q['violation_count'])
info('Grouped start and four frozen controls verified. Empty entries for unmeasured budgets retained.')

price={r['id']:r for r in data('component_prices.csv.gz')}
recipes=data('route_recipes.csv.gz')
lib=data('library_costs.csv.gz')
assert len(lib)==9427 and len(price)==10403 and len(recipes)==12499
standalone={(r['board'],int(r['route_id'])):r for r in recipes if r['board']!='LIB'}
indexed={int(r['index']):r for r in recipes if r['board']=='LIB'}
assert len(standalone)==3072 and set(indexed)==set(range(9427))
fields={'planar_block':'planar_bend_db','transition':'vertical_transition_db','through_ramp':'through_ramp_db',
        'long_ramp':'long_ramp_db','skew_turn':'skew_turn_db'}
charges=['propagation_db',*fields.values(),'crossing_db']
def amount(recipe,scope,cross=0.):
    by_kind=Counter()
    by_kind['propagation_db']=float(recipe['length_mm'])/200.
    by_kind['crossing_db']=cross
    used=Counter()
    for key in json.loads(recipe['component_ids']):
        c=price[key]
        by_kind[fields[c['kind']]]+=float(c[scope+'_db'])
        used[c[scope+'_status']]+=1
    return by_kind,used
def parts_equal(charges_by_kind,r):
    for k in charges:near(charges_by_kind[k],r[k])
def identical(r,s):
    for k in ['route_hash','route_id','lifts']:assert r[k]==s[k],(k,r[k],s[k])
    near(r['length_mm'],s['length_mm'],2.e-8)
selected={'O0':{},'O2':{}}
for index,c in enumerate(lib):
    rec=indexed[index]
    identical(rec,c)
    assert str(index)==c['index']
    for scope in ('fund','guided'):
        part,flags=amount(rec,scope)
        near(math.fsum(part.values()),c[scope+'_db'])
        if scope=='fund':
            parts_equal(part,c)
            assert round(math.fsum(part.values())*1.e9)==int(c['mean_cost_ndb'])
    for design,m in selected.items():
        if int(c[design+'_selected']):
            i=int(c['route_id'])
            assert i not in m
            m[i]=index
assert all(set(m)==N for m in selected.values())
assert sum(int(k['guarded_blocks'])>0 for k in lib)==276
for b,n in [('O0',0),('O2',41)]:assert sum(int(lib[idx]['guarded_blocks'])>0 for idx in selected[b].values())==n
ix=selected['O2'][421]
assert ix==3435 and int(lib[ix]['unconverged'])==1
assert '6ea50494bf4209ca7a7e' in json.loads(indexed[ix]['component_ids'])
assert price['6ea50494bf4209ca7a7e']['fund_status']=='unconverged'
for i in N:
    assert indexed[selected['O0'][i]]['route_hash']==standalone['O0',i]['route_hash']
info('Rebuilt both receiver budgets for 9,427 candidates using the archived component IDs and prices.')

def crossing_costs(events,scope):
    nodes=sorted((float(r['angle_deg']),float(r['F_db']))for r in rows(S/'Optics/data/crossing_nodes.csv') if r['scope']==scope)
    assert len(nodes)==75
    values=Counter()
    for _,i,j,_,_,a in events:
        assert nodes[0][0]<=a<=nodes[-1][0]
        p=max(1,min(bisect.bisect_left(nodes,(a,)),len(nodes)-1))
        (lo,u),(hi,v)=nodes[p-1:p+1]
        val=u+(v-u)*(a-lo)/(hi-lo)
        values[i]+=val
        values[j]+=val
    return values
def reduced(route):
    return dict(route_id=route['route_id'],parts=[({k:b[k] for k in ('kind','z_mm','primitives')} if b['kind']=='flat' else b) for b in route['parts']])
def r741(events):
    incident=[(z,i+j-741,x,y,a) for z,i,j,x,y,a in events if 741 in (i,j)]
    drawn=[(int(r['z']),int(r['other']),float(r['x']),float(r['y']),float(r['angle'])) for r in rows(Y/'data/initial_741.csv')]
    assert len(incident)==len(drawn)==44
    for a,b in zip(sorted(incident),sorted(drawn)):
        assert a[:2]==b[:2]
        for u,v in zip(a[2:],b[2:]):near(u,v,1.e-6)


tab={(r['board'],r['scope'],int(r['route_id'])):r for r in data('route_optics.csv.gz')}
boards={(r['board'],r['scope']):r for r in data('board_metrics.csv')}
assert len(tab)==8192 and len(boards)==8
for name,file in [('initial','Base'),('V','V'),('Z8204','Z8204'),('O0','Z1778'),('O2','O2')]:
    curves=read(Y/f'data/F5_{file}.json.gz')
    h,m,e=board_metrics(curves,pd)
    assert set(m)==N and len(curves)==1024
    byid={r['route_id']:r for r in curves}
    assert all(r['source_endpoint']==pd[i]['source_endpoint'] and r['target_endpoint']==pd[i]['target_endpoint'] for i,r in byid.items())
    info(name,'reconstructed length mm',h['length_mm'],'changes',h['transitions'],'same-level events',len(e))
    if name=='initial':
        r741(e)
        assert h['transitions']==int(runs[name]['lifts_on_routed'])==1848
        assert len(e)==int(runs[name]['crossings_on_routed'])==12338
        near(h['length_mm'],runs[name]['length_mm_on_routed'],1.e-6)
        for c in cr:
            if c['case']==name:assert int(c['lifts'])==m[int(c['route_id'])]['transitions']
        continue
    digests={i:tag(reduced(r) if name=='V' else r) for i,r in byid.items()}
    for scope in ('fund','guided'):
        board=boards[name,scope]
        assert int(board['same_level_events'])==len(e) and int(board['changes'])==h['transitions']
        assert dict(Counter(str(r['transitions']) for r in m.values()))==json.loads(board['histogram'])
        near(h['length_mm']/1000.,board['total_length_m'],1.e-9)
        cx=crossing_costs(e,scope)
        total={};amounts={};maxerr=0.;lack=0
        for i in range(1,1025):
            z=tab[name,scope,i]
            rec=indexed[selected[name][i]] if name in selected else standalone[name,i]
            identical(z,rec)
            assert z['route_hash']==digests[i]
            assert int(z['lifts'])==m[i]['transitions'] and int(z['unknown_terms'])==0
            assert int(z['crossing_events'])==m[i]['crossing_incidence']
            near(z['length_mm'],m[i]['length_mm'],2.e-8)
            by_kind,usage=amount(rec,scope,cx[i])
            parts_equal(by_kind,z)
            assert int(z['n_unconverged'])==usage['unconverged']
            lack+=int(usage['unconverged']>0)
            amounts[i]=by_kind
            total[i]=math.fsum(by_kind.values())
            near(total[i],z['total_db'])
            maxerr=max(maxerr,abs(float(z['crossing_db'])-cx[i]))
        assert lack==int(board['affected_unconverged'])
        for k in charges:near(avg([v[k]for v in amounts.values()]),board[k])
        near(avg(total.values()),board['mean_db'])
        near(p95(total.values()),board['p95_db'])
        near(max(total.values()),board['peak_db'])
        assert max(total,key=total.get)==int(board['peak_id'])
        near(avg([10**(-v/10) for v in total.values()]),board['equal_input_transmission'])
        info(' ',scope,'mean',round(avg(total.values()),9),'peak',round(max(total.values()),9),
             'affected',lack,'max crossing difference',format(maxerr,'.3g'))
for r in data('differences.csv'):
    a,b=[boards[r[k],'fund'] for k in ('original','alternative')]
    def delta(f):return float(a[f])-float(b[f])
    gain=delta('mean_db')
    other=gain-delta('propagation_db')-delta('crossing_db')
    near(gain,r['mean_reduction_db'])
    for k in ['propagation','crossing','bends_and_height_changes']:
        v=other if k=='bends_and_height_changes' else delta(k+'_db')
        near(v,r[k+'_db'])
        near(v/gain,r[k+'_share'])
    near(float(b['equal_input_transmission'])/float(a['equal_input_transmission'])-1.,r['equal_input_relative_increase'])
switches={int(r['route_id']):r for r in data('library_switches.csv')}
assert len(switches)==452
for i in N:
    z0,z2=tab['O0','fund',i],tab['O2','fund',i]
    assert (i in switches)==(z0['route_hash']!=z2['route_hash'])
    if i not in switches:continue
    c=switches[i]
    assert c['from_sha']==z0['route_hash'] and c['to_sha']==z2['route_hash']
    for k in ['length_mm','lifts',*charges,'total_db']:
        near(float(z2[k])-float(z0[k]),c['delta_'+('db' if k=='total_db' else k)])
profile=data('profile_costs.csv.gz')
assert len(profile)==9427
for i,r in enumerate(profile):
    assert int(r['index'])==i and all(r[k]==lib[i][k] for k in ('route_hash','route_id'))
    assert int(r['v3'])==int(lib[i]['mean_cost_ndb'])
scores=data('O2_scenario_rank.csv')
assert len(scores)==22 and {r['profile'] for r in scores}==set(profile[0])-{'index','route_hash','route_id'}
rises=0;stats=Counter()
for row in scores:
    k=row['profile']
    base,peak=[{i:int(profile[idx][k])*1.e-9 for i,idx in selected[n].items()} for n in ('O0','O2')]
    pa,pb=max(base.values()),max(peak.values())
    ma,mb=avg(base.values()),avg(peak.values())
    assert mb<ma
    for v,f in [(ma,'reference_mean_db'),(mb,'mean_db'),(pa,'reference_peak_db'),(pb,'peak_db'),
                (mb-ma,'delta_mean_db'),(pb-pa,'delta_peak_db'),(p95(peak.values()),'p95_db')]:
        near(v,row[f],1.05e-9)
    assert max(peak,key=peak.get)==int(row['worst_id'])
    assert round((pb-pa)*1.e9)==int(row['delta_peak_ndb'])
    rises+=int(pb>pa)
    stats[max(peak,key=peak.get)]+=1
assert rises==11 and stats=={610:16,421:2,611:2,643:2}
detail=data('profile_worst_routes.csv')
assert len(detail)==88
for row in detail:
    k=row['profile']
    i=int(row['route_id'])
    u,v=[{t:int(profile[kid][k]) for t,kid in selected[b].items()} for b in ('O0','O2')]
    for b,values in [('O0',u),('O2',v)]:
        assert int(row[b+'_index'])==selected[b][i]
        assert int(row[b+'_peak_id'])==max(values,key=values.get)
        near(row[b+'_db'],values[i]*1.e-9)
    near(row['board_delta_db'],(max(v.values())-max(u.values()))*1.e-9)
    near(row['route_delta_db'],(v[i]-u[i])*1.e-9)
    if k.endswith('width_plus'):assert v[610]<u[610]==max(u.values())<v[421]==max(v.values())
whole=[r for r in rows(S/'Optics/data/whole_route_checks.csv') if r['scope']=='fund']
assert len(whole)==15 and len({(r['board'],r['route_id'])for r in whole})==11
assert sum(t['inside_local_range']=='False' for t in whole)==11
for t in whole: near(float(t['whole_db'])-float(t['additive_db']),t['difference_db'])
assert {t['route_id'] for t in (min(whole,key=lambda r:float(r['difference_db'])),max(whole,key=lambda r:float(r['difference_db'])))}=={'118'}
assert all(t['board']=='Z1778'for t in whole if t['route_id']=='610')
grid=next(t for t in rows(S/'Optics/data/grid_counts.csv')if t['scope']=='fund' and t['set']=='real_and_controls')
assert [int(grid[q])for q in ['n','converged_tested_grids','candidate','unconverged']]==[184,38,131,15]
assert len(rows(S/'Optics/data/xt_scope.csv'))==27 and all(int(t['direct_native_resolved'])==0 for t in rows(S/'Optics/data/xt_scope.csv'))
info('22 archived price profiles re-evaluated at the same two selections, mean reduced in 22, peak higher in',rises)
info('Peak-first worst channel frequencies',dict(stats))
for path,flags in [('Geometry/check_bounds.py',[]),('Geometry/replay_selection.py',[]),
                   ('Geometry/level_exclusion.py',[]),('Data/paired_reversal.py',[]),
                   ('Matched_v2/replay.py',[]),('Write_order/check_screen.py',[]), ('Write_order/verify_order.py',['--standalone']),
                   ('../05_Research_Audit/verify_tables.py',[])]:
    info('Running',path)
    subprocess.run([sys.executable,'-B',str(S/path),*flags],cwd=S,check=True)
info('PASS. Portable numerical exhibits agree. This does not validate the optical model experimentally.')

