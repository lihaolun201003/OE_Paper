"""Stand-alone analytic acceptance, called on the exported file, never on solver state."""
from pathlib import Path
import sys
if __name__=='__main__':sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from wg import *
import continuous as g, curve_metrics as cm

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
    out={k:sum(a[k]for a in ch)for k in ('transitions','vertical_mm','short_s','short_s_joins','inclined','through','ordinary','straight_ramps','arcs','non_r15')}
    out['length_m']=math.fsum(a['length_mm']for a in ch)/1000
    out['max_transitions']=max(a['transitions']for a in ch)
    return out
def verify(path,out=None,allow=False,flags=None):
    start=time.perf_counter();path=Path(path);out=ensure(out or path.parent)
    d=read(path);rr=sorted(d['routes'],key=lambda r:r['route_id'])
    ref,ports=reference();seen={r['route_id'] for r in rr}
    require(len(rr)==len(seen)>0 and seen<=set(ref) and d.get('units','mm')=='mm','coverage or units')
    by=defaultdict(list);ch=[];spans=[]
    for r in rr:
        a,ss=check_route(r,by);ch.append(a);spans.extend(ss)
    require(not allow,"crossing exemptions disabled")
    events=sorted(cm.intersections(by))
    ev=[dict(z_um=h,route_a=a,route_b=b,x_mm=x,y_mm=y,angle_deg=t)for h,a,b,x,y,t in events]
    count=Counter(i for e in events for i in e[1:3])
    for a in ch:a['crossing_incidence']=count[a['route_id']]
    bad,counts=clear(spans,set())
    if events:bad.append(dict(status="violation",reason="crossing-free hard target"))
    if not flags["special"] and any(a[k] for a in ch for k in ["short_s","non_r15","inclined","through"]):
        bad.append(dict(status="violation",reason="OFF gate"))
    missing=sorted(set(ref)-seen);ct=Counter(t["status"] for t in bad);n=0
    witness=level_witness(by)
    v=dict(passed=not bad and not missing,geometry_valid=not bad,complete=not missing,routed=len(rr),success_rate=len(rr)/1024,missing=len(missing),missing_ids=missing,ports_checked=len(rr)*2,source_sha256=sha(NET),geometry_sha256=sha(path),allow_crossings=allow,crossings=len(events),crossing_pairs=len({e[1:3] for e in events}),verified_strict_events=n,min_angle_deg=min((e[-1] for e in events),default=None),violations=ct['violation'],unresolved=ct['unresolved'],problem_examples=bad[:10],piece_count=len(spans),tests=counts,levels_um=sorted(by),max_step_um=max(x['max_step_um']for x in ch),min_radius_mm=min((x['min_radius_mm']for x in ch if x['min_radius_mm'] is not None),default=None),max_gap_mm=max(x['max_gap_mm']for x in ch),max_tangent_error=max(x['max_tangent_error']for x in ch),min_clearance_um=50 if witness else None,global_min_including_crossings_um=0 if events else 50 if witness else None,clearance_witness=witness)
    if v['passed']:v.update(aggregate(ch))
    else:v['subset_only']=aggregate(ch)
    v['validation_s']=time.perf_counter()-start
    table(out/'events.csv',ev,['z_um','route_a','route_b','x_mm','y_mm','angle_deg'])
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
