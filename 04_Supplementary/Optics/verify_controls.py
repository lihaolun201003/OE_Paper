"""Reread available selected full-route monitors and local FDTD transients.
The FDTD comparison is a relative P2 check. No solver is run here.
"""
from collections import Counter
import re
from optical_sources import *
from verify_native import inspect, cost

SUP=LOCAL/'supplement'
FW=CROSS/'fullwave_file'

def decks():
    groups=Counter()
    gate=doc(GRID/'solver_selection/solver_gate.json')
    check(gate['alias_identical_to_omission'] and gate['label_remapping']['crossing F/M/U']=='ADI (2,2)','solver identification')
    for q in stream(OUTPUT/'native_endpoints.csv'):
        group=q['group']
        tier=q['tier']
        if group=='frame' and tier not in ('C','M','F','U','X','Z'): continue
        path=RAW/q['device']/'design.ind'
        with open_text(path) as f: symbols=dict(re.findall(r'^([a-zA-Z0-9_]+)\s*=\s*([^\s]+)',f.read(),re.M))
        check(symbols['launch_type']=='LAUNCH_FILE' and symbols['launch_file']=='basis0.dat','global launch file')
        near(symbols['free_space_wavelength'],1.31,'wavelength um')
        near(symbols['grid_size'],q['dx_um'],'recorded transverse grid um')
        near(symbols['step_size'],q['dz_um'],'recorded longitudinal grid um')
        check(symbols['grid_size']==symbols['grid_size_y'],'square cell')
        p,d=int(symbols['pade_order']),int(symbols['pade_order_denominator'])
        check((p,d)==((2,2) if group=='crossing' else (1,0)) and 'wa_solve' not in symbols,'Padé settings')
        bound=float(symbols['boundary_max_y'])
        if group!='vertical':
            near(bound,symbols['boundary_max'],'square domain')
        groups[group,tier,float(q['dx_um']),float(q['dz_um']),bound,p,d]+=1
    write_csv('native_grid_settings.csv',[dict(group=g,tier=t,dx_um=dx,dz_um=dz,y_halfwidth_um=y,
                  pade_order=p,pade_order_denominator=d,n=n) for (g,t,dx,dz,y,p,d),n in sorted(groups.items())])
    return sum(groups.values())

def transient():
    record(EXT/'RSoft_OPTICAL_VALIDATION_PHASE3/scripts/reduce_crossings.py')
    record(V3/'scripts/fw_ports.py')
    source=doc(FW/'sources.json')
    check(source['derived_sources'][0]['incident_family']==[0,1],'paired launch')
    runs={}
    for r in stream(FW/'compact_runs.csv'):
        folder=RAW/r['raw']
        path=folder/'out.tmn'
        info=doc(folder/'execution.json')
        check(info['success'] and info['outputs']['out.tmn']==r['tmn_sha256']==record(path),'FullWAVE data hash')
        check(record(folder/'design.ind')==r['design_sha256'],'FullWAVE input hash')
        with open_text(path) as f:
            indices=list(map(int,next(f).split(':')[1].split()))
            masks=list(map(int,next(f).split(':')[1].split()))
            next(f)
            trace=[list(map(float,t.split())) for t in f if t.strip()]
        check(len(trace)==int(r['n_rows']) and indices==list(range(1,14)) and masks==[1024,1024,128,1024,128]+[1024]*8,'transient channels')
        stop=trace[-1][0]
        near(stop,r['final_ct_um'],'time trace end')
        check(stop>=149.5,'time trace support')
        windows=[]
        for a,b in ((.65,.82),(.82,1.001)):
            sub=[t for t in trace if a*stop<=t[0]<b*stop]
            # Overlap monitors store amplitudes. Flux monitors carry a signed square root.
            powers={j:mean([math.copysign(x[j]**2,x[j]) if m==128 else x[j]**2 for x in sub])
                    for j,m in zip(indices,masks)}
            ports=dict(TM_overlap=(powers[10],powers[12]),fund_pair=(powers[8]+powers[9],powers[6]+powers[7]),
                       launch_overlap=(powers[2],powers[4]),net_flux=(powers[3],powers[5]))
            windows.append({k:y/x for k,(x,y) in ports.items()})
        for key,col in (('TM_overlap','tm'),('fund_pair','fund_pair'),('launch_overlap','launch'),('net_flux','flux')):
            near(ports[key][0],r['input_'+col],'FullWAVE incident power')
            near(ports[key][1],r['p2_'+col],'FullWAVE through power')
        runs[r['tmn_sha256']]=windows
    out=[]
    for r in stream(FW/'fullwave_through.csv'):
        obs=r['observable']
        values=[-10*math.log10(d[obs]/a[obs]) for d,a in zip(runs[r['pair_sha256']],runs[r['ref_sha256']])]
        near(values[1],r['relative_db'],'FullWAVE paired relative loss')
        near(abs(values[1]-values[0]),r['tail_change_db'],'FullWAVE temporal shift')
        check(r['port']=='P2' and float(r['distance_um'])==10,'port location')
        out.append(dict(angle_deg=r['angle_deg'],dx_um=r['grid_um'],mode=r['mode'],full_y=r['full_y'],observable=obs,
                 prior_window_db=values[0],final_window_db=values[1],absolute_shift_db=abs(values[1]-values[0])))
    check(len(runs)==20 and len(out)==56,'compact FDTD sample')
    write_csv('fullwave_time_checks.csv',out)
    return dict(native_transients=len(runs),relative_comparisons=len(out))

