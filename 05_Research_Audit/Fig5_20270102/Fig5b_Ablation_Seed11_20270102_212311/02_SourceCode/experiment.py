from wg import *
import platform
CFG=BASE/'03_Configurations'
G=[['B1','Crossing-free routing only',False,False,'04_B1_CrossingFreeOnly'],['B2','Without geometric optimization',True,False,'05_B2_WithoutGeometry'],['B3','Without layer optimization',False,True,'06_B3_WithoutLayerAssignment'],['B4','Full method',True,True,'07_B4_FullMethod']]
cfg=dict(groups=G,seed=11,step=.25,margin=.23,rigid=.3,history=.26,style=0,factor=1.25,threads=1,rounds=760,polish_passes=[8,9],limit_s=3600,sa_steps=60000,T0=6.,Tf=.03,radii=[17.,20.,23.,25.,30.,40.,50.],radius_slots=2,skew_magnitudes=[1,2,4,6,8,9],raw=RAW_SHA,
    initial='Plain R15 orthogonal basis, port-only U arms. Optional contiguous-S jitter = Random(2000*seed+route_id).uniform(.10,.90) as in A. Compare all options with same congestion against same settled routes once, then fix XY.',
    labeling='ON: family_pure SA seed=11, mode=0 using init. OFF: init=interface placeholder, mode=1 free star. No fixed U heights. Directional cell style is zero for all arms.',
    route='Original A weave graph, 20-height star DP with rigid skew edge if needed, accumulated history, re-route conflict group plus sampled unblocked routes, until zero or final index 760. R15 basic ramps, abs(step)<=9. No optical terms.',
    metric='DP calls count every admissible base star solved. Candidate eval is one call of Solver::route. Before zero, count all nets with no current occupancy conflicts. All endpoints of a residual pair are marked unresolved. Do not retain a cherry-picked cover.',
    stop='End at iteration 760 inclusive or 3600 s from raw load incl. assignment, catalogue, weaving and both polishing stages. After zero use up to 8+9 passes, with early convergence. Output and validation excluded from search.',
    objective='Full zero occupancy conflict first. Then fewer lifts, then shorter analytic length at equal lifts. No annealing on geometry or optical terms.')
def check():
    p=CFG/'locked.json'
    require(sha(p)==(CFG/'locked.sha256').read_text().strip(),'changed config')
    f=read(p)
    require(sha(NET)==RAW_SHA and f['groups']==G,'changed net or design')
    for name,h in f['files'].items():require(sha(BASE/name)==h,'changed '+name)
    return f
if __name__=='__main__':
    import numpy,scipy,shapely
    assert not (CFG/'locked.json').exists()
    assert sha(CODE/'original_A/weave.cpp')=='dc1b31c3b0fd958c088984d81b2047deab3ee3166f4b479a7b5acbbce84f3879'
    assert sha(NET)==RAW_SHA
    files=[*sorted(INP.glob('*.*')),*sorted(CODE.rglob('*.py')),CODE/'original_A/weave.cpp',CODE/'weave.cpp',CODE/'weave.exe',CODE/'weave.diff']
    assert (CODE/'run.py').exists()
    write(CFG/'environment.json',dict(python=sys.version,numpy=numpy.__version__,scipy=scipy.__version__,shapely=shapely.__version__,platform=platform.platform(),cpu=platform.processor(),hardware='Intel Core i9-13900HX',compiler='Zig 0.13.0 c++ -O3 -std=c++17 -DNDEBUG weave.cpp -o weave.exe',compiler_sha=sha(BASE/'_build/zig.exe')))
    write(CFG/'locked.json',dict(**cfg,locked_at=timestamp(),files={rel(f):sha(f)for f in files}))
    (CFG/'locked.sha256').write_text(sha(CFG/'locked.json')+'\n')
    print('locked',sha(CFG/'locked.json'),len(check()['files']),timestamp())

