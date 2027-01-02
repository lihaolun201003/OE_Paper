"""Stand-alone analytic acceptance, called on the exported file, never on solver state."""
from pathlib import Path
import sys
if __name__=='__main__':sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from wg import *
import continuous as g, curve_metrics as cm, model as optical
from strict.d56.index import D56Index
from collections import defaultdict,Counter
import math, itertools, traceback, argparse
import numpy as np, shapely
from functools import lru_cache

@lru_cache(None)
def reference():
    require(sha(NET)==RAW_SHA,'netlist digest')
    ref={};ports={};seen=set()
    for x in rows(NET):
        i=int(x['route_id'])
        def end(t):
            side=x[t+'_side'];n=int(x[t+'_connector'][1:]);k,m=divmod(int(x[t+'_channel'])-1,16)
            u=75.+(n-8.5)*9.+(m-7.5)/4
            a={'N':[u,150.],'S':[u,0.],'W':[0.,u],'E':[150.,u]}[side]
            b=[v+(.001 if v==0 else -.001 if v==150 else 0.) for v in a]
            label=x[t+'_connector']+':%d:%d'%(k+1,m+1)
            require(label not in seen and k+1==int(x[t+'_row']) and m+1==int(x[t+'_column']),'endpoint identity')
            seen.add(label)
            return label,a,b,.025+k/2
        u,p0,p1,z=end('source');v,q1,q0,y=end('target')
        def lead(a,b,h):return dict(kind='flat',z_mm=h,primitives=[dict(kind='line',p0=a,p1=b)])
        ref[i]=dict(route_id=i,source_side=x['source_side'],target_side=x['target_side'],start_z_mm=z,end_z_mm=y,plane='z'+x['source_row'],source_row=int(x['source_row']),target_row=int(x['target_row']),relation=x['relation'],source_endpoint=u,target_endpoint=v,manual_group='',parts=[lead(p0,p1,z),lead(q0,q1,y)])
        ports[i]=dict(ref[i],interface_z_mm=z,source_x_mm=p0[0],source_y_mm=p0[1],target_x_mm=q1[0],target_y_mm=q1[1])
    require(len(seen)==2048 and len(ref)==1024,'reference')
    return ref,ports

def check_route(r,by_level=None):
    i=r['route_id'];ref,ports=reference()
    # Historical U-group names are labels, not physical constraints. Verify the other 11 fields.
    source=dict(ref[i],manual_group=r.get('manual_group',''))
    spans=list(g.expand(r));s=g.profile(r,spans,source)
    v=cm.route_metrics(r,ports,by_level if by_level is not None else defaultdict(list))
    require(v['transitions']==s['lifts'] and abs(v['length_mm']-s['length_mm'])<2e-7 and abs(v['travel_mm']-s['total_abs_dz_mm'])<1e-7,('independent decoder mismatch',i))
    flats=[x['z_mm'] for x in r['parts'] if x['kind']=='flat']
    require(len(flats)==1+s['lifts'] and set(flats)<=g.LEVELS and r['parts'][0]['kind']==r['parts'][-1]['kind']=='flat',('platforms',i))
    step=max([0]+[round(1000*abs(a-b),7) for a,b in zip(flats,flats[1:])])
    require(step<=450+1e-6,('step',i))
    counts=Counter(b['kind'] for b in r['parts'])
    ramps=sum(b['kind']=='through_ramp' and any(t['kind']=='tilted_arc' for t in b['pieces']) for b in r['parts'])
    require(counts['transition']+counts['through_ramp']+counts['skew_turn']+counts['long_ramp']==s['lifts'],'device accounting')
    return dict(route_id=i,geometry_id=key(r),length_mm=s['length_mm'],transitions=s['lifts'],vertical_mm=s['total_abs_dz_mm'],max_step_um=step,short_s=v['opposite_regions'],short_s_joins=v['planar_pairs'],inclined=counts['skew_turn'],through=ramps,straight_ramps=counts['through_ramp']-ramps+counts['long_ramp'],ordinary=counts['transition'],arcs=v['planar_arcs'],non_r15=v['non_R15_arcs'],min_radius_mm=min((t.arc.radius for t in spans if t.arc.center),default=None),max_gap_mm=s['max_position_error_mm'],max_tangent_error=s['max_unit_tangent_error']),spans

def level_witness(levels):
    # An interior crossing of two adjacent flat lines attains the 50 um lower bound.
    for h,items in sorted(levels.items()):
        for u in items:
            if u.c is not None:continue
            for v in levels.get(h+50,[]):
                if v.c is not None or u.id==v.id:continue
                for point in cm.roots(u,v):
                    if 1e-6<((point-u.p)/(u.q-u.p)).real<1-1e-6 and 1e-6<((point-v.p)/(v.q-v.p)).real<1-1e-6:
                        return dict(routes=[u.id,v.id],z_um=[h,h+50],xy_mm=[point.real,point.imag])
    return None

