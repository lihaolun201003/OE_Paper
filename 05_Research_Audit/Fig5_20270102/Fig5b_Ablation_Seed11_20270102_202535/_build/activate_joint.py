"""Connect the existing transaction to partial boards. Do not change thresholds or candidate families."""
from pathlib import Path as P
import difflib
root=P(__file__).resolve().parent.parent
here=root/'02_SourceCode'
archive=root/'11_PreCorrection/02_SourceCode'
changes=[]
def update(file,replacements):
 s=a=(archive/file).read_text(encoding='utf8')
 for old,new in replacements:
  assert s.count(old)==1,old
  s=s.replace(old,new)
 (here/file).write_text(s,encoding='utf8')
 changes.extend(difflib.unified_diff(a.splitlines(True),s.splitlines(True),'pre/'+file,'active/'+file))
update('02_Router/kernel.cpp',[
('bool construct(bool fixedInitially','void joint_pack(int pass);\nbool construct(bool fixedInitially'),
('        if(strictBody)break;', '''        if(strictBody)break;
        if(!missing.empty()&&!expired()){
            joint_pack(pass);
            stats("joint_pack",pass);
        }'''),
('#include "advanced.hpp"','''#include "advanced.hpp"
// Same joint transaction during construction. Only touch already-installed
// nets. Unrouted nets are neither fabricated nor used as transaction inputs.
void joint_pack(int pass){
    vector<int>order;
    for(int i=1;i<=N;++i)if(!nets[i].bins.empty()&&!nets[i].locked)order.push_back(i);
    mt19937 tickets(uint32_t(seed)+38219u+uint32_t(pass)*0x9e3779b9u);
    shuffle(order.begin(),order.end(),tickets);
    budget=numeric_limits<int>::max();
    for(int id:order){
        if(expired())break;
        int ticket=tickets()%1000000;
        double x=double(tickets())/4294967296.;(void)tickets();
        int key=selectKey(id,ticket,pass,-1);
        chain(id,key,x,pass,0.);
    }
}''')])
update('freeze.py',[("kernel='factorial/chain'","kernel='factorial/chain',joint_during_construction='one visit per installed route after each nonfull pack, inside the same 300 s; rollback or lexicographic acceptance unchanged'")])
update('compare.py',[('    attempts=Counter();bias_ok=True;mode_ok=True',"""    # The pre-completion transaction uses no label penalty, identical to chain after completion.
    joint_intervals=[];prev=0
    for trace in rows(nat/'progress.csv'):
        k=int(trace['calls'])
        if trace['stage']=='joint_pack':joint_intervals.append((prev,k))
        prev=k
    check('joint_exercised',bool(joint_intervals)and int(stat['multi_attempted'])>0)
    attempts=Counter();bias_ok=True;mode_ok=True"""),
("if layer and j<=t['construction_dp'] else 0.","if layer and j<=t['construction_dp'] and not any(start<j<=end for start,end in joint_intervals) else 0."),
("dp_calls=j,generated=cat['options']","dp_calls=j,construction_joint_dp=sum(b-a for a,b in joint_intervals),generated=cat['options']")])
(here/'activate_joint.diff').write_text(''.join(changes),encoding='utf8')
combined=(archive/'changes.diff').read_text(encoding='utf8')
(here/'changes.diff').write_text(combined+''.join(changes),encoding='utf8')

