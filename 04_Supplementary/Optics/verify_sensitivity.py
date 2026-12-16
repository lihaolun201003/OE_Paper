"""Design mechanisms and conditional stress tests from frozen geometry and tables.

Recalculates nominal channel 610 charges, the shared-height decomposition,
the selected R4 upper objective, and local offset witnesses without solving.
"""
from collections import Counter
from optical_sources import *

def angle():
    x,y=rows(OUTPUT/'v2_pair.csv')
    n,m=[int(t['physical_events']) for t in (x,y)]
    c,d=[float(t['mean_per_direction_db']) for t in (x,y)]
    count=(m-n)*(c+d)/N
    mix=(m+n)*(d-c)/N
    net=float(y['crossing_db'])-float(x['crossing_db'])
    near(count+mix,net,'angular decomposition')
    return dict(symmetric_count_db=count,symmetric_mean_charge_db=mix,net_crossing_db=net)

def route_610():
    catalogue={r['id']:r for r in stream(DB/'library.csv')}
    selections={(q['board'],int(q['route_id'])):int(q['index']) for q in stream(MILP/'selection_map.csv.gz') if q['board'] in ('O0','O1','O2','O3','E2')}
    pay={(r['board'],int(r['route_id'])):r for r in stream(MILP/'per_route_loss.csv') if r['board'] in ('O0','O1','O2','O3') and r['scope']=='fund'}
    by_option={int(r['index']):r for r in stream(V3/'01_geometry_extraction/route_recipes.csv.gz') if r['board']=='LIB'}
    out=[]
    anatomy=defaultdict(Counter)
    for b in ('O0','O1','O2','O3','E2'):
        path=doc(MILP/b/'routes_ramp.json')['routes']
        for i,r in enumerate(path,1):
            j=selections[b,i]
            opt=by_option[j]
            check(identity(r)==opt['route_hash'],'geometry identity')
            signed=[round(1000*(p['z1']-p['z0'])) for p in r['parts'] if p['kind']=='transition']
            ids=['V'+str(abs(h)) for h in signed]
            check(ids==json.loads(opt['vertical_ids']),'vertical sequence')
            anatomy[b].update(ids)
            if i!=610:continue
            check(not json.loads(opt['special']),'peak channel geometry type')
            length=0.
            for p in r['parts']:
                if p['kind']=='flat':
                    for x in p['primitives']:
                        length+=math.dist(x['p0'],x['p1']) if x['kind']=='line' else x['radius']*abs(x['sweep'])
                else:
                    R=p['radius_mm']
                    length+=2*R*math.acos(1-abs(p['z1']-p['z0'])/(2*R))
            near(length,opt['length_mm'],'route 610 length')
            prop=length/200
            vertical=sum(float(catalogue[k]['fund_db']) for k in ids)
            planar=sum(float(catalogue[k]['fund_db']) for k in json.loads(opt['planar_ids']))
            total=prop+vertical+planar
            if (b,i) in pay:near(total,pay[b,i]['total_db'],'route 610 budget')
            out.append(dict(board=b,route=i,index=j,length_mm=length,lifts=len(ids),signed_steps_um=json.dumps(signed),
                            propagation_db=prop,planar_db=planar,vertical_db=vertical,total_db=total))
    write_csv('peak_route_610.csv',out)
    shifts=[]
    for b in ('O1','O2','O3'):
        for i in range(1,N+1):
            old,new=pay['O0',i],pay[b,i]
            if old['lifts']!=new['lifts']:
                shifts.append(dict(board=b,route=i,old_lifts=int(old['lifts']),new_lifts=int(new['lifts']),
                          delta_lifts=int(new['lifts'])-int(old['lifts']),delta_db=float(new['total_db'])-float(old['total_db'])))
    write_csv('lift_changes.csv',shifts)
    data=[]
    for k in sorted((a for a in catalogue if catalogue[a]['kind']=='transition'),key=lambda s:int(s[1:])):
        x=float(catalogue[k]['fund_db'])
        counts={b:anatomy[b][k] for b in anatomy}
        data.append(dict(height_um=int(k[1:]),fund_db=x,**counts,O2_minus_O0_mean_db=x*(counts['O2']-counts['O0'])/N))
    write_csv('height_counts.csv',data)
    same=sum(int(pay['O2',i]['lifts'])==int(pay['O0',i]['lifts']) for i in range(1,N+1))
    return dict(unchanged_lift_counts=same,O2_add_or_remove=dict(Counter(str(r['delta_lifts']) for r in shifts if r['board']=='O2')),
                O2_peak_minus_O0_db=out[2]['total_db']-out[0]['total_db'],
                vertical_difference_db=out[2]['vertical_db']-out[0]['vertical_db'])

