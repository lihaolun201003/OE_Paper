"""Reprice archived matched trials and test whether count ties can explain lower loss.

No optimizer, propagation calculation or network request is run. The local --refresh
option reads complete geometry and reconstructs all events of the in-scope arms.
Default mode replays saved per-move ledgers, pairs and conditional price comparisons.
"""
from pathlib import Path
from collections import Counter
import math,sys,json,gzip,csv,hashlib,io,argparse
from bisect import bisect_right
HERE=Path(__file__).resolve().parent
S=HERE.parent
P=S.parent
PACK=HERE/'matched_inputs.json.gz'
sys.path[:0]=[str(S/'Optics'),str(S/'Geometry')]
import optical_sources as src
L=src.OLD
seeds=[17,41,83]
groups=['G4','variable_radius']
names={'variable_radius':'V','G4':'G4'}
def near(a,b,tol=2e-10):
    assert abs(float(a)-float(b))<tol,(a,b,tol)
def normcsv(rows):
    f=io.StringIO();w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader();w.writerows(rows)
    return f.getvalue()
def publish(n,t,write):
    target=HERE/n
    if write:target.write_text(t,encoding='utf-8',newline='\n')
    else:assert target.read_text('utf8')==t,n
def percentile(x,f):
    x=sorted(x);a=(len(x)-1)*f;k=math.floor(a)
    return x[k]+(x[k+1]-x[k])*(a-k)

