"""Independently price the two archived loss-aware designs, including all 2,562 crossings.
Only the final optional diagnostic reuses angular knots from a different model. It
computes no total losses and does not alter either design or budget."""
from optical_sources import *
from bisect import bisect_left, bisect_right
from collections import Counter
import zipfile

def archive():
    env=doc(OLD/'00_baseline_audit/environment.json')
    snapshot=OLD/'01_optical_model/source_snapshot.zip'
    check(env['snapshot_sha256']==record(snapshot),'legacy snapshot identity')
    with zipfile.ZipFile(snapshot) as z:
        for local,path in [
            (V1/'api/optical_model.py','RSoft_FINAL/api/optical_model.py'),
            (V1/'optical_database/planar_bending_loss.csv','RSoft_FINAL/optical_database/planar_bending_loss.csv'),
            (V1/'optical_database/s_bend_loss_final.csv','RSoft_FINAL/optical_database/s_bend_loss_final.csv'),
            (V2/'09_curve_fitting/engineering_model.json','optics/09_curve_fitting/engineering_model.json'),
            (V2/'10_optical_database/RSoft_7um_1310nm_OpticalDB_v2.0/optical_model.py',
             'optics/10_optical_database/RSoft_7um_1310nm_OpticalDB_v2.0/optical_model.py')]:
            check(hashlib.sha256(z.read(path)).hexdigest()==record(local),'cross-version file '+path)
    for source in [V2/'09_curve_fitting/model_api.py',OLD/'study.py',OLD/'replay_best.py',
                   OLD/'sensitivity.py',OLD/'01_optical_model/MODEL.md']:
        record(source)
    return env

def historical():
    v1={r['geometry']:r for r in stream(V1/'board_results/scheme_comparison.csv')}
    val={(r['scheme'],r['variant']):r for r in stream(V2/'11_board_evaluation/board_comparison.csv') if r['scope']=='fund'}
    groups=defaultdict(list)
    for r in stream(V2/'11_board_evaluation/route_budgets.csv.gz'):
        if r['scope']!='fund': continue
        check(not r['v2_absolute_board_loss_db'] and not r['v2_absolute_xt_db'],'no calibrated absolute budget')
        fixed=sum(float(r[k]) for k in ['propagation_db','complete_lift_db','planar_radiation_envelope_db'])
        near(fixed+float(r['v1_crossing_db']),r['v1_total_engineering_db'],'v1 route total dB')
        near(fixed+float(r['v2_hybrid_crossing_db']),r['v2_hybrid_budget_db'],'v2 route total dB')
        groups[r['scheme']].append(r)
    summaries=[]
    for tag,q in groups.items():
        check(len(q)==N and {int(r['route_id']) for r in q}==set(range(1,N+1)),'legacy board size')
        events=sum(int(r['crossing_event_count']) for r in q)//2
        check(events==int(v1[tag]['events']),'v1 count')
        for version,field in [('v1_replay','v1_total_engineering_db'),('v2_candidate_hybrid','v2_hybrid_budget_db')]:
            s=stats([float(r[field]) for r in q])
            for name in ['mean_db','median_db','p95_db','p99_db','max_db']:
                near(s[name],val[tag,version][name],'legacy aggregate dB')
                if version=='v1_replay':
                    near(s[name],v1[tag]['fund_loss_'+name.removesuffix('_db')],'v1 archive dB')
            summaries.append(dict(board=tag,scope='fund',version=version,crossings=events,**s))
    check(len(groups)==5,'legacy board number')
    write_csv('v1_v2_frozen.csv',summaries)
    return {int(r['route_id']):r for r in groups['variable_radius']}

def fullwave():
    accepted={}
    rejected=[]
    for r in stream(V2/'04_mesh_convergence/p0_native_observables.csv'):
        if r['port']!='P2' or float(r['distance_um'])!=10.0: continue
        if r['status']!='relative_candidate':
            rejected.append((r['scope'],float(r['angle_deg']),float(r['grid_um'])))
            check(r['status']=='invalid_incident' and float(r['grid_um']) in (.30,.32),'FullWAVE exclusion')
            continue
        v=-10*math.log10(float(r['pair_tail_ratio'])/float(r['control_tail_ratio']))
        near(v,r['excess_il_db'],'FullWAVE central paired dB')
        accepted[r['scope'],float(r['angle_deg']),float(r['grid_um'])]=v
    check(len(accepted)==56 and len(rejected)==16,'FullWAVE table size')
    out=[]
    for mode in ('fund','guided_relative_only'):
        for angle in (45,60,75,90):
            row=dict(scope=mode,angle_deg=angle)
            for step in (.25,.24,.20,.18,.15,.12,.10):
                row[f'grid_{step:.2f}_um_db']=accepted[mode,angle,step]
            row['change_018_to_010_db']=accepted[mode,angle,.10]-accepted[mode,angle,.18]
            row['abs_012_to_010_db']=abs(accepted[mode,angle,.10]-accepted[mode,angle,.12])
            out.append(row)
    write_csv('v2_fullwave_mesh.csv',out)

