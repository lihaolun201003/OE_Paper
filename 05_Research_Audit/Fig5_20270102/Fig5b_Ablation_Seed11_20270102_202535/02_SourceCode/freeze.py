"""Freeze before solving. No result-derived parameters."""
from wg import *
import platform,numpy,scipy,shapely,subprocess
C=BASE/'03_Configurations'
groups=[
 ['B1','Crossing-free routing only',False,False,'04_B1_CrossingFreeOnly'],
 ['B2','Without geometric optimization',True,False,'05_B2_WithoutGeometry'],
 ['B3','Without layer optimization',False,True,'06_B3_WithoutLayerAssignment'],
 ['B4','Full method',True,True,'07_B4_FullMethod']]
def fixed_files():
 return [*sorted(INP.glob('*.*')),*sorted(f for f in CODE.rglob('*') if f.suffix in ('.py','.cpp','.hpp','.exe') and 'upstream' not in f.parts and f.name not in ['prepare.py','postprocess.py','workbook_check.py','rerun.py','freeze.py','compare.py'])]
def verify_frozen():
 path=C/'locked.json'
 require(sha(path)==(C/'locked.sha256').read_text().strip(),'config drift')
 q=read(path)
 for f,s in q['sources'].items():require(sha(BASE/f)==s,('source drift',f))
 require(sha(NET)==RAW_SHA,'input')
 return q
if __name__=='__main__':
 require(not(C/'locked.json').exists(),'already locked')
 require((CODE/'02_Router/router.exe').is_file(),'build first')
 cfg=dict(groups=groups,seed=11,wall_limit_s=300,construction_rounds=100,post_dp_calls=20480,step_mm=.286,sa_steps=60000,T0=6.,Tf=.03,label_fee=.12,regular_slots=32,short_slots=10,spatial_steps=[-1,1,-2,2,-4,4,-6,6,-8,8,-9,9],variable_radii_mm=[17,20,23,25,30,40,50],initial_slots=1,threads=1,locks=0,allow_crossings=False,loss=False,kernel='factorial/chain',joint_during_construction='one visit per installed route after each nonfull pack, inside the same 300 s; rollback or lexicographic acceptance unchanged',max_displaced=6,objective='zero crossings and complete routing, then transitions, then length at equal transitions; construction DP uses 0.003/level, 0.008/mm, optional initial label mismatch 0.12',stop='First of 300 wall seconds from raw input including SA and catalogue (250 ms safety reserve for next atomic operation), 100 unsuccessful pack rounds, or 20480 joint DP probes after full routing. Validation and export excluded.',budget_basis='Local January performance audit uses 100 pack rounds, 0.286 mm steps and 20480 joint trials. Its F0 seed 8854 packing took 38.45 s. Wall limit allows longer orthogonal paths, cold generation and SA; no seed trials or tuning.',physical=read(INP/'physics.json'),sources={rel(f):sha(f)for f in fixed_files()},locked_at=timestamp())
 write(C/'locked.json',cfg)
 (C/'locked.sha256').write_text(sha(C/'locked.json')+'\n')
 build=BASE/'_build'
 write(C/'environment.json',dict(platform=platform.platform(),python=sys.version,numpy=numpy.__version__,scipy=scipy.__version__,shapely=shapely.__version__,compiler='Zig 0.13.0 c++ -O3 -DNDEBUG -std=c++17 -Wall -Wextra',cpu=platform.processor(),logical_cpus=os.cpu_count(),threads=1,python_exe=sys.executable))
 print(timestamp(),'LOCKED',sha(C/'locked.json'),len(cfg['sources']))