def robust32():
    folder=MILP/'robust32'
    extra=folder/'R4'
    config=doc(extra/'solution.json')
    gate=doc(extra/'validation.json')
    for name,digest in config['spec']['source_hashes'].items():
        check(record(V3/name)==digest,'R4 basis')
    data=rows(MILP/'candidate_costs.csv')
    mapping={(int(r['route_id']),int(r['variant'])):int(r['index']) for r in data}
    chosen={}
    for tag in ('O0','R3','R4'):
        metadata=doc((extra if tag=='R4' else MILP/tag)/'solution.json')
        chosen[tag]=[mapping[i,q] for i,q in enumerate(metadata['selected_indices'],1)]
        check(len(chosen[tag])==N and sum(int(data[j]['lifts']) for j in chosen[tag])==1778,'height cap')
    check(record(extra/'routes_ramp.json')==gate['board_sha256'],'robust design digest')
    design=doc(extra/'routes_ramp.json')['routes']
    check(len(design)==N and all(identity(t)==data[j]['route_hash'] for t,j in zip(design,chosen['R4'])),'R4 geometry selection')
    allowed=doc(MILP/'R3/solution.json')['spec']['dropped']
    check(len(data)-len(allowed)==8318 and set(allowed).isdisjoint(chosen['R4']),'R4 admissibility')
    matrices=[rows(MILP/'ceilings'/k) for k in ('profile_costs.csv.gz','process_costs.csv.gz')]
    for matrix in matrices:
        check(len(matrix)==9427 and all(v['route_hash']==data[j]['route_hash'] for j,v in enumerate(matrix)),'profile order')
    deltas={b:{} for b in chosen}
    out=[]
    for r in stream(folder/'scenarios.csv'):
        key=r['scenario']
        mode=int(key in matrices[1][0])
        matrix=matrices[mode]
        ref=[int(matrix[j][key]) for j in chosen['O0']]
        for b,subset in chosen.items():
            costs=[int(matrix[j][key]) for j in subset]
            change=sum(costs)-sum(ref)
            delta_max=max(costs)-max(ref)
            better=sum(x<y for x,y in zip(costs,ref))
            worse=sum(x>y for x,y in zip(costs,ref))
            check(delta_max<=0,'scenario peak')
            near(-change/(N*1e9),r[b+'_mean_gain_db'],'scenario mean objective')
            near(-delta_max/1e9,r[b+'_peak_gain_db'],'scenario peak objective')
            near(worse,r[b+'_worse'],'individual penalties')
            deltas[b][key]=change
            out.append(dict(board=b,scenario=key,kind=r['type'],mean_db=sum(costs)/(N*1e9),peak_db=max(costs)/1e9,
                            mean_delta_db=change/(N*1e9),peak_delta_db=delta_max/1e9,better=better,worse=worse))
    check(len(out)==96 and deltas['R4']==config['profile_delta_sum_ndb'],'scenario matrix')
    value=max(deltas['R4'].values())
    check(value==config['max_delta_ndb'],'R4 selected maximum')
    for f in ('verified_minimax.json','verified_alternate.json'):
        archive=doc(extra/f)
        check(archive['solution']==record(extra/'solution.json') and archive['proof']==record(extra/archive['certificate']),'archived bounds hash')
        check(archive['upper']==archive['lower']==value,'reported bound consistency')
    write_csv('robust_profiles_32.csv',out)
    return {b:dict(least_favorable=max(deltas[b],key=deltas[b].get),worst_mean_delta_db=max(deltas[b].values())/(N*1e9)) for b in ('R3','R4')}

