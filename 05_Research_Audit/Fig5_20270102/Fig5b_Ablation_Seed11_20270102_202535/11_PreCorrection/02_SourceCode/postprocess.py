"""Render every saved initial/final move file and independently certify its curves."""
from wg import *
from freeze import verify_frozen
import catalogue,math,subprocess,traceback
from collections import defaultdict,Counter
families=['ordinary','short_s','skew_turn','unused','variable_radius']
def run(g,folder,phase):
    dest=BASE/folder;cfg=read(dest/'task.json');native=dest/'native'
    schedule=native/('initial.moves' if phase=='initial' else 'final.moves')
    moves=catalogue.schedules(schedule)
    full=len(moves)==1024
    label=('first_full' if full else 'construction_partial') if phase=='initial' else 'final'
    if not full and phase=='initial' and sha(schedule)==sha(native/'final.moves'):
        write(dest/'incomplete.json',dict(no_first_full=True,construction_equals_final=True,routed=len(moves),missing=sorted(set(range(1,1025))-set(moves))))
        return
    out=ensure(dest/label)
    reader=catalogue.Reader(dest/'catalogue',cfg)
    geom=reader.routes(moves)
    require(len(geom)==len(moves),'route count')
    meta=read(dest/'timing.json')
    payload=dict(group=g,stage=label,seed=cfg['seed'],units='mm',routed=len(geom),missing=1024-len(geom),input_sha256=sha(NET),schedule_sha256=sha(schedule),routes=geom)
    f=out/'routes.json'
    if f.exists():require(read(f)==payload,'do not replace geometry')
    else:write(f,payload,compact=True)
    val=BASE/'08_Validation'/g/label
    if not (val/'validation.json').exists():
        ensure(val)
        with (val/'check.log').open('xb') as log:
            result=subprocess.run([sys.executable,'-B','-u',str(CODE/'postprocess.py'),'--check',str(f),str(val),str(int(cfg['special']))],stdout=log,stderr=subprocess.STDOUT,cwd=CODE)
        if result.returncode:print('Failed:',(val/'check.log').read_text(encoding='utf8')[-1000:])
    v=read(val/'validation.json')
    require(v.get('geometry_sha256')==sha(f),v)
    metrics=v if v['passed'] else v['subset_only']
    prog=rows(native/'progress.csv')
    match=next(x for x in prog if x['stage']==phase)
    data={int(r['route_id']):r for r in rows(val/'channels.csv')}
    labels=dict(tuple(map(int,r.split()))for r in (dest/'labels.in').read_text().splitlines())
    active=cfg['layer']
    channels=[];count=Counter()
    first=dest/'first_full/channels.csv'
    initial={int(x['route_id']):int(x['dominant_layer']) for x in rows(first)}if phase=='final' and first.exists()else {}
    for r in geom:
        rid=r['route_id'];k,jumps=moves[rid]
        fam,ps=reader.get(rid,k)
        a=data[rid]
        dist=Counter()
        for part in r['parts']:
            if part['kind']=='flat':
                dist[catalogue.index(part['z_mm'])]+=math.fsum(catalogue.length(p)for p in part['primitives'])
        body=max(dist,key=dist.get)
        h=labels[rid];count[fam]+=1
        require((h>=0)==active and (int(a['non_r15'])>0)==(fam==4) and (int(a['short_s'])>0)==(fam==1) and (int(a['inclined'])>0)==(fam==2),'emitted gate mismatch')
        require(all(min(abs(x-y) for x,y in zip(p['p0'],p['p1']))<1e-7 for q in r['parts'] for p in q.get('primitives',[]) if p['kind']=='line'),'diagonal')
        channels.append(dict(group=g,stage=label,**a,relation=r['relation'],source_endpoint=r['source_endpoint'],target_endpoint=r['target_endpoint'],projection_key=k,family=families[fam],assigned_layer=h if active else None,assigned_um=h*50-325 if active else None,dominant_layer=body,dominant_um=body*50-325,retained=int(h==body)if active else None,assigned_flat_mm=dist[h] if active else None,flat_mm=sum(dist.values()),first_dominant_layer=initial.get(rid),retained_from_first=int(body==initial[rid])if rid in initial else None))
    table(out/'channels.csv',channels)
    shutil.copyfile(val/'events.csv',out/'events.csv')
    byfamily={k:count[j] for j,k in enumerate(families)}
    audit=dict(geometry_sha256=sha(f),schedule_sha256=sha(schedule),method=cfg['method'],stage=label,complete=full,passed=v['passed'],geometry_valid=v['geometry_valid'],routed=len(geom),crossings=v['crossings'],unique_pairs=v['crossing_pairs'],retained=sum(c['retained'] for c in channels)if active else None,retained_fraction=sum(c['retained'] for c in channels)/len(geom)if active else None,match_from_first=sum(c['retained_from_first'] for c in channels)if initial else None,adopted_routes=byfamily,transitions=metrics['transitions'],length_m=metrics['length_m'],max_transitions=metrics['max_transitions'],vertical_mm=metrics['vertical_mm'],checks=dict(native_routed=int(match['routed'])==len(geom),native_transitions=int(match['transitions'])==metrics['transitions'],native_length=abs(float(match['length_mm'])/1000-metrics['length_m'])<1e-8,native_vertical=abs(float(match['vertical_mm'])-metrics['vertical_mm'])<1e-5,native_crossings=int(match['crossings'])==v['crossings'],step=v['max_step_um']<=450+1e-6,minimum_radius=v['min_radius_mm']>=15-1e-8,twenty_available=all(h in cfg['physical']['levels_um']for h in v['levels_um'])))
    write(out/'review.json',audit)
    print(g,label,'routed',len(geom),'passed',v['passed'],'levels',len(v['levels_um']),'min um',v['min_clearance_um'],'unresolved',v['unresolved'],'discrepancies',[k for k,s in audit['checks'].items()if not s],flush=True)
if __name__=='__main__':
    if sys.argv[1:2]==['--check']:
        import verify
        v=verify.check_file(Path(sys.argv[2]),Path(sys.argv[3]),False,dict(special=bool(int(sys.argv[4]))))
        print(json.dumps(v,ensure_ascii=False,indent=2))
    else:
        frozen=verify_frozen()
        for g,_,_,_,folder in frozen['groups']:
            if len(sys.argv)>1 and g not in sys.argv[1:]:continue
            for phase in ['initial','final']:
                try:run(g,folder,phase)
                except Exception:traceback.print_exc()

