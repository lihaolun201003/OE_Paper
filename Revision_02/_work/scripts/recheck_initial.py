"""Re-run the existing independent 20-height geometry validator, writing only into the second revision."""
from roots import *
sys.path.insert(0,str(C.parents[1]))
from four_side_1024.fanout1024.coldstart20 import bootstrap as B
B.install()
B.assert_20_height_profile('run_validate')
from four_side_1024.fanout1024.reheight21 import validate21
for name,folder in [('initial',I)]+[('seed'+str(s),N/f'E3_family_pure_sa_seed{s}')for s in [11,51,23,37]]:
    out=W/'recheck'/name
    out.mkdir(exist_ok=True,parents=True)
    result=validate21.validate(run_dir=folder,out_dir=out,skip_min_clearance=False,skip_crossings=False,verbose=True)[0]
    print(name, {k:result[k] for k in ['routes_file_sha256','validation_pass','geometry_pass','contract_pass','routed','failed','violation_count','violation_counts_by_check','runtime_seconds']}, flush=True)
    assert hashlib.sha256((folder/'routes_l3d.json').read_bytes()).hexdigest()==result['routes_file_sha256']
    assert result['routed']==len([t for t in j(folder/'routes_l3d.json')['routes'] if t.get('parts')])