def strict_windows(rs,events):
    # Index all flat runs including their neighboring primitives. Flat IDs remain unique.
    exempt=set();problems=[];d56=[]
    if not events:return exempt,problems,0
    byid={};levels=defaultdict(lambda:D56Index(width=.007,gap=.073,crossing_policy='strict',min_cross_angle_deg=5,cell=4.0))
    for r in rs:
        i=r['route_id']
        for j,x in enumerate(r['parts']):
            if x['kind']!='flat':continue
            h=round(x['z_mm']*1000);ix=levels[h];fid=len(byid)+1;byid[fid]=(i,j)
            p=[dict(t,layer=0) for t in x['primitives']]
            t=ix.evaluate(p)
            if not t.valid:
                problems.append(dict(status='violation',reason=t.reason,route=i,part=j,others=[byid.get(k) for k in t.blockers]))
            else:
                for c in t.crossings:
                    a,b=byid[c['other']]
                    if a==i:continue
                    exempt.add((a,b,i,j))
                    d56.append((h,a,i,c['x'],c['y'],c['angle_deg']))
            ix.add(fid,p)
    bypair=defaultdict(list)
    for h,a,b,x,y,k in d56:bypair[h,a,b].append((x,y,k))
    for h,a,b,x,y,k in events:
        if not any(math.hypot(x-u,y-v)<1e-5 and abs(k-w)<2e-5 for u,v,w in bypair[h,a,b]):
            problems.append(dict(status='violation',reason='unmatched analytic intersection',routes=[a,b],z=h))
    if len(d56)!=len(events):problems.append(dict(status='violation',reason='D56 vs event count',counts=[len(d56),len(events)]))
    return exempt,problems,len(d56)

def clear(spans,exempt):
    # Adapted from the continuous audit. Same-level exemptions only for a whole flat pair
    # fully tested by the archived STRICT D56 outside-window algorithm.
    idx=g.Index(spans);bad=[];ct=idx.counts
    for start in range(0,len(spans),1536):
        rect=idx.box[start:start+1536]+np.array([-.08,-.08,.08,.08])
        a,b=idx.tree.query(shapely.box(*rect.T));a+=start
        take=(a<b)&((idx.rid[a]!=idx.rid[b])|(a+1<b))&(np.maximum(idx.lo[a]-idx.hi[b],idx.lo[b]-idx.hi[a])<100)
        for i,j in zip(a[take].tolist(),b[take].tolist()):
            u,v=spans[i],spans[j];same=u.tag[0]==v.tag[0];plane=u.lo==u.hi==v.lo==v.hi
            if not same and plane and exempt and (*u.tag[:2],*v.tag[:2]) in exempt:
                ct['checked_by_strict_D56']+=1;continue
            lim=.00001 if same else .08 if plane else .05
            ct['self' if same else 'flat' if plane else 'spatial']+=1
            p=g.compare(u.arc,v.arc,lim,ct)
            if p and same and j==i+2 and spans[i+1].arc.center is None:
                # A positive, short straight joining two acute minor arcs. Along this
                # straight both arcs have positive projected derivatives (their
                # endpoint tangents suffice by sine interpolation). The two support
                # planes strictly separate them. This only proves no SELF intersection.
                mid=spans[i+1].arc
                axis=g.unit(g.sub(mid.q,mid.p))
                if u.arc.center and v.arc.center and g.dot(axis,g.sub(v.arc.p,u.arc.q))>1e-8 and all(
                    g.dot(t,axis)>1e-6 for e in (u,v) for t in g.validate_piece(e)[:2]):
                    p=None;ct['projected_self_separation']+=1
            if p:bad.append(dict(a=u.tag,b=v.tag,**p))
    return bad,dict(ct)
def aggregate(ch):
    out={}
    for t in ['transitions','vertical_mm','short_s','short_s_joins','inclined','through','ordinary','straight_ramps','arcs','non_r15','guarded','unconverged','unresolved_optical','rigid_devices']:
        out[t]=sum(a[t]for a in ch)
    out['length_m']=math.fsum(a['length_mm']for a in ch)/1000.
    for t in ['propagation_db','planar_db','vertical_db','spatial_db','crossing_db']:
        if all(x[t] is not None for x in ch):
            out['total_'+t]=math.fsum(x[t]for x in ch)
            out['mean_'+t]=out['total_'+t]/len(ch)
    if all(x['loss_db'] is not None for x in ch) and ch:
        losses=[x['loss_db'] for x in ch]
        out.update(mean_loss_db=math.fsum(losses)/len(losses),max_loss_db=max(losses),worst_id=ch[losses.index(max(losses))]['route_id'],above_1_db=sum(t>1. for t in losses),above_1_5_db=sum(t>1.5 for t in losses))
        for name,t in [('median',.5),('p95',.95),('p99',.99)]:out[name+'_loss_db']=float(np.quantile(losses,t))
        require(abs(out['mean_loss_db']-sum(out['mean_'+k+'_db'] for k in ('propagation','planar','vertical','spatial','crossing')))<1e-10,'component sum')
    return out
