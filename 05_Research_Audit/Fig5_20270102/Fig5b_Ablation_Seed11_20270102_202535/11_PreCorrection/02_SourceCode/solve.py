"""One fresh process per group. No state restoration or solution input."""
from wg import *
from freeze import C,verify_frozen
import ctypes,subprocess,netlist,catalogue
def qpc():
    x=ctypes.c_longlong();f=ctypes.c_longlong()
    ctypes.windll.kernel32.QueryPerformanceFrequency(ctypes.byref(f))
    ctypes.windll.kernel32.QueryPerformanceCounter(ctypes.byref(x))
    return x.value/f.value
def solve(g):
    frozen=verify_frozen()
    name,method,layer,geom,folder=next(s for s in frozen['groups'] if s[0]==g)
    dest=BASE/folder
    dest.mkdir(exist_ok=True)
    require(not list(dest.iterdir()),'fresh directory required')
    cfg={**frozen,'special':geom,'layer':layer,'group':name,'method':method}
    write(dest/'task.json',dict(cfg,config_sha256=sha(C/'locked.json'),input_sha256=sha(NET),stage_start_utc=timestamp()))
    start=qpc()
    rr=netlist.load()
    t1=qpc()
    if layer:
        import weighted
        z,meta=weighted.assign(rr,{},'sa',cfg['seed'],dest/'layer',steps=cfg['sa_steps'],T0=cfg['T0'],Tf=cfg['Tf'],structured=True)
        label_fee=cfg['label_fee']
    else:
        z=[-1]*len(rr);label_fee=0
        require('weighted' not in sys.modules and 'family' not in sys.modules,'assignment leakage')
    labels=dest/'labels.in'
    labels.write_text(''.join(f'{r["route_id"]} {int(h)}\n'for r,h in zip(rr,z)),encoding='ascii')
    t2=qpc()
    cat=dest/'catalogue'
    data=catalogue.generate(cat,cfg)
    require(data['locked']==0,'pre-route')
    require(geom or ('free_shapes' not in sys.modules and data['by_family']['ordinary']==data['options']),'special leakage')
    require('model' not in sys.modules,'loss leakage')
    t3=qpc()
    native=ensure(dest/'native')
    cmd=[CODE/'02_Router/router.exe',cat/'catalog.bin',labels,native,'factorial',cfg['seed'],cfg['step_mm'],cfg['construction_rounds'],cfg['post_dp_calls'],1,1,0,1,(23 if geom else 1),label_fee,0,0,'-',4]
    env=dict(os.environ,F5_QPC=str(start),F5_WALL_LIMIT=str(cfg['wall_limit_s']))
    print(timestamp(),name,'catalogue',data['by_family'],'preparation_s',t3-start,flush=True)
    print('command:',subprocess.list2cmdline(list(map(str,cmd))),flush=True)
    t4=qpc()
    with open(native/'console.log','xb') as f:
        res=subprocess.run(list(map(str,cmd)),cwd=dest,env=env,stdout=f,stderr=subprocess.STDOUT,timeout=max(.01,cfg['wall_limit_s']-(qpc()-start)))
    end=qpc()
    require(res.returncode in [0,2],('native failure',res.returncode))
    hist=rows(native/'progress.csv')
    init=next(x for x in hist if x['stage']=='initial')
    full=next((x for x in hist if int(x['routed'])==1024 and int(x['crossings'])==0),None)
    firsttime=float(full['elapsed_s']) if full else None
    last=hist[-1]
    ready=float(hist[0]['elapsed_s'])
    final=float(last['elapsed_s'])
    timings=dict(input_s=t1-start,layer_s=t2-t1,catalogue_s=t3-t2,launcher_s=t4-t3,load_s=ready-(t4-start),construct_s=float(init['elapsed_s'])-ready,optimize_s=final-float(init['elapsed_s']),solver_runtime_s=final,including_process_exit_s=end-start,first_full_s=firsttime,construction_dp=int(init['calls']),optimization_dp=int(last['calls'])-int(init['calls']),calls=int(last['calls']),routed=int(last['routed']),end_utc=timestamp(),exit_code=res.returncode,stop_reason=('wall' if any(x['stage']=='timeout'for x in hist) else 'post_dp' if full else 'round_limit'),labels_sha256=sha(labels),catalogue_sha256=sha(cat/'catalog.bin'),kernel_sha256=sha(cmd[0]),command=list(map(str,cmd)),qpc_start=start,flags=dict(layer=layer,special=geom,zero=True),module_loads={m:m in sys.modules for m in ['family','weighted','free_shapes','model']})
    write(dest/'timing.json',timings)
    print(json.dumps(timings,ensure_ascii=False),flush=True)
if __name__=='__main__':solve(sys.argv[1])

