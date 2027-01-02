"""Only fresh directories. The native A solver has no restore entrypoint."""
from wg import *
from experiment import check,CFG
import subprocess,ctypes

def now():
    unit=ctypes.c_longlong();value=ctypes.c_longlong()
    ctypes.windll.kernel32.QueryPerformanceFrequency(ctypes.byref(unit))
    ctypes.windll.kernel32.QueryPerformanceCounter(ctypes.byref(value))
    return value.value/unit.value
def run(g):
    cf=check()
    name,method,l,s,folder=next(r for r in cf['groups'] if r[0]==g)
    d=BASE/folder;require(not any(d.iterdir()),'existing results')
    native=ensure(d/'native');cat=ensure(d/'catalogue')
    cmd=[CODE/'weave.exe',cat/'paths.in','best.moves',cf['rounds'],cf['seed'],cf['step'],cf['margin'],int(not l),cf['rigid'],cf['history'],cf['style'],cf['factor']]
    cmd=list(map(str,cmd))
    write(d/'task.json',dict(group=g,layer=l,special=s,method=method,seed=cf['seed'],cold=True,config_sha256=sha(CFG/'locked.json'),input_sha256=sha(NET),kernel_sha256=sha(CODE/'weave.exe'),command=cmd,start=timestamp()))
    start=now()
    import netlist,projections
    rr=netlist.load();t1=now()
    if l:
        import weighted
        zz,info=weighted.assign(rr,{},'sa',cf['seed'],d/'layer',steps=cf['sa_steps'],T0=cf['T0'],Tf=cf['Tf'],structured=True)
        z=list(map(int,zz))
    else:z=[projections.index(r['start_z_mm'])for r in rr]
    table(d/'labels.csv',[dict(route_id=r['route_id'],interface=projections.index(r['start_z_mm']),init=h,optimized_label=h if l else None) for r,h in zip(rr,z)])
    t2=now()
    bank=projections.create(rr,z,s,cat,cf);t3=now()
    loaded={k:k in sys.modules for k in ('weighted','family','free_shapes','model')}
    require(loaded==dict(weighted=l,family=l,free_shapes=s,model=False),'gate')
    print(timestamp(),g,bank['by_family'],'seconds',t3-start,flush=True)
    print(subprocess.list2cmdline(cmd),flush=True)
    env=dict(os.environ,START_QPC=str(start),TIME_LIMIT=str(cf['limit_s']))
    with (native/'weave.log').open('xb')as f:
        result=subprocess.run(cmd,cwd=native,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=max(.01,cf['limit_s']-(now()-start)))
    t4=now()
    if result.returncode not in [0,2]:
        print((native/'weave.log').read_text(errors='replace')[-1024:]);raise RuntimeError(result.returncode)
    tr=rows(native/'progress.csv');init=next(x for x in reversed(tr)if x['stage']=='weave')
    last=tr[-1];full=int(init['conflict_pairs'])==0
    require(last['stage']=='final' and full==(result.returncode==0),'native exit')
    ready=float(tr[0]['elapsed_s']);end=float(last['elapsed_s']);weave_end=float(init['elapsed_s'])
    stop='wall' if end>=cf['limit_s']-.5 else 'zero_then_polish' if full else 'round_limit'
    times=dict(group=g,exit_code=result.returncode,stop=stop,end=timestamp(),input_s=t1-start,layer_s=t2-t1,catalogue_s=t3-t2,native_load_s=ready-(t3-start),construct_s=weave_end-ready,polish_s=end-weave_end,first_full_s=weave_end if full else None,runtime_s=end,exit_s=t4-start,dp_calls=int(last['dp_calls']),evaluations=int(last['candidate_evaluations']),iteration=int(init['iteration']),conflict_pairs=int(last['conflict_pairs']),uncontested=int(last['uncontested']),labels_sha256=sha(d/'labels.csv'),modules=loaded)
    write(d/'timing.json',times);print(json.dumps(times),flush=True)
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--worker':run(sys.argv[2])
    else:
        conf=check()
        for g,_,_,_,folder in conf['groups']:
            if len(sys.argv)>1 and g not in sys.argv[1:]: continue
            require(not any((BASE/folder).iterdir()),'existing results '+g)
            print(timestamp(),g,'start',flush=True)
            with (BASE/'10_Reports'/(g+'_run.log')).open('xb')as f:
                r=subprocess.run([sys.executable,'-B','-u',str(CODE/'run.py'),'--worker',g],cwd=CODE,stdout=f,stderr=subprocess.STDOUT)
            print(timestamp(),g,'exit',r.returncode,flush=True)
            r.check_returncode()

