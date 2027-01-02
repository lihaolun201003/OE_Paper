"""Produce read-only summaries from the normal, immutable time trajectory. No additional solvers."""
from wg import *
from experiment import check
from collections import Counter
data=BASE/'09_Origin_Data'
def timer():
    out=[];pending=[];rels=[];same=[];on=['same','opposite','adjacent']
    for g,_,l,s,folder in check()['groups']:
        d=BASE/folder
        progress=rows(d/'native/progress.csv')
        rr=[r for r in progress if r['stage']=='weave']
        first=rr[0];end=rr[-1]
        full=read(d/'timing.json')['first_full_s']
        before=next((r for r in reversed(progress) if float(r['elapsed_s'])<=300 and r['stage']!='ready'),None)
        for tag,r in [('first_sweep',first),('last_at_or_before_300s',before),('construction_end',end),('final',progress[-1])]:
            if r:out.append(dict(group=g,reference=tag,elapsed_s=float(r['elapsed_s']),stage=r['stage'],iteration=int(r['iteration']),dp_calls=int(r['dp_calls']),candidate_evaluations=int(r['candidate_evaluations']),uncontested=int(r['uncontested']),pending=int(r['pending']),native_conflict_pairs=int(r['conflict_pairs']),native_conflict_cells=int(r['conflict_cells']),ever_full=bool(full and float(r['elapsed_s'])>=full)))
        byit={int(x['iteration']):x for x in rr}
        for it in (0,1,10,50,100,200,300,400,462,600,760):
            dh=byit.get(it)
            info=dict(group=g,iteration=it,observed=dh is not None,stopped_earlier=dh is None and it>int(end['iteration']),first_full_iteration=int(end['iteration']) if full is not None else None)
            same.append(dict(**info,**{k:(dh[k] if dh else None) for k in ['elapsed_s','dp_calls','candidate_evaluations','uncontested','pending','conflict_pairs','conflict_cells']}))
        ch=rows(d/'route_status_1024.csv')
        for relation in on:
            sub=[x for x in ch if x['relation']==relation];attempt=[x for x in sub if x['routed']=='True']
            rels.append(dict(group=g,relation=relation,total=len(sub),uncontested=len(attempt),pending=len(sub)-len(attempt),retained=sum(int(x['retained'])for x in attempt) if l else None))
        for x in ch:
            assert int(x['native_incident_pairs'])>=0
        ra={int(x['route_id']):x['relation']for x in ch}
        types=Counter()
        if (d/'native/final.moves.conflicts').exists():
            for q in (d/'native/final.moves.conflicts').read_text().splitlines():
                a,b=map(int,q.split())
                types[tuple(sorted([ra[a],ra[b]]))]+=1
        for j,rel in enumerate(sorted(on)):
            for rel2 in sorted(on)[j:]:pending.append(dict(group=g,first_relation=rel,second_relation=rel2,native_conflicts=types[rel,rel2]))
        assert sum(types.values())==int(end['conflict_pairs'])
        print(g,'first conflicts',first['conflict_pairs'],'at 300 s',None if not before else before['conflict_pairs'],'terminal',end['conflict_pairs'],'full',full,flush=True)
    for name,x in [('Time_Checkpoints',out),('Same_Iterations',same),('Coverage_by_Relation',rels),('Native_Pairs_by_Relation',pending)]:
        table(data/(name+'.csv'),x)
        write(data/(name+'.json'),x)
if __name__=='__main__':timer()

