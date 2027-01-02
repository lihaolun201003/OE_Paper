"""Export exact native states. Certify the full 1,024-route terminal state even if it violates spacing.
A reported partial layout contains every route not incident to a pending occupancy pair, and no others.
No net is re-solved, moved or re-ranked during this export."""
from wg import *
from experiment import check
from original_A.paths import split
import netlist,catalogue,projections,math,subprocess,traceback
from collections import Counter
def byid(p):
    return {int(row['route_id']):row for row in rows(p)}
def pairs_file(path):
    pairs=[tuple(map(int,l.split())) for l in path.read_text().splitlines()]
    require(all(1<=i<j<=1024 for i,j in pairs) and len(set(pairs))==len(pairs),'pairs')
    return pairs
def decode(src,registry,rr):
    am={int(i):(int(k),int(fam)) for i,k,fam in (s.split() for s in Path(str(src)+'.keys').read_text().splitlines())}
    geom=[];rec={}
    for line in src.read_text().splitlines():
        i,*vals=line.split();i=int(i)
        require(i==len(geom)+1 and len(vals)%3==0,'schedule')
        k,fam=am[i];tag,ps=registry[str(i)][k]
        require(fam==tag,'geometry key')
        route=rr[i-1]
        moves=[(int(j),float(u),int(h))for j,u,h in zip(vals[::3],vals[1::3],vals[2::3])]
        start=catalogue.index(route['start_z_mm'])
        require(all(0<=h<20 for j,u,h in moves),'height')
        if fam==2:
            ordinary=[];z=start;devcount=0
            for j,u,h in moves:
                if ps[j]['kind']=='device':
                    require(u==0 and h-z==ps[j]['dz'],'rigid-device jump')
                    devcount+=1
                else:ordinary.append((j,u,h))
                z=h
            require(devcount==1 and z==start,'rigid-device count')
            parts=catalogue.lift(ps,start,ordinary)
        else:
            parts=split(ps,start,moves)
        require(len(parts)==1+2*len(moves),'jump count')
        geom.append(dict(route,parts=parts))
        rec[i]=dict(key=k,family=fam,transitions=len(moves))
    require(len(geom)==len(am)==1024,'all plans')
    return geom,rec
def export(d,g,stage,moves,geom,rec,labels,layer,geom_on,excl=None,expected=None):
    excl=excl or set()
    out=ensure(d/stage)
    val=ensure(BASE/'08_Validation'/g/stage)
    routes=[r for r in geom if r['route_id'] not in excl]
    f=out/'routes.json'
    obj=dict(group=g,stage=stage,units='mm',route_count=len(routes),source_sha256=sha(NET),schedule_sha256=sha(moves),keys_sha256=sha(Path(str(moves)+'.keys')),excluded_pending=sorted(excl),routes=routes)
    if f.exists():require(read(f)==obj,'export would change previous geometry')
    else:write(f,obj,compact=True)
    if not (val/'validation.json').exists():
        with (val/'check.log').open('xb') as dest:
            r=subprocess.run([sys.executable,'-B','-u',str(CODE/'validate.py'),'--verify',str(f),str(val),str(int(geom_on))],cwd=CODE,stdout=dest,stderr=subprocess.STDOUT)
        if r.returncode:
            print((val/'check.log').read_text(encoding='utf8')[-1100:],flush=True);raise RuntimeError(g+' validation '+stage)
    v=read(val/'validation.json')
    require('geometry_sha256' in v and v['geometry_sha256']==sha(f) and v['source_sha256']==sha(NET),v.get('trace','bad digest'))
    m=v if v['passed'] else v['subset_only']
    require(len(routes)==v['routed'] and v['missing']==len(excl),'coverage')
    if expected:
        require(int(expected['transitions_all'])==m['transitions'],'transitions')
        require(abs(m['length_m']-float(expected['length_all_m']))<1.e-7,('length',m['length_m'],expected['length_all_m']))
    channels=[];by=byid(val/'channels.csv')
    first=byid(d/'first_full/channels.csv') if stage=='final' and (d/'first_full/channels.csv').exists() else {}
    for r in routes:
        i=r['route_id'];u=by[i];info=rec[i];fam=info['family'];lab=int(labels[i]['init'])
        dist=Counter()
        for part in r['parts']:
            if part['kind']=='flat':
                dist[catalogue.index(part['z_mm'])]+=math.fsum(catalogue.length(p)for p in part['primitives'])
        dom=max(dist,key=dist.get)
        require(int(u['transitions'])==info['transitions'] and (int(u['non_r15'])>0)==(fam==4) and (int(u['short_s'])>0)==(fam==1) and (int(u['inclined'])>0)==(fam==2),'class')
        require(geom_on or fam==0,'geometry gate')
        channels.append(dict(group=g,stage=stage,**u,relation=r['relation'],source_endpoint=r['source_endpoint'],target_endpoint=r['target_endpoint'],projection_key=info['key'],family=projections.NAMES[fam],assigned_layer=lab if layer else None,dominant_layer=dom,dominant_um=-325+50*dom,retained=int(dom==lab)if layer else None,first_dominant=int(first[i]['dominant_layer'])if i in first else None,retained_from_first=int(int(first[i]['dominant_layer'])==dom) if i in first else None))
    table(out/'channels.csv',channels)
    shutil.copyfile(val/'events.csv',out/'events.csv')
    audit=dict(group=g,stage=stage,scope='subset' if excl else 'full_attempt' if not v['passed'] else 'board',routed=v['routed'],unrouted=v['missing'],routed_fraction=v['success_rate'],crossings=v['crossings'],unique_pairs=v['crossing_pairs'],transitions=m['transitions'],max_transitions=m['max_transitions'],vertical_mm=m['vertical_mm'],length_m=m['length_m'],min_3d_radius_mm=v['min_radius_mm'],min_3d_clearance_um=v['min_clearance_um'] if v['geometry_valid'] else 0 if v['crossings'] else None,levels_used=len(v['levels_um']),max_step_um=v['max_step_um'],ports_checked=v['ports_checked'],violations=v['violations'],unresolved=v['unresolved'],geometry_valid=v['geometry_valid'],board_pass=v['passed'],validation_s=v['validation_s'],geometry_sha256=sha(f),retained=sum(int(r['retained'])for r in channels)if layer else None,retained_from_first=sum(r['retained_from_first']for r in channels) if first else None)
    write(out/'review.json',audit)
    print(g,stage,'channels',len(routes),'real events and pairs',v['crossings'],v['crossing_pairs'],'geometry',v['geometry_valid'],'board',v['passed'],'issues',v['violations'],v['unresolved'],flush=True)
    return audit