def routes_and_late():
    runs={}
    refs=defaultdict(set)
    source=V3/'06_physical_mechanism/whole/native_whole.csv'
    # A straight reference can serve many different route lengths.
    def add(sid,tier,folder,control,monitor,ref):
        planes,n,h,ok=inspect(folder)
        if sid.startswith('LZ'):
            with open_text(RAW/folder/'design.ind') as f:
                params=dict(re.findall(r'^([a-zA-Z0-9_]+)\s*=\s*([^\s]+)',f.read(),re.M))
            target={'M':(.25,1.,24.),'F':(.25,.5,24.),'U':(.2,.5,26.)}[tier[-1]]
            for col,v in zip(('grid_size','step_size','boundary_max'),target):near(params[col],v,'whole route grid um')
        check(ok and h==monitor,'complete specimen record')
        check((sid,tier) not in runs,'distinct whole-route specimen')
        runs[sid,tier]=(planes,n-1,control,ref,h)
        refs[control].add(n-1)
    for r in stream(source):
        if r['scope']=='fund':
            add('L'+r['board']+'_'+r['route_id'],r['tier'],r['raw'],r['straight'],r['monitor'],r['straight_sha256'])
    late=rows(SUP/'monitor_pairs.csv')
    for r in late:
        add(r['id'],r['tier'],r['path'],r['ref_path'],r['monitor_sha256'],r['reference_sha256'])
    controls={c:inspect(c,indices) for c,indices in refs.items()}
    values={}
    for pair,(dat,idx,ref,digest,mon) in runs.items():
        ctrl,_,h,ok=controls[ref]
        check(ok and h==digest,'complete control record')
        near(dat[-1][0],ctrl[idx][0],'common reference plane um')
        losses=cost(dat[-1][1],ctrl[idx][1],dat[0][1],ctrl[0][1])
        values[pair]=dict(id=pair[0],tier=pair[1],z_um=dat[-1][0],reference_index=idx,
                          fund_db=losses[0],guided_db=losses[1],window_db=losses[2],monitor_sha256=mon,straight_sha256=h)
    for r in late:
        for s in ('fund','guided','window'):
            near(values[r['id'],r['tier']][s+'_db'],r[s+'_db'],'supplementary paired loss')
    write_csv('whole_and_late_native.csv',values.values())
    results=[]
    for path in [source,SUP/'whole_routes.csv']:
        for r in stream(path):
            q=values['L'+r['board']+'_'+r['route_id'],r['tier']]
            near(q[r['scope']+'_db']+float(r['length_mm'])/200,r['native_with_propagation_db'],'native route plus propagation')
            check(q['monitor_sha256']==r.get('monitor',r.get('monitor_sha256')),'whole-route identity')
            results.append(q['monitor_sha256'])
    differences=[]
    for r in stream(SUP/'late_grids.csv'):
        price=values[r['id'],r['late_grid']][r['scope']+'_db']
        near(price,r['late_db'],'late optical reading')
        near(price-float(r['frame_db']),r['difference_frame_db'],'late change')
        differences.append(r)
    write_csv('postfreeze_grids.csv',differences)
    check(len(results)==30 and len(set(results))==15 and len(values)==21,'whole-route scope')
    return dict(specimens=len(runs),straight_references=len(controls),native_whole_route_grids=len(set(results)),
                late_pairs=len(late),late_grid_comparisons=len(differences)//2)

if __name__=='__main__':
    finish('controls',dict(deck_count=decks(),fullwave=transient(),propagation=routes_and_late()))