def verify(path,out=None,allow=False,flags=None):
    start=time.perf_counter();path=Path(path);out=ensure(out or path.parent)
    d=read(path);rr=sorted(d['routes'],key=lambda r:r['route_id'])
    ref,ports=reference();seen={r['route_id'] for r in rr}
    require(len(rr)==len(seen)>0 and seen<=set(ref) and d.get('units','mm')=='mm','coverage or units')
    by=defaultdict(list);ch=[];spans=[]
    for r in rr:
        a,ss=check_route(r,by);ch.append(a);spans.extend(ss)
    events=sorted(cm.intersections(by));charge=defaultdict(list);ev=[]
    for h,a,b,x,y,theta in events:
        price=optical.crossing(theta) if 5-1e-7<=theta<=90+1e-7 else None
        if price is not None:charge[a].append(price);charge[b].append(price)
        ev.append(dict(z_um=h,route_a=a,route_b=b,x_mm=x,y_mm=y,angle_deg=theta,per_arm_db=price))
    exempt,bad,n=strict_windows(rr,events) if allow else (set(),[],0)
    problems,counts=clear(spans,exempt)
    bad.extend(problems)
    if events and not allow:bad.append(dict(status='violation',reason='crossing-free hard target'))
    for a,r in zip(ch,rr):
        a['crossing_incidence']=len(charge[a['route_id']])
        a.update(optical.evaluate(r,a['length_mm'],charge[a['route_id']]))
    if any(t['per_arm_db'] is None for t in ev):
        bad.append(dict(status='violation',reason='crossing outside table'))
        for x in ch:
            if any(t['per_arm_db'] is None and x['route_id'] in (t['route_a'],t['route_b']) for t in ev):
                x['loss_db']=x['crossing_db']=None;x['unpriced']+='|crossing'
    if flags is not None:
        pinned={int(x['route_id']) for x in rows(INP/'reconstructed_ports.csv') if int(x['locked'])}
        if not flags.get('variable_radius',True) and any(t['non_r15'] for t in ch if t['route_id'] not in pinned):
            bad.append(dict(status='violation',reason='disabled variable radius'))
        if not flags.get('conventional',True) and any(not (t['non_r15'] or t['short_s'] or t['inclined'] or t['through']) for t in ch if t['route_id'] not in pinned):
            bad.append(dict(status='violation',reason='disabled conventional'))
        for flag,col in [('short_s','short_s'),('inclined','inclined'),('through','through'),('vertical','ordinary')]:
            if not flags.get(flag,True) and any(t[col] for t in ch):bad.append(dict(status='violation',reason='disabled '+flag))
    ct=Counter(x['status'] for x in bad)
    witness=level_witness(by) if not bad else None
    missing=sorted(set(ref)-seen)
    v=dict(passed=not bad and not missing,geometry_valid=not bad,complete=not missing,routed=len(rr),success_rate=len(rr)/1024,missing=len(missing),missing_ids=missing,ports_checked=len(rr)*2,source_sha256=sha(NET),geometry_sha256=sha(path),allow_crossings=allow,crossings=len(events),crossing_pairs=len({e[1:3] for e in events}),verified_strict_events=n,min_angle_deg=min((e[-1] for e in events),default=None),violations=ct['violation'],unresolved=ct['unresolved'],problem_examples=bad[:10],piece_count=len(spans),tests=counts,levels_um=sorted(by),max_step_um=max(x['max_step_um']for x in ch),min_radius_mm=min((x['min_radius_mm']for x in ch if x['min_radius_mm'] is not None),default=None),max_gap_mm=max(x['max_gap_mm']for x in ch),max_tangent_error=max(x['max_tangent_error']for x in ch),unpriced_routes=sum(x['loss_db'] is None for x in ch),max_frame_error_um=max(x['frame_length_error_um']for x in ch),max_frame_error_per_um=max(x['frame_k_error_per_um']for x in ch),min_clearance_um=50 if witness else None,global_min_including_crossings_um=0 if events else 50 if witness else None,clearance_witness=witness)
    if v['passed']:v.update(aggregate(ch))
    else:v['subset_only']=aggregate(ch)
    v['validation_s']=time.perf_counter()-start
    table(out/'events.csv',ev,['z_um','route_a','route_b','x_mm','y_mm','angle_deg','per_arm_db'])
    table(out/'channels.csv',ch)
    if bad:write(out/'issues.json',bad)
    write(out/'validation.json',v)
    return v
def check_file(path,out=None,allow=False,flags=None):
    try:return verify(path,out,allow,flags)
    except Exception as e:
        dest=ensure(out or Path(path).parent)
        write(dest/'validation.json',dict(passed=False,geometry_valid=False,error=str(e),trace=traceback.format_exc()))
        raise
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('geometry',type=Path);ap.add_argument('--out',type=Path,required=True);ap.add_argument('--allow-crossings',action='store_true')
    opt=ap.parse_args()
    require(not (opt.out/'validation.json').exists(),'choose a fresh output folder')
    r=check_file(opt.geometry,opt.out,opt.allow_crossings)
    print(json.dumps(r,ensure_ascii=False,indent=2))
    if not r['passed']:raise SystemExit(2)
