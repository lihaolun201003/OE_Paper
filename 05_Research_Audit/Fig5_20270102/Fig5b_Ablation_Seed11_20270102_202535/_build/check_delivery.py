from pathlib import Path as P
from collections import Counter
import datetime,math,csv,sys,zipfile,os
root=P(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'02_SourceCode'))
from wg import *
from freeze import verify_frozen
from rerun import interrupted_only
frozen=verify_frozen()
assert not interrupted_only(root,frozen['groups'])
org=BASE/'09_Origin_Data'
report=BASE/'10_Reports'
a=BASE.parent/'Fig5a_Replication_20270102_201059'
assert sha(a/'Fig5a.csv')==sha(a/'Results/Fig5a.csv')
events=rows(a/'Results/Events.csv');channels=rows(a/'Results/Channels.csv'); av=read(a/'Validation.json')
for row in rows(a/'Fig5a.csv')+rows(a/'Results/Shared_G4.csv'):
    k=row['layout']
    ef=[e for e in events if e['layout']==k]
    ch=[c for c in channels if c['layout']==k]
    assert len(ch)==len({c['route_id'] for c in ch})==1024
    assert len(ef)==int(row['same_height_crossings'])
    assert len({tuple(sorted([e['route_a'],e['route_b']])) for e in ef})==int(row['unordered_pairs'])
    assert sum(int(c['transitions'])for c in ch)==int(row['transitions'])
    assert sum(int(c['crossing_incidence'])for c in ch)==2*len(ef)
    assert abs(math.fsum(float(c['length_mm']) for c in ch)/1000-float(row['length_m']))<1e-8
    assert av[k]['both_agree'] and av[k]['levels_ok'] and sha(a/'Geometry'/(k+'.json'))==av[k]['sha256']
    print(k,len(ef),row['unordered_pairs'],row['transitions'],row['length_m'])
assert sha(a/'Geometry/G4.json')=='35d7ebed00339bee21fe0ca47075c9b34008120522a47933a099efacf0b90753'
assert sha(a/'preflight/outputs/manual_c4_new_connectivity/inputs/connectivity_1024.csv')==sha(NET)
assert read(report/'fairness.json')['pass_all']
assert sha(BASE/'中文实验总结.md')==sha(report/'中文实验总结.md')
assert (BASE/'README.md').exists() and (BASE/'02_SourceCode/rerun.py').exists()
for k in ('Module_Switches','Validation_Summary','Stage_Times','Convergence_History','Fig5b','Timing_Audit','Structure_Counts'):
    out=read(org/(k+'.json'))
    csvrows=rows(org/(k+'.csv'))
    assert len(out)==len(csvrows) and all({key:str(t)if t is not None else '' for key,t in item.items()}==row for item,row in zip(out,csvrows))
x=list(BASE.glob('outputs/*/Fig5b.xlsx'))
assert len(x)==1 and zipfile.ZipFile(x[0]).testzip() is None
m=rows(org/'Missing_Channels.csv')
hist=rows(org/'Convergence_History.csv')
totals=read(org/'Fig5b.json')
assert len(hist)==sum(len(rows(BASE/group[-1]/'native/progress.csv')) for group in frozen['groups'])
assert len(m)==sum(row['unrouted'] for row in totals)
for row,group in zip(totals,frozen['groups']):
    g=row['group'];d=BASE/group[-1]; assert g==group[0]
    missing={int(q['route_id'])for q in m if q['group']==g}
    assert len(missing)==row['unrouted'] and sorted(missing)==read(d/'failure_record.json')['missing_ids']
    assert row['routed_channels']==len(rows(d/'final/channels.csv'))==1024-len(missing)
    assert len(rows(d/'route_status_1024.csv'))==1024
    v=read(BASE/'08_Validation'/g/'final'/'validation.json')
    ids=[r['route_id']for r in read(d/'final/routes.json')['routes']]
    assert len(ids)==len(set(ids))==v['routed'] and set(ids)==set(range(1,1025))-missing
    assert sha(d/'final/routes.json')==v['geometry_sha256'] and sha(d/'native/initial.moves')==sha(d/'native/final.moves')
    assert not (d/'first_full').exists() and read(d/'incomplete.json')['no_first_full']
    assert v['crossings']==0 and len(rows(d/'final/events.csv'))==0
    tx=rows(d/'native/transactions.csv')
    mult=[r for r in tx if int(r['n_routes'])>1]
    stats=rows(d/'native/counts.csv')[0]
    assert len(mult)==int(stats['multi_attempted']) and sum(int(r['committed']) for r in mult)==int(stats['multi_committed'])>0
    assert sum(int(r['n_routes'])-1 for r in mult)==int(rows(d/'native/progress.csv')[-1]['joint_displaced'])
    assert float(rows(d/'native/progress.csv')[-1]['elapsed_s'])==row['runtime_s']<=frozen['wall_limit_s']
    print(g,len(ids),len(missing),row['runtime_s'],row['dp_calls'],v['geometry_valid'],v['passed'])
print('History',len(hist),'missing',len(m),'workbook',sha(x[0]),'locked files',len(frozen['sources']))
def relevant():
    for f in BASE.iterdir():
        if f.name in ['_build','SHA256SUMS.txt']:continue
        if f.is_file():yield f
        elif f.is_dir():yield from (k for k in f.rglob('*') if k.is_file())
    for q in (BASE/'_build',BASE/'_build/workbook'):
        yield from (e for e in q.iterdir() if e.is_file() and e.suffix in ('.ps1','.py','.mjs','.log'))
items=sorted(relevant())
manifest=BASE/'SHA256SUMS.txt'
sums=''.join(f'{sha(f)}  {rel(f)}\n'for f in items)
if not manifest.exists():manifest.write_text(sums,encoding='utf8')
assert manifest.read_text(encoding='utf8')==sums
print('All checks passed. B manifest',len(items),'files.',sum(f.stat().st_size for f in items),'bytes')

