"""Reproduce the control screen and verify the untouched blank worksheet.
Only existing records are loaded. No propagation, layout search or measurement is run.
Use --refresh only to regenerate the packaged INPUTS from the named local archives.
Never enter observations into the baseline CSV. Work on a copy in a separate location.
"""
from pathlib import Path
from collections import Counter
import csv,gzip,io,json,math,hashlib,sys,argparse
D=Path(__file__).resolve().parent
P=D.parents[1]
F=P/'02_Figures/data'
S=P/'04_Supplementary'
O=S/'Optics'
sys.path[:0]=[str(O)]
from verify_domain import canonical
import optical_sources as src
def read(p):
    with (gzip.open if p.suffix=='.gz' else open)(p,'rt',encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def near(a,b,tol=1.e-10):
    if abs(float(a)-float(b))>=tol:raise ValueError((a,b))
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf8')
def sha(x):return hashlib.sha256(x).hexdigest()
def packed(p):return json.loads(gzip.decompress(p.read_bytes()))
def emit(name,entries,write):
    out=io.StringIO()
    w=csv.DictWriter(out,fieldnames=entries[0].keys(),lineterminator='\n')
    w.writeheader();w.writerows(entries)
    if write:(D/name).write_text(out.getvalue(),encoding='utf-8-sig',newline='\n')
    else:assert (D/name).read_text('utf-8-sig')==out.getvalue(),name
names={'V':'variable_radius','Z8204':'Z8204','O0':'O0','O1':'O1','O2':'O2'}
boards=['V','Z8204','O0']
def main(refresh):
    t={(a['board'],int(a['route_id']),a['scope']):a for a in read(F/'F5_F6_channels.csv.gz') if a['board'] in names.values()}
    def v(b,i,s='fund'):return t[names[b],i,s]
    price={(int(r['height_um']),s):float(r[s+'_db']) for r in read(F/'F4_transition.csv') for s in ['fund','guided']}
    g={b:{r['route_id']:r for r in packed(F/('F5_'+k+'.json.gz'))}for b,k in zip(boards,['V','Z8204','Z1778'])}
    port={int(r['route_id']):r for r in read(F/'F1_ports.csv')}
    def simple(r):
        return all(p['kind']=='transition' or (p['kind']=='flat' and all(a['kind']=='line' for a in p['primitives'])) for p in r['parts'])
    items=[]
    screen=Counter()
    for i in range(1,1025):
        if any(int(v(b,i)['crossing_events']) for b in boards):continue
        screen['no_events']+=1
        if not all(simple(g[b][i])for b in boards):continue
        screen['straight_and_vertical']+=1
        a=dict(route_id=i)
        for b in boards:
            rr=g[b][i]
            steps=[round(1000*(p['z1']-p['z0']))for p in rr['parts'] if p['kind']=='transition']
            assert len(steps)==int(v(b,i)['lifts']) and sum(steps)==0
            x=0.
            for u in rr['parts']:
                if u['kind']=='flat':x+=math.fsum(math.dist(z['p0'],z['p1'])for z in u['primitives'])
                else:
                    near(u['radius_mm'],15.)
                    x+=30.*math.acos(1.-abs(u['z1']-u['z0'])/30.)
            near(x,v(b,i)['length_mm'],2e-8)
            a[b+'_steps_um']=' '.join(f'{z:+d}' for z in steps)
            a[b+'_length_mm']=f'{x:.10f}'
            for s in ('fund','guided'):
                ref=v(b,i,s)
                val=x/200.+math.fsum(price[abs(h),s] for h in steps)
                near(val,ref['total_db'])
                for k in ('crossing_db','planar_bend_db','spatial_db'):near(ref[k],0.)
                a[b+'_'+s+'_db']=f'{val:.12f}'
        a['both_two']=int(len(a['V_steps_um'].split())==len(a['O0_steps_um'].split())==2)
        a['different_span_at_two']=int(a['both_two'] and abs(int(a['V_steps_um'].split()[0]))!=abs(int(a['O0_steps_um'].split()[0])))
        for s in ('fund','guided'):
            a['O0_minus_V_'+s+'_db']=f"{float(v('O0',i,s)['total_db'])-float(v('V',i,s)['total_db']):.12f}"
        items.append(a)
    assert screen=={'no_events':377,'straight_and_vertical':7}
    assert sum(a['both_two']for a in items)==5
    vertical=[a['route_id']for a in items if a['different_span_at_two']]
    assert vertical==[136,511]
    emit('control_screen.csv',items,refresh)
    print('PASS geometry-only screen: 1024 -> 377 -> 7 -> 5 -> IDs 136 and 511. Repriced seven controls in both receivers.')
    # Register source paths. The original V hash uses the segment-log representation.
    extra=packed(S/'Data/paired_channel_geometry.json.gz')
    groups=[('V',136),('O0',136),('V',511),('O0',511),('O0',118),('Z8204',136),('Z8204',511)]+[
        (b,i)for i in [741,426] for b in boards]
    geometries=D/'review_geometries.json.gz'
    if refresh:
        mapref={r['ID']:r for r in read(P/'05_Research_Audit/实验数据来源核对表.csv')}
        ir={r['source']:r for r in read(O/'data/budgets_sources.csv')}
        f=src.V3/'03_real_geometry_simulations/planar_crossing/event_charges.csv.gz'
        assert sha(f.read_bytes())==ir[src.rel(f)]['sha256']
        events=[r for r in read(f) if r['board']=='variable_radius' and int(r['source']) in [426,741]]
        data={}
        for b,k in zip(boards,['B05','B08','B12']):
            p=mapref[k]['source'];r=(src.V3/p[5:]) if p.startswith('SP3D/') else src.PROJECT/p
            assert sha(r.read_bytes())==mapref[k]['sha256']
            a=json.loads(r.read_text('utf-8-sig'))['routes']
            for row in a:
                i=row['route_id'];raw=canonical(row) if b=='V' else row
                assert sha(canon(raw))==v(b,i)['route_hash'],(b,i)
                assert (row['source_endpoint'],row['target_endpoint'])==(port[i]['src'],port[i]['dst'])
                if (b,i) in groups or (b=='V' and any(int(w['neighbor'])==i for w in events)):
                    data[b+'-'+str(i)]=raw
        geometries.write_bytes(gzip.compress(canon(data),mtime=0))
        emit('V_incident_arms.csv',sorted(events,key=lambda e:(int(e['source']),float(e['station_mm']))),True)
    g2=packed(geometries)
    events=read(D/'V_incident_arms.csv')
    for i in (741,426):
        q=[r for r in events if int(r['source'])==i]
        assert len(q)==len(set(r['event']for r in q))==int(v('V',i)['crossing_events'])
        for s in ('fund','guided'):near(math.fsum(float(w[s+'_db'])for w in q),v('V',i,s)['crossing_db'])
    assert {(k.split('-')[0],int(k.split('-')[1])) for k in g2}==set(groups)|{('V',int(a['neighbor']))for a in events}
    for key,r in g2.items():
        b,i=key.split('-');assert sha(canon(r))==v(b,int(i))['route_hash']
    for b,rr in extra.items():
        for r in rr:
            i=r['route_id']
            assert sha(canon(r))==v(b,i)['route_hash']
            groups.append((b,i))
    assert len(set(groups))==len(groups)==52
    work=[]
    for b,i in groups:
        u=v(b,i)
        event=int(u['crossing_events'])
        purpose=('vertical_matched' if i in vertical and b!='Z8204' else 'grid_diagnostic' if i==118 else
                 'multiple_transitions' if i in vertical else 'figure_S6' if i in [426,741] else
                 'same_geometry_control' if i==643 else 'nominal_peak' if i==610 else
                 'tail_shift' if i in [614,615] else 'remaining_optical')
        ui=port[i]
        expected=float(u['total_db']);cross=float(u['crossing_db'])
        work.append(dict(group=purpose,board=b,route_id=i,src=ui['src'],dst=ui['dst'],route_sha256=u['route_hash'],
                geometry_key=b+'-'+str(i) if b+'-'+str(i) in g2 else 'paired_channel_geometry/'+b+'/'+str(i),
                crossing_arms=event,model_all_fund_db=f'{expected:.12f}',model_X_fund_db=f'{cross:.12f}',
                model_isolated_fund_db=f'{expected-cross:.12f}',model_all_guided_db=f"{float(v(b,i,'guided')['total_db']):.12f}",
                model_isolated_guided_db=f"{float(v(b,i,'guided')['total_db'])-float(v(b,i,'guided')['crossing_db']):.12f}",
                comparison='specify_neighbors_or_isolated' if event else 'isolated',proposed_status='NOT_RUN',
                run_id='',same_setting_pair='',solver_version='',config_hash='',grid_window_boundary='',launch_reference_receiver='',
                alpha_db_per_cm='',propagation_included='',neighbor_ids='',output_fund_db='',output_guided_db='',coverage_flags='',
                raw_output_path='',raw_sha256='',review_note=''))
    emit('validation_template.csv',work,refresh)
    print('PASS 52 pending worksheet entries. Geometry hashes agree. 18 incident V arms. No new propagation calculations.')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without -O.')
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--refresh',action='store_true',help='Rebuild frozen templates from local archive. Store filled forms separately.')
    main(a.parse_args().refresh)

