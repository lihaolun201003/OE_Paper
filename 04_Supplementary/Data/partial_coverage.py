"""A post hoc common-price diagnostic for V and LA, keeping every missing key symbolic.
Run without arguments on the supplied tables. --refresh also queries the local archives.
No historical price column or complete LA board prediction is used or emitted.
"""
from pathlib import Path
import json,gzip,csv,math,hashlib,os,sys,bisect,collections
S=Path(__file__).resolve().parent
P=S.parents[1]
DATA=P/'02_Figures/data'
O=P/'04_Supplementary/Optics/data'
BUNDLE=S/'partial_coverage_inputs.json.gz'
N=1024
def records(p):
    op=gzip.open if str(p).endswith('.gz') else open
    with op(p,'rt',encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(rows,p):
    with (S/p).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader();w.writerows(rows)
def near(x,y,where,tol=2e-10):
    if abs(x-y)>tol or not math.isfinite(x-y):raise ValueError((where,x,y))
def refresh():
    sys.path.insert(0,str(O.parent))
    from verify_domain import groups,canonical
    reg={r['ID']:r for r in records(P/'05_Research_Audit/实验数据来源核对表.csv')}
    root=P.parent
    sp=Path(os.environ.get('OE_SP3D',Path.home()/'.codex/worktrees/sp3d/1217-report-materials/experiments/RSoft_SPATIAL_BEND_LOSS_AND_OPTIMAL_ROUTING_1024'))
    def source(k):
        path=reg[k]['source'];p=sp/path[5:] if path.startswith('SP3D/') else root/path
        assert hashlib.sha256(p.read_bytes()).hexdigest()==reg[k]['sha256']
        return p
    library=records(source('F17'))
    by_id={r['id']:r for r in library}
    planar={tuple(map(tuple,json.loads(r['sequence_mm']))):r['id'] for r in library if r['kind']=='planar_block'}
    miss={tuple(map(tuple,json.loads(r['sequence_mm']))):f"missing_{i:02d}" for i,r in enumerate(records(O/'la_missing_planar_keys.csv'),1)}
    used=set();layouts={}
    for label,key,events in [('V','B06','L03'),('LA','B07','L04')]:
        obj=json.loads(source(key).read_text(encoding='utf-8-sig'))
        routes=[]
        for route in obj['routes']:
            c=canonical(route);parts=[];length=0.0
            for t in c['parts']:
                if t['kind']=='flat':
                    for q in t['primitives']:
                        assert q['kind'] in ('line','arc')
                        length+=math.dist(q['p0'],q['p1']) if q['kind']=='line' else abs(q['sweep'])*q['radius']
                else:
                    assert t['kind']=='transition'
                    h=abs(t['z0']-t['z1']);radius=float(t['radius_mm']);near(radius,15,'ordinary radius')
                    length+=2*radius*math.acos(1-h/(2*radius))
                    parts.append('V'+str(round(h*1000)))
            near(length,float(route['length_mm']),'length from curves',1e-7)
            for g in groups(c):parts.append(planar[g] if g in planar else miss[g])
            used.update(parts)
            routes.append([int(c['route_id']),length,parts])
        ev=[[int(e['route_a']),int(e['route_b']),float(e['angle_deg'])] for e in records(source(events))]
        layouts[label]=dict(routes=routes,events=ev)
    values={}
    for k in sorted(used):
        if k.startswith('missing_'):continue
        r=by_id[k];assert r['tier']!='scalar_M_guarded'
        values[k]=[float(r[x]) for x in ('fund_db','fund_lo_db','fund_hi_db')]
    bundle=dict(layouts=layouts,values=values,missing_map={v:k for k,v in miss.items()},
                sha256={c:reg[c]['sha256'] for c in ('F17','B06','B07','L03','L04')})
    with BUNDLE.open('wb') as f:
        with gzip.GzipFile(mode='wb',fileobj=f,mtime=0) as g:g.write(json.dumps(bundle,separators=(',',':')).encode())
def run():
    obj=json.loads(gzip.decompress(BUNDLE.read_bytes()))
    vals=obj['values'];ids=set(range(1,N+1))
    nodes=records(O/'angle_only_diagnostic.csv')
    curve=records(DATA/'F4_angle.csv')
    th=[float(x['angle_deg']) for x in nodes]
    assert len(th)==75
    for i,r in enumerate(nodes):
        price=float(r['node_db']);width=float(r['width_db'])
        near(price,float(curve[i]['through_db']),'angle curve')
        near(th[i],float(curve[i]['angle_deg']),'angle')
        vals['x'+str(i)]=[price,max(0.0,price-width),price+width]
    assert all(v[1]<=v[0]<=v[2] for v in vals.values())
    vr={int(r['route_id']):r for r in records(DATA/'F5_F6_channels.csv.gz') if r['board']=='variable_radius' and r['scope']=='fund'}
    cov={(r['board'],int(r['route_id'])):r for r in records(O/'vr_la_registry_by_route.csv')}
    comps={};blanks={};lengths={};charge={};err=[]
    for lab in ('V','LA'):
        comp={};blank={};length={}
        for rid,d,parts in obj['layouts'][lab]['routes']:
            assert rid not in comp
            comp[rid]=collections.Counter(k for k in parts if k in vals)
            blank[rid]=[k for k in parts if k not in vals]
            assert all(k in obj['missing_map'] for k in blank[rid])
            assert len(blank[rid])==int(cov['VR' if lab=='V' else lab,rid]['planar_absent'])
            length[rid]=d
        assert set(length)==ids
        for a,b,ang in obj['layouts'][lab]['events']:
            assert 5<=ang<=90
            h=min(bisect.bisect_right(th,ang),len(th)-1)
            w=(ang-th[h-1])/(th[h]-th[h-1]);assert 0<=w<=1
            for rid in (a,b):
                comp[rid]['x'+str(h-1)]+=1-w
                comp[rid]['x'+str(h)]+=w
        comps[lab]=comp;blanks[lab]=blank;lengths[lab]=length
        for rid in ids:
            c=comp[rid]
            terms=dict(propagation=length[rid]*.005)
            for k in ('p','V','x'):terms[k]=math.fsum(n*vals[k0][0] for k0,n in c.items() if k0.startswith(k))
            charge[lab,rid]=terms
            if lab=='V':
                for k,col in [('propagation','propagation_db'),('p','planar_bend_db'),('V','vertical_transition_db'),('x','crossing_db')]:
                    err.append(abs(terms[k]-float(vr[rid][col])))
                    near(terms[k],float(vr[rid][col]),('positive control',rid,k))
    selected=[i for i in sorted(ids) if not blanks['LA'][i]]
    missing=[i for i in sorted(ids) if blanks['LA'][i]]
    assert len(missing)==13 and len(selected)==1011
    assert len({k for i in missing for k in blanks['LA'][i]})==11
    lines=[]
    for rid in sorted(ids):
        d={k:charge['LA',rid][k]-charge['V',rid][k] for k in ('propagation','p','V','x')}
        subtotal=math.fsum(d.values())
        lines.append(dict(route_id=rid,missing_key=' '.join(blanks['LA'][rid]),delta_prop_db=d['propagation'],
            delta_known_planar_db=d['p'],delta_vertical_db=d['V'],delta_angle_db=d['x'],
            delta_if_complete_db=subtotal if not blanks['LA'][rid] else ''))
    write(lines,'partial_coverage_paired.csv')
    def compare(indices):
        n=len(indices);cnt=collections.Counter()
        for i in indices:cnt.update(comps['LA'][i]);cnt.subtract(comps['V'][i])
        prop=math.fsum(lengths['LA'][i]-lengths['V'][i] for i in indices)*.005/n
        nominal=prop+math.fsum(w*vals[k][0] for k,w in cnt.items())/n
        lower=prop+math.fsum(min(w*vals[k][1],w*vals[k][2]) for k,w in cnt.items())/n
        upper=prop+math.fsum(max(w*vals[k][1],w*vals[k][2]) for k,w in cnt.items())/n
        result=dict(n=n,delta_prop=prop,known_contrast_db=nominal,known_shared_low_db=lower,known_shared_high_db=upper)
        for k,name in [('p','known_planar'),('V','vertical'),('x','angle')]:
            result['delta_'+name]=math.fsum(w*vals[k0][0] for k0,w in cnt.items() if k0.startswith(k))/n
        near(sum(r['delta_prop_db']+r['delta_known_planar_db']+r['delta_vertical_db']+r['delta_angle_db'] for r in lines if r['route_id'] in indices)/n,nominal,'paired vs aggregate')
        return result
    pair=compare(selected)
    fullsymbol=compare(ids)
    near(fullsymbol['delta_angle'],sum(float(x['delta_db']) for x in nodes),'audit of paired angular diagnostic')
    for lab in ('LA','V'):
        pair['complete_subset_'+lab+'_db']=math.fsum(sum(charge[lab,r].values()) for r in selected)/len(selected)
    for k,f in [('improved',lambda v:v<-1e-9),('tied',lambda v:abs(v)<=1e-9),('worse',lambda v:v>1e-9)]:
        pair[k]=sum(f(lines[r-1]['delta_if_complete_db']) for r in selected)
    near(pair['complete_subset_LA_db']-pair['complete_subset_V_db'],pair['known_contrast_db'],'paired MEAN')
    result=dict(status='POST HOC DIAGNOSTIC ONLY',scope='V and LA. Full-angle contexts retained, with 75 common crossing nodes and v3 fundamental component prices. No imputed terms. No frozen LA v3 result.',
                max_abs_V_control_error_db=max(err),missing_path_ids=missing,complete_case=pair,
                symbolic_all_1024=dict(**fullsymbol,unknown_uses=13,missing_keys=11,
                   formula='LA minus V = known_contrast_db + total_unknown_charge_db / 1024',
                   break_even_unknown_sum_db=-fullsymbol['known_contrast_db']*N,
                   break_even_unknown_mean_per_use_db=-fullsymbol['known_contrast_db']*N/13))
    (S/'partial_coverage.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print(json.dumps(result,indent=2))
if __name__=='__main__':
    if '--refresh' in sys.argv:refresh()
    run()