def refresh():
    from curve_metrics import board_metrics
    import verify_legacy as legacy
    src.SOURCE.clear()
    config=src.doc(L/'experiment_config.json')
    assert config['seeds']==seeds and config['shared_geometry_proposals_per_arm']==768
    for p in ('experiment.py','bank.py','study.py','10_reports/METHODS.md','validate.py'):
        src.record(L/p)
    pmap=src.PROJECT/'OpticalWaveguideRouter2D/experiments/COLD_START_20_HEIGHT_1024/10_best_valid/assignment_1024.csv'
    ports={int(i['route_id']):i for i in src.rows(pmap)}
    p01=src.PROJECT/'OpticalWaveguideRouter2D/outputs/manual_c4_new_connectivity/NEW_MANUAL_CSV_1024_FULL_CAMPAIGN/inputs/connectivity_1024.csv'
    assert src.record(p01)=='a4c9333742e46dbd3531b35ede0aa411c493515a2e57c33f8c30af06224f5dd1'
    with (P/'02_Figures/data/F1_ports.csv').open(encoding='utf-8-sig') as f:
        endpoints={int(t['route_id']):(t['src'],t['dst'])for t in csv.DictReader(f)}
    assert len(endpoints)==len(ports)==1024
    comparisons={r['run']:r for r in src.rows(L/'comparison.csv') if r['stage']=='matched' and r['mode'] in ('A','B')}
    budgets={r['run']:r for r in src.rows(L/'10_reports/search_budget.csv') if r['mode'] in ('A','B')}
    assert set(comparisons)==set(budgets) and len(budgets)==24
    v,pl=legacy.base_rates();cross=legacy.nominal_pricing()
    raw=src.doc(src.V2/'09_curve_fitting/engineering_model.json')
    segments={r['solver']:r['parameters'] for r in raw['segments'] if r['mode_scope']=='fundamental' and r['primary_in_solver']}
    overlay=[e for e in src.stream(L/'00_baseline_audit/replay/event_model_overlay.csv.gz') if e['scope']=='fund' and e['v2_matched_native_candidate_db']]
    assert len(overlay)==1 and (overlay[0]['scheme'],int(overlay[0]['source_route']),int(overlay[0]['destination_route']))==('G4',723,743)
    special=[e for e in src.rows(L/'00_baseline_audit/G4/crossing_events.csv') if e['loss_a_db']!=e['loss_b_db']]
    assert len(special)==1
    z=special[0];assert z['structure']=='arc_arc' and (int(z['route_a']),int(z['route_b']))==(723,743)
    native=float(z['loss_a_db'])
    near(native,overlay[0]['v2_substitute_db']);near(z['loss_b_db'],cross(float(z['angle_deg'])))
    data={'inputs':{},'curve':segments,'native_db':native,'screen':[]}
    flag=[]
    for tag in ('G4','variable_radius','G6','G7'):
        bank=src.doc(L/f'04_joint_geometry_optimization/{tag}_bank.json')
        bad=src.doc(L/f'07_final_validation/all_options_{tag}/engineering/validation.json')
        excluded=sorted({int(a[k]) for a in bad['violations'] if a['kind']!='flat_arc_radius_not_r15' for k in ('route_id','other_route') if a.get(k)})
        alternatives={m['id']:m for m in bank['moves'] if m['id'] not in excluded}
        assert len(alternatives)=={'G4':62,'variable_radius':79,'G6':42,'G7':34}[tag]
        base_dir=L/'00_baseline_audit'/tag
        original={m['route_id']:m for m in src.doc(base_dir/'routes_l3d.json')['routes']}
        startrows=src.rows(base_dir/'per_route_loss.csv.gz')
        assert len(original)==len(startrows)==1024
        if tag in groups:
            base=[float(a['total_db']) for a in sorted(startrows,key=lambda a:int(a['route_id']))]
            n0=sum(int(a['crossings']) for a in startrows)//2
            e={str(i):dict(delta_n=len(m['new_angles'])-len(m['old_angles']),changes=m['changes']) for i,m in alternatives.items()}
            data['inputs'][tag]=dict(n0=n0,base=base,moves=e,records=[])
        for seed in seeds:
            for arm in ('A','B'):
                key=f'{tag}_{arm}_5_{seed}';r=comparisons[key];b=budgets[key]
                run=src.doc(L/f'05_angle_constraint_experiments/runs/{key}.json')
                assert run['start']==tag and run['mode']==arm and run['excluded_options']==excluded
                assert run['seed']==seed and run['steps']==int(b['steps'])==768 and not run['pilot']
                assert run['theta']==int(b['theta'])==5 and len(alternatives)==run['option_count']==int(b['option_count'])
                assert r['geometry_validation_pass']=='True' and run['status']==b['status']=='searched'
                assert len(run['history'])==12 and run['history'][-1]['step']==768
                valid=src.doc(L/r['validation']);rr=src.doc(L/r['geometry'])['routes']
                assert valid['validation_pass'] and valid['geometry_sha256']==src.record(L/r['geometry'])
                geom={x['route_id']:x for x in rr}
                assert len(geom)==int(r['routes'])==1024 and len(run['route_ids'])==len(set(run['route_ids']))
                trial=original.copy()
                for i in run['route_ids']:trial[i]=alternatives[i]['route']
                assert trial==geom
                assert all((g['source_endpoint'],g['target_endpoint'])==endpoints[i]for i,g in geom.items())
                heights=Counter(round(abs(a['z1']-a['z0'])*1000) for g in rr for a in g['parts'] if a['kind']=='transition')
                assert {str(h):n for h,n in heights.items()}==json.loads(r['lift_heights_um'])
                above=sum(n for h,n in heights.items() if h>450)
                assert (above==0)==(tag in groups)
                if above:assert above==heights[700]==4
                note=dict(archive_start=tag,arm=arm,seed=seed,steps=768,options=len(alternatives),
                          routes=len(geom),max_height_um=max(heights),above_450_um=above,
                          decision='included' if not above else 'excluded_at_450_um',
                          geometry_sha256=valid['geometry_sha256'],geometry=r['geometry'],validator=r['validation'])
                data['screen'].append(note)
                if above:continue
                t,metrics,ev=board_metrics(rr,ports)
                assert t['routed']==1024 and t['failed']==0 and t['transitions']==int(r['lift_count'])
                assert t['same_height_events']==int(r['events'])==run['events']==valid['independent_crossings']==int(b['events'])
                assert t['unordered_pairs']==int(r['pairs'])
                near(t['min_angle_deg'],r['min_angle_deg'],1e-6)
                intr={a['route_id']:legacy.geometry_cost(a,v,pl) for a in rr}
                length=math.fsum(u[0] for u in intr.values());near(length,r['total_length_mm'],2e-5)
                costs=[0.0]*1024
                angles=[];applied=[]
                for h,i,k,x,y,angle in ev:
                    value=cross(angle)
                    use=(i,k)==(723,743) and h==175 and abs(x-float(z['x_mm']))<1e-5 and abs(y-float(z['y_mm']))<1e-5 and abs(angle-float(z['angle_deg']))<2e-5
                    if use:
                        assert tag=='G4' and geom[i]['parts']==original[i]['parts'] and geom[k]['parts']==original[k]['parts']
                        applied.append(len(angles))
                    costs[i-1]+=native if use else value
                    costs[k-1]+=value
                    angles.append(angle)
                assert len(applied)==int(tag=='G4' and arm=='A')
                near(math.fsum(costs)/1024,r['crossing_db'])
                intrinsic=[intr[i][0]/200+intr[i][1]+intr[i][2]for i in range(1,1025)]
                total=[a+c for a,c in zip(intrinsic,costs)]
                avg=math.fsum(total)/1024
                for saved in (r['mean_db'],b['mean_db'],run['mean_db'],valid['optics']['mean_db']):near(avg,saved)
                near(max(total),run['max_db']);near(percentile(total,.95),run['p95_db'])
                data['inputs'][tag]['records'].append(dict(seed=seed,arm=arm,ids=run['route_ids'],mean_db=avg,events=len(ev),
                    lifts=t['transitions'],angles=angles,applied=applied,price_by_route=total,intrinsic=intrinsic,
                    length_mm=length,peak_db=max(total),p95_db=percentile(total,.95),archived_mean=float(r['mean_db'])))
    PACK.write_bytes(gzip.compress(json.dumps(data,separators=(',',':'),sort_keys=True).encode(),mtime=0))
    publish('matched_sources.csv',normcsv([src.SOURCE[n]for n in sorted(src.SOURCE)]),True)
    print(len(src.SOURCE),'registered input files. PASS 24 geometries, 12 in scope and 12 exceeding the present limit.')


