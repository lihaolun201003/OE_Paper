"""Audit the single last saved pack.moves of each process. No checkpoint replaces a final result."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'02_SourceCode'))
from wg import *
import catalogue,verify
from freeze import verify_frozen
import traceback
cfg=verify_frozen()
top=ensure(BASE/'08_Validation'/'Saved_Pack')
summary=[]
def saved(where,d):
    native=d/'native';g=d.name.split('_')[1]
    task=read(d/'task.json')
    state=next(r for r in reversed(rows(native/'progress.csv')) if r['stage']=='pack')
    moves=native/'pack.moves'
    plans=catalogue.schedules(moves)
    assert len(plans)==int(state['routed'])
    assert task['input_sha256']==sha(NET)==RAW_SHA
    stage=ensure(top/where/g)
    geofile=stage/'routes.json'
    if not geofile.exists():
        reader=catalogue.Reader(d/'catalogue',task)
        geom=reader.routes(plans)
        write(geofile,dict(group=g,stage='pack',units='mm',iteration=int(state['pass']),source=rel(d),schedule_sha256=sha(moves),routes=geom),True)
    assert read(geofile)['schedule_sha256']==sha(moves)
    if not (stage/'validation.json').exists():
        verify.check_file(geofile,stage,False,dict(special=task['special']))
    v=read(stage/'validation.json');m=v if v['passed'] else v['subset_only']
    assert v['geometry_sha256']==sha(geofile) and v['routed']==len(plans)
    assert m['transitions']==int(state['transitions']) and abs(m['length_m']*1000-float(state['length_mm']))<1.e-5
    item=dict(process=where,group=g,nonterminal=True,stage='pack',iteration=int(state['pass']),dp_calls=int(state['calls']),elapsed_s=float(state['elapsed_s']),routed=v['routed'],crossings=v['crossings'],violations=v['violations'],unresolved=v['unresolved'],geometry_valid=v['geometry_valid'],board_pass=v['passed'],schedule_sha256=sha(moves),geometry_sha256=sha(geofile))
    summary.append(item)
    print(where,g,item['iteration'],v['routed'],v['violations'],v['unresolved'],v['geometry_valid'],flush=True)
    if where.startswith('12_'):
        now=BASE/d.name
        cat=read(d/'catalogue/catalog.json')
        assert not (native/'final.moves').exists()
        assert all(sha(now/s)==sha(d/s) for s in ['labels.in','catalogue/catalog.bin','catalogue/bodies.jsonl.gz'])
        assert read(now/'task.json')['config_sha256']==task['config_sha256']==sha(BASE/'03_Configurations/locked.json')
        complete=0
        with (native/'evaluations.csv').open('rb')as old,(now/'native/evaluations.csv').open('rb')as new:
            for a,b in zip(old,new):
                if not a.endswith(b'\n'):break
                assert a==b,(complete,a,b)
                complete+=1
        write(d/'interruption.json',dict(condition='external timeout before native terminal write',board_pass=False,terminal_solution_available=False,same_frozen_config=True,same_catalogue_and_labels=True,matching_complete_evaluation_prefix=complete-1,checkpoint=item,checkpoint_view=rel(stage),use_in_main_table=False))
    if where.startswith('11_'):
        audit=read(d/'final/review.json');v0=read(d.parent/'08_Validation'/g/'final/validation.json')
        assert all(audit['checks'].values())
        write(d/'failure_record.json',dict(board_pass=False,termination=read(d/'timing.json')['stop_reason'],routed=v0['routed'],unrouted=v0['missing'],missing_ids=v0['missing_ids'],geometry_valid=v0['geometry_valid'],violations=v0['violations'],unresolved=v0['unresolved'],use_in_main_table=False))
failed=[]
for where,folder in [('Formal',BASE),('11_PreCorrection',BASE/'11_PreCorrection'),*((d.name,d)for d in sorted(BASE.glob('12_Timeout_Attempt*')))]:
    for d in sorted(folder.glob('0?_B*')):
        if (d/'native/pack.moves').is_file():
            try:saved(where,d)
            except Exception:
                traceback.print_exc()
                failed.append(str(d))
table(top/'Saved_Checkpoints.csv',summary)
assert not failed,failed

