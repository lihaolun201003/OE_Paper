"""Select every changed O1/O2 channel for a future paired propagation check.

Only archived geometry and prices are read. Nothing here runs a propagation experiment.
Default verifies the compact results. --write recomputes them. --refresh also retrieves
the geometry records from the local archive and verifies the registered input hashes.
"""
from pathlib import Path
import csv, math, json, gzip, hashlib, os, argparse, io
HERE=Path(__file__).resolve().parent
P=HERE.parents[1]
D=P/'02_Figures/data'
RAW=HERE/'paired_channel_geometry.json.gz'

def readrows(p):
    with (gzip.open if p.suffix=='.gz' else open)(p,'rt',encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def canon(x):
    return json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def sha(x):
    return hashlib.sha256(x).hexdigest()
def digest(p):
    return sha(p.read_bytes())
def write_or_check(p,t,write):
    if write:p.write_text(t,encoding='utf-8',newline='\n')
    else:assert t==p.read_text('utf-8'),p
def table(rows):
    out=io.StringIO()
    w=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(rows)
    return out.getvalue()
def evaluate(refresh=False,write=False):
    ids=range(1,1025)
    roles={'O0':'B12','O1':'B13','O2':'B14'}
    prices={int(r['height_um']):float(r['fund_db']) for r in readrows(D/'F4_transition.csv')}
    q={b:{} for b in roles}
    for t in readrows(D/'F5_F6_channels.csv.gz'):
        if t['scope']=='fund' and t['board'] in roles:q[t['board']][int(t['route_id'])]=t
    for b in q:
        assert set(q[b])==set(ids)
        assert sum(int(r['lifts']) for r in q[b].values())==1778
        assert all(int(r['crossing_events'])==0 for r in q[b].values())
    def delta(a,b,i,k='total_db'):
        return float(q[b][i][k])-float(q[a][i][k])
    def changed(a,b):
        return [i for i in ids if q[a][i]['route_hash']!=q[b][i]['route_hash']]
    active=changed('O1','O2')
    assert len(active)==12
    assert all(delta('O1','O2',i)==0 for i in ids if i not in active)
    reference=643
    assert len({q[b][reference]['route_hash'] for b in q})==1
    assert max(ids,key=lambda i:delta('O0','O2',i))==614
    assert max(ids,key=lambda i:delta('O1','O2',i))==614
    assert min(ids,key=lambda i:delta('O1','O2',i))==615
    panel=sorted(active+[reference])
    src={r['ID']:r for r in readrows(P/'05_Research_Audit/实验数据来源核对表.csv')}
    if refresh:
        base=Path(os.environ.get('OE_SP3D',Path.home()/'.codex/worktrees/sp3d/1217-report-materials/experiments/RSoft_SPATIAL_BEND_LOSS_AND_OPTIMAL_ROUTING_1024'))
        records={}
        for b,ref in roles.items():
            source=Path(src[ref]['source'])
            file=base/Path(*source.parts[1:]) if source.parts[0]=='SP3D' else P.parent/source
            assert digest(file)==src[ref]['sha256']
            z=json.loads(file.read_text('utf-8-sig'))['routes']
            assert len(z)==1024
            assert all(sha(canon(k))==q[b][k['route_id']]['route_hash'] for k in z)
            records[b]=[r for r in z if r['route_id'] in panel]
        RAW.write_bytes(gzip.compress(canon(records),mtime=0))
    raw=json.loads(gzip.decompress(RAW.read_bytes()))
    z={b:{r['route_id']:r for r in raw[b]} for b in roles}
    def steps(b,i):
        r=z[b][i]
        assert sha(canon(r))==q[b][i]['route_hash']
        assert all(s['kind'] in ('flat','transition') for s in r['parts'])
        h=[round((s['z1']-s['z0'])*1000) for s in r['parts'] if s['kind']=='transition']
        assert sum(h)==0 and len(h)==int(q[b][i]['lifts'])
        assert abs(sum(prices[abs(a)] for a in h)-float(q[b][i]['vertical_transition_db']))<1e-12
        return h
    for b in roles:
        assert set(z[b])==set(panel)
        for i in panel:steps(b,i)
    assert steps('O0',614)==steps('O1',614)==[-50,50]
    assert steps('O2',614)==[-300,300]
    assert steps('O1',610)==steps('O0',610)==[-300,100,200]
    assert steps('O2',610)==[-300,250,-50,100]
    def ds(x):return f'{x:.12f}'
    order=[610,614,615]+sorted(set(active)-{610,614,615},key=lambda i:(-abs(delta('O1','O2',i)),i))+[reference]
    selected=[]
    for i in order:
        group='peak' if i==610 else 'largest_rise' if i==614 else 'largest_decrease' if i==615 else 'same_geometry_control' if i==reference else 'remaining_changed'
        d=dict(route_id=i,selection=group,proposed_test='NOT_RUN')
        for b in roles:
            d[b+'_signed_heights_um']=' '.join(str(h) for h in steps(b,i))
            d[b+'_length_mm']=ds(float(q[b][i]['length_mm']))
            d[b+'_nominal_fundamental_loss_db']=ds(float(q[b][i]['total_db']))
        for key in ('propagation_db','planar_bend_db','vertical_transition_db','total_db'):
            d['O2_minus_O1_'+key]=ds(delta('O1','O2',i,key))
        d['O2_minus_O0_total_db']=ds(delta('O0','O2',i))
        d['same_O1_O2_hash']=int(i==reference)
        selected.append(d)
    margins=[]
    for a,b in (('O1','O2'),('O0','O2')):
        edit=changed(a,b)
        contrast=math.fsum(delta(a,b,i) for i in ids)
        assert all(not delta(a,b,i) for i in ids if i not in edit)
        worst={k:sorted(ids,key=lambda i:-float(q[k][i]['total_db'])) for k in (a,b)}
        assert all(worst[k][:2]==[610,643] for k in (a,b))
        peak=delta(a,b,610)
        margins.append(dict(baseline=a,alternative=b,n_changed=len(edit),sum_delta_db=ds(contrast),mean_delta_db=ds(contrast/1024),
                      uniform_pair_residual_threshold_db=ds(abs(contrast)/len(edit)),peak_delta_db=ds(peak),
                      uniform_per_guide_abs_threshold_for_peak_sign_db=ds(abs(peak)/2),
                      O2_gap_between_worst_and_second_db=ds(float(q[b][610]['total_db'])-float(q[b][643]['total_db']))))
    write_or_check(HERE/'paired_channel_plan.csv',table(selected),write or refresh)
    write_or_check(HERE/'paired_channel_margins.csv',table(margins),write or refresh)
    print('PASS | 12 O1/O2 differences, one common control and 39 price/geometry matches. Future tests remain unrun.')
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--write',action='store_true')
    ap.add_argument('--refresh',action='store_true')
    opts=ap.parse_args()
    evaluate(opts.refresh,opts.write)