def evaluate(write=False):
    data=json.loads(gzip.decompress(PACK.read_bytes()))
    assert Counter(r['decision'] for r in data['screen'])=={'included':12,'excluded_at_450_um':12}
    publish('trial_scope.csv',normcsv(data['screen']),write)
    native=data['native_db']
    lo=data['curve']['BeamPROP'];base,c=data['curve']['FullWAVE']['coefficients']
    def price(a,w=0):
        assert 5<=a<=90
        if w and abs(a-40)<w:
            h=(a-40+w)/(2*w)
            return (1-h)*price(40-w)+h*price(40+w)
        if a>=40:return base+c*(1/math.sin(math.radians(a))-1)
        knots=lo['knots_deg'];i=min(len(knots)-2,bisect_right(knots,a)-1)
        u=a-knots[i];d3,d2,d1,d0=lo['coefficients_descending'][i]
        return d0+u*(d1+u*(d2+u*d3))
    def scenario(r,w=0,alpha=.05,uniform=False):
        xsum=2*math.fsum(price(a,w)for a in r['angles'])
        if not uniform:xsum+=math.fsum(native-price(r['angles'][i],w) for i in r['applied'])
        return (math.fsum(r['intrinsic'])+(alpha-.05)*r['length_mm']/10+xsum)/1024
    mx=0.;rows=[];limits=[];sensitivity=[]
    for tag in groups:
        a=data['inputs'][tag];n0=a['n0'];bank={int(k):v for k,v in a['moves'].items()}
        costs={k:math.fsum(h['changes'].values())for k,h in bank.items()}
        dn={k:m['delta_n']for k,m in bank.items()}
        assert len(bank)=={'G4':62,'variable_radius':79}[tag]
        # Relax every interaction. Any count-minimizer reaching this count has
        # all negative increments on, all positive increments off and free zero ties.
        nmin=n0+sum(min(0,v)for v in dn.values())
        init=math.fsum(a['base'])
        floor=(init+math.fsum(costs[k] for k in bank if dn[k]<0 or (dn[k]==0 and costs[k]<0)))/1024
        relaxed=(init+math.fsum(min(0,k)for k in costs.values()))/1024
        # Independent second method. At each integer event count keep the lowest
        # attainable *accounting* value of subsets. No physical feasibility inferred.
        by_count={n0:init}
        for k in sorted(bank):
            updated=by_count.copy()
            for count,db in by_count.items():
                key=count+dn[k]
                updated[key]=min(updated.get(key,math.inf),db+costs[k])
            by_count=updated
        assert nmin==min(by_count)
        near(by_count[nmin]/1024,floor,2e-12)
        near(min(by_count.values())/1024,relaxed,2e-12)
        rec={(r['arm'],r['seed']):r for r in a['records']}
        assert len(rec)==6
        for r in a['records']:
            picked=set(r['ids'])
            assert picked.issubset(bank) and n0+sum(dn[k]for k in picked)==r['events']==len(r['angles'])
            v=a['base'].copy()
            for k in sorted(picked):
                for x,cost in bank[k]['changes'].items():v[int(x)-1]+=cost
            diff=max(abs(x-y)for x,y in zip(v,r['price_by_route']))
            assert diff<2e-10
            mx=max(mx,diff)
            avg=math.fsum(v)/1024
            near(avg,r['mean_db']);near(avg,r['archived_mean']);near(avg,scenario(r))
            near(max(v),r['peak_db']);near(percentile(v,.95),r['p95_db'])
            if r['arm']=='A':
                assert r['events']==nmin and avg>=floor-1e-12
                assert all(dn[k]<=0 for k in picked) and all(dn[k]>=0 for k in set(bank)-picked)
            else:assert r['events']>nmin and relaxed-1e-12<=avg<floor
        gaps=[]
        for seed in seeds:
            ra=rec['A',seed];rb=rec['B',seed]
            delta=rb['mean_db']-ra['mean_db']
            gaps.append(floor-rb['mean_db'])
            stress=[]
            for w in (0,2,5):
                for alpha in (.03,.05,.07):
                    z=scenario(rb,w,alpha)-scenario(ra,w,alpha)
                    stress.append(z)
                    sensitivity.append(dict(layout=names[tag],seed=seed,bridge_halfwidth_deg=w,alpha_db_cm=alpha,B_minus_A_db=f'{z:.12f}'))
            uniform=scenario(rb,uniform=True)-scenario(ra,uniform=True)
            assert max(stress)<0 and uniform<0
            rows.append(dict(layout=names[tag],seed=seed,options=len(bank),steps_per_arm=768,
                  events_A=ra['events'],events_B=rb['events'],lifts_A=ra['lifts'],lifts_B=rb['lifts'],
                  mean_A_db=f"{ra['mean_db']:.12f}",mean_B_db=f"{rb['mean_db']:.12f}",
                  B_minus_A_mdB=f'{1000*delta:.9f}',B_minus_A_db=f'{delta:.12f}',
                  count_tie_floor_db=f'{floor:.12f}',floor_minus_B_mdB=f'{1000*gaps[-1]:.9f}',
                  B_minus_A_uniform_angle_db=f'{uniform:.12f}',bridge_min_db=f'{min(stress):.12f}',bridge_max_db=f'{max(stress):.12f}'))
        limits.append(dict(layout=names[tag],base_events=n0,moves=len(bank),negative_dn=sum(x<0 for x in dn.values()),
               zero_dn=sum(x==0 for x in dn.values()),positive_dn=sum(x>0 for x in dn.values()),
               min_events=nmin,count_tie_loss_floor_db=f'{floor:.12f}',minimum_separation_mdB=f'{1000*min(gaps):.9f}'))
    for name,items in (('pairs.csv',rows),('tie_check.csv',limits),('sensitivity.csv',sensitivity)):
        publish(name,normcsv(items),write)
    print('PASS | six matched historical pairs, 12288 included route costs, max absolute replay error %.3g dB, 54 sensitivity checks.'%mx)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--refresh',action='store_true',help='Rebuild from the original local archives before checking.')
    p.add_argument('--write',action='store_true',help='Rewrite only derived CSV summaries from the compact archive.')
    opts=p.parse_args()
    if opts.refresh:refresh()
    evaluate(opts.write or opts.refresh)