def nominal_pricing():
    raw=doc(V2/'09_curve_fitting/engineering_model.json')
    funcs={r['solver']:r for r in raw['segments'] if r['mode_scope']=='fundamental' and r['primary_in_solver']}
    lo,hi=funcs['BeamPROP'],funcs['FullWAVE']
    check(lo['model_type']=='pchip' and hi['model_type']=='inverse_sine','legacy curves')
    check(lo['grid_um']==.25 and hi['grid_um']==.18,'legacy angle grids')
    knots=lo['parameters']['knots_deg']
    coeff=lo['parameters']['coefficients_descending']
    origin,slope=hi['parameters']['coefficients']
    def price(a,bridge=0,*,left=False):
        check(5<=a<=90,'v2 crossing domain')
        if bridge and 40-bridge<a<40+bridge:
            t=(a-40+bridge)/(2*bridge)
            return (1-t)*price(40-bridge)+t*price(40+bridge)
        if a>=40 and not left:
            return origin+slope*(1/math.sin(math.radians(a))-1)
        j=min(len(knots)-2,bisect_right(knots,a)-1)
        dx=a-knots[j]
        c3,c2,c1,c0=coeff[j]
        return c0+dx*(c1+dx*(c2+c3*dx))
    return price

def base_rates():
    vertical={}
    for r in stream(V1/'optical_database/s_bend_loss_final.csv'):
        h=int(r['height_um'])
        for mode in SCOPES:
            value=-10*math.log10(float(r['bend_'+mode])/float(r['straight_'+mode]))
            near(value,r['l'+mode+'_db'],'v1 vertical ratio dB')
        vertical[h]=float(r['lfund_db'])
    rates=defaultdict(float)
    for v in stream(V1/'optical_database/planar_bending_loss.csv'):
        radius=float(v['radius_mm'])
        rates[radius]=max(rates[radius],float(v['max_abs_computed_db_per_cm']))
    rr=sorted(rates)
    def planar(radius):
        if radius in rates: return rates[radius]
        i=bisect_left(rr,radius)
        check(0<i<len(rr),'legacy bend radius domain')
        return max(rates[rr[i-1]],rates[rr[i]])
    return vertical,planar

def geometry_cost(r,vertical,planar):
    lengths=[]; turns=[]; lifts=[]
    for p in r['parts']:
        if p['kind']=='transition':
            R=float(p['radius_mm'])
            h=abs(float(p['z1'])-float(p['z0']))
            check(R==15,'legacy vertical radius')
            near(round(h*1000),h*1000,'legacy height um',1e-7)
            lifts.append(vertical[round(h*1000)])
            lengths.append(2*R*math.acos(1-h/(2*R)))
        else:
            check(p['kind']=='flat','unexpected legacy transition')
            for q in p['primitives']:
                if q['kind']=='arc':
                    length=q['radius']*abs(q['sweep'])
                    turns.append(planar(q['radius'])*length/10)
                else:
                    check(q['kind']=='line','flat primitive')
                    length=math.dist(q['p0'],q['p1'])
                lengths.append(length)
    check(len(lifts)==int(r['n_transitions']),'legacy transition count')
    return math.fsum(lengths),math.fsum(turns),math.fsum(lifts),len(lifts)

def angular_sensitivity(events):
    """A new common-angle check, independent of all noncrossing costs."""
    knots=sorted((float(r['angle_deg']),float(r['through_db']),float(r['width_db'])) for r in
                 stream(CROSS/'file_mode/node_validation.csv') if r['scope']=='fund')
    theta=[q[0] for q in knots]
    check(len(knots)==75 and theta[0]==5 and theta[-1]==90,'angle domain')
    weights={}
    for tag,rset in events.items():
        weights[tag]=[0.]*len(knots)
        for v in rset:
            a=float(v['angle_deg'])
            j=max(1,bisect_left(theta,a))
            check(theta[j-1]<=a<=theta[j],'cross-angle support')
            frac=(a-theta[j-1])/(theta[j]-theta[j-1])
            weights[tag][j-1]+=2*(1-frac)/N
            weights[tag][j]+=2*frac/N
    out=[]
    for j,(a,y,r) in enumerate(knots):
        b,t=weights['VR'][j],weights['LA'][j]
        d=t-b
        ends=(d*max(0,y-r),d*(y+r))
        out.append(dict(angle_deg=a,node_db=y,width_db=r,VR_weight=b,LA_weight=t,VR_angular_db=b*y,
                        LA_angular_db=t*y,delta_db=d*y,shared_node_low_db=min(ends),shared_node_high_db=max(ends)))
    write_csv('angle_only_diagnostic.csv',out)
    return {k:math.fsum(r[k] for r in out) for k in ['VR_angular_db','LA_angular_db','delta_db','shared_node_low_db','shared_node_high_db']}

