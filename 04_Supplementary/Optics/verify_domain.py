"""Query coverage of old VR / LA geometries against frozen v3 keys.
No approximation or replacement prices are used for missing records.
"""
from collections import Counter
from itertools import groupby
from optical_sources import *

def canonical(r):
    # v3/legacy.py reconstructs historical channels from a line/arc/transition ledger.
    # Only the route number and the geometry survive. Contiguous flats at the same
    # height are represented by a single run of primitives.
    parts=[]
    for p in r['parts']:
        if p['kind']=='transition':
            parts.append(p)
            continue
        check(p['kind']=='flat','historical geometry type')
        if not parts or parts[-1]['kind']!='flat' or parts[-1]['z_mm']!=p['z_mm']:
            parts.append(dict(kind='flat',z_mm=p['z_mm'],primitives=[]))
        parts[-1]['primitives'].extend(p['primitives'])
    return dict(route_id=r['route_id'],parts=parts)

def groups(route):
    # Follow the maximal run, signed curvature, mirror and joining rules in v3.
    for p in route['parts']:
        if p['kind']!='flat':continue
        for arc,items in groupby(p['primitives'],key=lambda t:t['kind']=='arc'):
            if not arc:continue
            pieces=[]
            for t in items:
                k=math.copysign(1,t['sweep'])/t['radius']
                length=t['radius']*abs(t['sweep'])
                if pieces and abs(pieces[-1][1]-k)<1e-13:
                    pieces[-1][0]+=length
                else:
                    pieces.append([length,k])
            sign=math.copysign(1,pieces[0][1])
            yield tuple((round(L,9),round(k*sign,12)) for L,k in pieces)

def main():
    for path in [V3/'scripts/recipes.py',V3/'scripts/legacy.py',DB/'optical_model.py']:record(path)
    lib={a['id']:a for a in stream(DB/'library.csv')}
    planar={tuple(map(tuple,json.loads(q['sequence_mm']))):q['id'] for q in lib.values() if q['kind']=='planar_block'}
    check(len(planar)==13414,'planar keys')
    frozen={(q['board'],int(q['route_id'])):q for q in stream(DB/'frozen_crossings.csv')}
    names=sorted({a for a,_ in frozen})
    check(names==['G4','G5','G6','G7','variable_radius'],'crossing archive')
    reference={int(q['route_id']):q for q in stream(V3/'01_geometry_extraction/route_recipes.csv.gz') if q['board']=='variable_radius'}
    check(len(reference)==N,'positive control')
    results=[]
    summary=[]
    gaps=defaultdict(list)
    contexts={}
    for tag,folder in [('VR',OLD/'00_baseline_audit/variable_radius'),('LA',OLD/'08_best_solutions')]:
        routes=doc(folder/'routes_l3d.json')['routes']
        incidents=Counter()
        local=contexts[tag]=defaultdict(list)
        events=rows(folder/'crossing_events.csv')
        for e in events:
            a,b=int(e['route_a']),int(e['route_b'])
            check(5<=float(e['angle_deg'])<=90 and a!=b,'crossing domain')
            incidents.update((a,b))
            for i,j in ((a,b),(b,a)):local[i].append((j,round(float(e['angle_deg']),6)))
        unique=Counter()
        heights=Counter()
        complete=[]
        for route in routes:
            r=canonical(route)
            rid=int(r['route_id'])
            keys=list(groups(r))
            unique.update(keys)
            missing=[k for k in keys if k not in planar]
            for k in missing:gaps[k].append(rid)
            ids=[planar[k] for k in keys if k in planar]
            heights_route=[]
            for p in r['parts']:
                if p['kind']=='flat':continue
                check(p['kind']=='transition' and abs(p['radius_mm']-15)<1e-8,'ordinary biarc')
                h=1000*abs(p['z1']-p['z0'])
                near(h,round(h),'height integer um',1e-5)
                k='V'+str(round(h))
                check(k in lib and lib[k]['kind']=='transition','vertical availability')
                heights_route.append(k)
            heights.update(heights_route)
            ref=reference[rid]
            match=ref['route_hash']==identity(r)
            if tag=='VR':
                check(not missing and ids==json.loads(ref['planar_ids']),'VR positive planar control')
                check(heights_route==json.loads(ref['vertical_ids']),'VR positive transition control')
                row=frozen['variable_radius',rid]
                check(match and row['route_hash']==ref['route_hash'] and incidents[rid]==int(row['events']),'VR positive hash and crossing control')
            neighbors=sorted(local[rid])
            prior=sorted(contexts['VR'][rid])
            same_ids=[a[0] for a in neighbors]==[a[0] for a in prior]
            row=dict(board=tag,route_id=rid,same_crossing_neighbors_as_VR=int(same_ids),
                     same_neighbor_angles_as_VR=int(neighbors==prior),
                     exact_hash_as_VR=int(match),planar_uses=len(keys),planar_present=len(ids),
                     planar_absent=len(missing),guarded_planar_uses=sum(lib[k]['tier']=='scalar_M_guarded' for k in ids),
                     vertical_uses=len(heights_route),directed_events=incidents[rid],
                     frozen_board_registered=int(tag=='VR'),all_noncrossing_terms_present=int(not missing))
            complete.append(row)
            results.append(row)
        check(len(routes)==len({r['route_id'] for r in routes})==N,'route count')
        gap_keys={k for k in unique if k not in planar}
        summary.append(dict(board=tag,routes=N,total_planar_uses=sum(unique.values()),unique_planar_keys=len(unique),
                            unique_planar_absent=len(gap_keys),absent_planar_uses=sum(unique[k] for k in gap_keys),
                            routes_missing_planar=sum(bool(r['planar_absent']) for r in complete),
                            complete_noncrossing_routes=sum(r['all_noncrossing_terms_present'] for r in complete),
                            guarded_planar_uses=sum(r['guarded_planar_uses'] for r in complete),
                            unique_vertical_keys=len(heights),vertical_uses=sum(heights.values()),absent_vertical_uses=0,
                            physical_events=len(events),directed_events=sum(incidents.values()),routes_with_events=len(incidents),
                            routes_without_events=N-len(incidents),frozen_crossing_board_registered=int(tag=='VR'),
                            route_hash_as_VR=sum(r['exact_hash_as_VR'] for r in complete),
                            hash_match_different_neighbors=sum(r['exact_hash_as_VR'] and not r['same_crossing_neighbors_as_VR'] for r in complete),
                            hash_match_different_neighbor_angles=sum(r['exact_hash_as_VR'] and not r['same_neighbor_angles_as_VR'] for r in complete)))
    check(summary[0]['absent_planar_uses']==0 and summary[1]['absent_planar_uses']>0,'expected VR control and LA domain gap')
    write_csv('vr_la_registry_coverage.csv',summary)
    write_csv('vr_la_registry_by_route.csv',results)
    write_csv('la_missing_planar_keys.csv',[dict(sequence_mm=json.dumps(k,separators=(',',':')),uses=len(ids),
           route_ids=json.dumps(ids,separators=(',',':'))) for k,ids in sorted(gaps.items())])
    finish('domain',dict(frozen_crossing_names=names,VR=summary[0],LA=summary[1],LA_full_v3_rescore=False))

if __name__=='__main__':main()
