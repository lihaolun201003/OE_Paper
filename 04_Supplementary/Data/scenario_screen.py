"""Independent replay of the finite R4 candidate screen.
Use --refresh only with the raw project available. Default mode reuses the packed context.
"""
from pathlib import Path
import sys,os,json,csv,gzip,hashlib,collections
S=Path(__file__).resolve().parent;P=S.parents[1]
def read(p):
    op=gzip.open if p.suffix=='.gz' else open
    with op(p,'rt',encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def write(rows,p):
    with (S/p).open('w',encoding='utf-8-sig',newline='') as f:
        a=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');a.writeheader();a.writerows(rows)
packed=S/'scenario_screen_inputs.json.gz'
def refresh():
    src={a['ID']:a for a in read(P/'05_Research_Audit/实验数据来源核对表.csv')}
    v=Path(os.environ.get('OE_SP3D',Path.home()/'.codex/worktrees/sp3d/1217-report-materials/experiments/RSoft_SPATIAL_BEND_LOSS_AND_OPTIMAL_ROUTING_1024'))
    def path(k):
        p=v/src[k]['source'].split('/',1)[1]
        assert hashlib.sha256(p.read_bytes()).hexdigest()==src[k]['sha256']
        return p
    def js(k):return json.loads(path(k).read_text(encoding='utf-8-sig'))
    raw,local,profiles=map(lambda k:read(path(k)),['V14','V18','V19'])
    p=js('V20');f=js('V21')['groups']['R3']
    scenarios=p['scenarios']+f['cases'];caps=p['maxima_ndb']+f['ceilings_ndb']
    # Solutions use within-connection variant IDs, while the cost tables use global row indices.
    lookup={(int(t['route_id']),int(t['variant'])):int(t['index']) for t in raw}
    assert len(lookup)==len(raw)
    board={a:[lookup[rid,variant] for rid,variant in enumerate(js(k)['selected_indices'],1)] for a,k in [('O0','V25'),('R4','V22')]}
    assert all(sum(int(raw[i]['lifts']) for i in indices)==1778 for indices in board.values())
    assert len(raw)==len(local)==len(profiles)==9427
    items=[]
    for i,(a,b,c) in enumerate(zip(raw,local,profiles)):
        assert int(a['index'])==i and a['index']==b['index']==c['index'] and a['route_hash']==b['route_hash']==c['route_hash']
        x={**b,**c}
        items.append([int(a['route_id']),int(a['guarded_blocks'])]+[int(x[k]) if x[k] else None for k in scenarios])
    with packed.open('wb') as fd:
        with gzip.GzipFile(fileobj=fd,mode='wb',mtime=0) as g:g.write(json.dumps(dict(scenarios=scenarios,caps=caps,selected=board,choices=items),separators=(',',':')).encode())
def run():
    d=json.loads(gzip.decompress(packed.read_bytes()))
    opts=d['choices'];names=d['scenarios'];caps=d['caps'];boards=d['selected']
    assert len(opts)==9427 and len(names)==len(set(names))==len(caps)==32
    for tag,selection in boards.items():
        assert sorted(opts[i][0] for i in selection)==list(range(1,1025))
    assert all(max(opts[i][j+2] for i in boards['O0'])==caps[j] for j in range(32))
    def keep_count(g):
        return len(g),len({opts[i][0] for i in g})
    rows=[];g=list(range(len(opts)))
    for label,test in [('all',lambda a:True),('all_32_present',lambda a:None not in a),
                       ('exclude_guarded',lambda a:a[1]==0),
                       ('ten_local_caps',lambda a:all(x<=y for x,y in zip(a[2:12],caps[:10]))),
                       ('other_22_caps',lambda a:all(x<=y for x,y in zip(a[12:],caps[10:])))]:
        before=len(g);g=[i for i in g if test(opts[i])]
        n,links=keep_count(g)
        rows.append(dict(step=label,remaining_candidates=n,removed_at_step=before-n,represented_connections=links))
    assert [r['remaining_candidates'] for r in rows]==[9427,8395,8364,8332,8318]
    assert set(boards['R4']).issubset(g)
    write(rows,'scenario_filter.csv')
    rec=[]
    for j,k in enumerate(names):
        a,b=([opts[i][j+2] for i in boards[t]] for t in ('O0','R4'))
        assert max(a)==max(b)
        rec.append(dict(scenario=k,O0_total_ndb=sum(a),R4_total_ndb=sum(b),peak_both_ndb=max(a),R4_minus_O0_mean_db=(sum(b)-sum(a))/1024/1e9))
    check={r['scenario']:float(r['mean_delta_db']) for r in read(S.parent/'Optics/data/robust_profiles_32.csv') if r['board']=='R4'}
    assert all(abs(check[r['scenario']]-r['R4_minus_O0_mean_db'])<1e-12 for r in rec)
    write(rec,'scenario_R4.csv')
    print(rows)
    print('Least favorable',max(rec,key=lambda r:r['R4_minus_O0_mean_db']))
if __name__=='__main__':
    if '--refresh' in sys.argv:refresh()
    run()