def main():
    env=archive()
    reference=historical()
    fullwave()
    price=nominal_pricing()
    vertical,planar=base_rates()
    boards=[]; bands=[]; all_events={}; all_sens={}
    original_sens={(r['scheme'],int(r['bridge_half_width_deg']),float(r['alpha_db_cm'])):r
                   for r in stream(OLD/'06_sensitivity_analysis/propagation_bridge.csv')}
    for tag,scheme,sub,bfile,mfile in [
        ('VR','variable_radius','00_baseline_audit/variable_radius','per_route_loss.csv.gz','raw_replay.json'),
        ('LA','variable_radius_theta5','08_best_solutions','per_route_loss.csv','metrics.json')]:
        folder=OLD/sub
        expected=doc(folder/mfile)
        designs=doc(folder/'routes_l3d.json')['routes']
        events=rows(folder/'crossing_events.csv')
        all_events[tag]=events
        saved={int(r['route_id']):r for r in stream(folder/bfile)}
        check(len(designs)==len(saved)==N,'v2 designs')
        by_id=defaultdict(list); counts=Counter(); summ=defaultdict(list)
        for e in events:
            a=float(e['angle_deg'])
            c=price(a)
            for key in ('a','b'):
                near(c,e['loss_'+key+'_db'],'v2 directional price dB',1e-8)
                rid=int(e['route_'+key])
                by_id[rid].append(a)
            grp='5-10' if a<=10 else '10-20' if a<=20 else '20-40' if a<40 else '40-90'
            counts[grp]+=1
            summ[grp].append(2*c/N)
        for grp in ('5-10','10-20','20-40','40-90'):
            bands.append(dict(board=tag,bin_deg=grp,physical_events=counts[grp],
                              directional_crossing_mean_db=math.fsum(summ[grp])))
        geom={}
        for r in designs:
            rid=int(r['route_id'])
            check(rid not in geom,'duplicate route ID')
            L,b,z,n=geometry_cost(r,vertical,planar)
            crossing=math.fsum(price(a) for a in by_id[rid])
            v=dict(length_mm=L,propagation_db=L/200,planar_bend_db=b,complete_lift_db=z,crossing_db=crossing,
                   total_db=L/200+b+z+crossing)
            for k,x in v.items(): near(x,saved[rid][k],'v2 '+k,1e-8)
            if tag=='VR': near(v['total_db'],reference[rid]['v2_hybrid_budget_db'],'v2 frozen VR dB',1e-8)
            check(len(by_id[rid])==int(saved[rid]['crossings']),'route crossing count')
            geom[rid]={**v,'lifts':n}
        pairs=len({tuple(sorted([int(e['route_a']),int(e['route_b'])])) for e in events})
        s=stats([r['total_db'] for r in geom.values()])
        for k in ('mean_db','p95_db','p99_db','max_db','equivalent_db'): near(s[k],expected[k],'legacy '+k,1e-8)
        near(s['mean_power'],expected['eta'],'legacy linear mean')
        check(len(events)==expected['events'] and pairs==expected['pairs'],'events and pairs')
        contributions={k:mean([r[k] for r in geom.values()]) for k in ('propagation_db','planar_bend_db','complete_lift_db','crossing_db')}
        boards.append(dict(board=tag,scope='fund',physical_events=len(events),pairs=pairs,lifts=sum(r['lifts'] for r in geom.values()),
                           length_m=math.fsum(r['length_mm'] for r in geom.values())/1000,**s,**contributions,
                           mean_per_direction_db=contributions['crossing_db']*N/(2*len(events)),
                           shallow_n=counts['5-10']+counts['10-20'],shallow_db=math.fsum(summ['5-10']+summ['10-20'])))
        for h in (0,2,5):
            for alpha in (.03,.05,.07):
                xs=[v['length_mm']*alpha/10+v['planar_bend_db']+v['complete_lift_db']+
                    math.fsum(price(a,h) for a in by_id[rid]) for rid,v in geom.items()]
                result=stats(xs)
                for k in ['mean_db','p95_db','p99_db','max_db']:
                    near(result[k],original_sens[scheme,h,alpha][k],'v2 bridge '+k,1e-8)
                all_sens[tag,h,alpha]=result['mean_db']
    sens=[dict(bridge_half_width_deg=h,alpha_db_cm=a,VR_db=all_sens['VR',h,a],LA_db=all_sens['LA',h,a],
               LA_minus_VR_db=all_sens['LA',h,a]-all_sens['VR',h,a]) for h in (0,2,5) for a in (.03,.05,.07)]
    write_csv('v2_pair.csv',boards)
    write_csv('v2_angle_bands.csv',bands)
    write_csv('v2_bridge.csv',sens)
    v,b=boards
    finish('legacy',dict(revision=env['git']['1217'],v2_event_count=sum(len(x) for x in all_events.values()),
           PCHIP_left_limit_db=price(40,left=True),FullWAVE_at_40_db=price(40),jump_db=price(40)-price(40,left=True),
           crossing_reduction_percent=100*(1-b['crossing_db']/v['crossing_db']),
           shallow_share_of_crossing_saving=(v['shallow_db']-b['shallow_db'])/(v['crossing_db']-b['crossing_db']),
           total_delta_db=b['mean_db']-v['mean_db'],bridge_delta_range_db=[min(x['LA_minus_VR_db'] for x in sens),max(x['LA_minus_VR_db'] for x in sens)],
           separate_angle_only_diagnostic=angular_sensitivity(all_events)))
if __name__=='__main__': main()