def offset():
    folder=V3/'12_robustness/registration/local'
    summary={r['tag']:r for r in stream(folder/'summary.csv') if float(r['support_mm'])==2 and float(r['bump_um'])==.25}
    result=[]
    for tag in ('O0','O2'):
        path=MILP/tag/'routes_ramp.json'
        r=summary[tag]
        check(record(path)==r['source_sha'],'registration design')
        board=doc(path)['routes']
        length=float(r['support_mm'])
        amp=float(r['bump_um'])/1000
        min_radius=length**2/(4*math.pi**2*amp)
        slope=3*math.sqrt(3)*math.pi*amp/(4*length)
        near(min_radius,r['local_min_R_mm'],'offset radius')
        near(slope,r['peak_added_slope'],'offset slope')
        used=set()
        def validate(q):
            ids=(int(q['lower']),int(q['upper']))
            check(ids[0]!=ids[1],'distinct routes')
            margin=[]
            vectors=[]
            for i,kind,k in zip(ids,('lower','upper'),('lo','hi')):
                flat=board[i-1]['parts'][int(q[kind+'_part'])]
                line=flat['primitives'][int(q[kind+'_line'])]
                check(line['kind']=='line','offset witness segment')
                xy=[float(q['x_mm']),float(q['y_mm'])]
                total=math.dist(line['p0'],line['p1'])
                st=math.dist(line['p0'],xy)
                ed=math.dist(xy,line['p1'])
                near(st,q['pos_'+k+'_mm'],'position along segment mm',1e-7)
                near(st+ed,total,'segment containment mm',1e-7)
                near(flat['z_mm'],q['z_'+k+'_mm'],'segment height')
                margin.extend([st,ed])
                vectors.append([(x-y)/total for x,y in zip(line['p1'],line['p0'])])
            near((float(q['z_hi_mm'])-float(q['z_lo_mm']))*1000,50,'adjacent levels um')
            near(2*min(margin),q['max_support_mm'],'available support',1e-7)
            v,w=vectors
            angle=math.degrees(math.atan2(abs(v[0]*w[1]-v[1]*w[0]),abs(v[0]*w[0]+v[1]*w[1])))
            near(angle,q['angle_deg'],'transverse angle',1e-7)
            return tuple(sorted(ids))
        contacts=0
        pairs=set()
        routes=set()
        for q in stream(folder/(tag+'_crossings.csv.gz')):
            if float(q['max_support_mm'])<length+1e-8:continue
            pair=validate(q)
            contacts+=1
            routes.update(pair)
            pairs.add(pair)
        check((contacts,len(routes),len(pairs))==(int(r['admissible_crossings']),int(r['incident_routes']),int(r['exposed_pairs'])),'registered contacts')
        for q in stream(folder/(tag+'_disjoint.csv')):
            if float(q['support_mm'])!=length:continue
            chosen=validate(q)
            check(chosen in pairs and float(q['max_support_mm'])>=length and used.isdisjoint(chosen),'simultaneous witnesses')
            used.update(chosen)
        check(len(used)==2*int(r['simultaneous_shortfalls_at_least']),'witness count')
        result.append(dict(board=tag,archived_contacts_verified=contacts,exposed_route_pairs=len(pairs),routes=len(routes),
                        disjoint_pairs=len(used)//2,disturbed_routes=len(used),support_mm=length,peak_um=amp*1000,
                        nominal_um=50,disturbed_um=50-2000*amp,local_min_radius_mm=min_radius,max_added_slope=slope))
    write_csv('offset_witnesses.csv',result)
    return result

if __name__=='__main__':
    finish('sensitivity',dict(historical_v2=angle(),bottleneck=route_610(),R4_upper_replay=robust32(),registration=offset()))
