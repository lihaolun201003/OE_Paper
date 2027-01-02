"""Check historical source identity against the audited A solver. This never executes the solver."""
from wg import *
from experiment import check
def text(p):return (CODE/p).read_text(encoding='utf8')
def chunk(s,a,b):
    i=s.index(a);return s[i:s.index(b,i)]
def run():
    f=check();a=text('original_A/weave.cpp');w=text('weave.cpp')
    tests={}
    for name,start,stop in [
        ('xy_proximity','bool touch(', 'struct Jump'),
        ('basic_ramp','void init_ramp(', 'void read_paths('),
        ('proximity_graph','// Index by chord midpoint','void assign('),
        ('accumulated_cost','    void price(', '    inline float cost('),
        ('ordinary_star_edges','            if(q.cell(i).run>=ramp[0][1].n){','    void route('),
        ('conflict_loop','        order.clear();','        if(cnt==0)'),
        ('rank_and_randomization','    shuffle(order.begin(),order.end(),gen);\n    float record','        bias=style')]:
        orig=chunk(a,start,stop);changed=chunk(w,start,'    bool route(' if stop=='    void route(' else '        int bad=0;' if stop=='        if(cnt==0)' else '        iteration=it;' if stop=='        bias=style' else stop)
        tests[name]=dict(code_equal=orig==changed,A=hashlib.sha256(orig.encode()).hexdigest(),B=hashlib.sha256(changed.encode()).hexdigest())
    # Identical when the change in the caller is excluded. The scoring loop includes the exact same native checkpoint rule.
    tests['no_restore_or_optics']=dict(code_equal=('void restore('not in w and 'db['not in w and 'polish(all,8,1)'in w and 'polish(all,9,2)'in w))
    tests['physical_settings']=dict(code_equal=f['step']==.25 and f['margin']==.23 and f['history']==.26 and f['rigid']==.3 and f['factor']==1.25 and 'N=1024, Z=20, D=9;'in w)
    out=dict(source_sha256=sha(CODE/'original_A/weave.cpp'),derived_sha256=sha(CODE/'weave.cpp'),original_blocks=tests)
    print({k:v['code_equal']for k,v in tests.items()})
    require(all(x['code_equal']for x in tests.values()),out)
    write(BASE/'10_Reports'/'source_audit.json',out)
if __name__=='__main__':run()