def run(spec):
    g,method,l,s,folder=spec;d=BASE/folder;n=d/'native'
    t=read(d/'timing.json');prior=rows(n/'progress.csv');end=prior[-1]
    labs=byid(d/'labels.csv')
    registry=read(d/'catalogue/catalog.json.gz');rr=netlist.load()
    final=n/'final.moves'
    pairs=[];before=None
    if (n/'first_full.moves').exists():
        require(t['first_full_s'] is not None and not t['conflict_pairs'],'first')
        for stage,mv,tag in [('first_full','first_full','weave'),('reduce','reduce','reduce')]:
            p=n/(mv+'.moves')
            G,meta=decode(p,registry,rr)
            row=next((r for r in reversed(prior) if r['stage']==tag),None)
            v=export(d,g,stage,p,G,meta,labs,l,s,expected=row)
            if stage=='first_full':before=v
        require(sha(n/'optimized.moves')==sha(final)and sha(n/'best.moves')==sha(n/'first_full.moves'),'polish states')
    else:
        require(t['first_full_s'] is None and t['conflict_pairs']>0,'no zero stage')
        pairs=pairs_file(n/'final.moves.conflicts')
        require(len(pairs)==int(end['conflict_pairs']),'pending pairs')
        best=n/'best.moves'
        if sha(best)!=sha(final):
            G,meta=decode(best,registry,rr)
            export(d,g,'best_diagnostic',best,G,meta,labs,l,s)
    bad=set(i for pair in pairs for i in pair)
    require(len(bad)==int(end['pending']),'native unresolved nets')
    G,meta=decode(final,registry,rr)
    if bad:
        raw=export(d,g,'terminal_all',final,G,meta,labs,l,s,expected=end)
        write(d/'incomplete.json',dict(reason=t['stop'],first_full=False,pending_ids=sorted(bad),pending_pair_count=len(pairs),all_plans=raw,definition='Exclude both endpoints of every unresolved native occupancy pair, with no additional selection.'))
    v=export(d,g,'final',final,G,meta,labs,l,s,bad,expected=None if bad else end)
    require(not v['board_pass'] or not bad,'coverage')
    write(d/'failure_record.json',dict(board_pass=v['board_pass'],first_full_valid=(before or {}).get('board_pass'),unrouted_pending=len(bad),pending_ids=sorted(bad),stop=t['stop'],geometry_valid=v['geometry_valid'],full_metrics_eligible=v['board_pass'] and not bad))
if __name__=='__main__':
    if sys.argv[1:2]==['--verify']:
        import verify
        print(json.dumps(verify.check_file(Path(sys.argv[2]),Path(sys.argv[3]),False,dict(special=bool(int(sys.argv[4])))),indent=2))
    else:
        groups=check()['groups'];failed=[]
        for spec in groups:
            if len(sys.argv)>1 and spec[0]not in sys.argv[1:]:continue
            try:run(spec)
            except Exception:
                traceback.print_exc();failed.append(spec[0])
        require(not failed,failed)

