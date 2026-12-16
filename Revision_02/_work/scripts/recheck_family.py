"""Replicate run_nonc4's validator on isolated copied inputs, leaving the source unchanged."""
from roots import *
import shutil
sys.path.insert(0,str(C.parents[1]))
from four_side_1024.fanout1024.coldstart20 import bootstrap as B
B.install()
B.assert_20_height_profile('run_nonc4')
from four_side_1024.fanout1024.nonc4 import paths,validate_nc
paths.EXPERIMENT_ROOT=N
paths.BASELINE_21H_DIR=I
for s in [11,51,23,37]:
    src=N/f'E3_family_pure_sa_seed{s}'
    out=W/'family'/f'seed{s}'
    out.mkdir(parents=True,exist_ok=True)
    for n in ['routes_l3d.json','assignment_1024.csv','layer_planes.json','physical_layer_stack.json','process_rules.json','fanout_selected.json','failed_routes.json']:
        if (src/n).exists(): shutil.copyfile(src/n,out/n)
    result=validate_nc.validate_experiment(out)
    print(s, {k:result[k] for k in ['routes_file_sha256','validation_pass','geometry_pass','contract_pass','routed','failed','violation_count','violation_counts_by_check','runtime_seconds']},flush=True)
    assert hashlib.sha256((src/'routes_l3d.json').read_bytes()).hexdigest()==result['routes_file_sha256']
    assert result['routed']==len([t for t in j(src/'routes_l3d.json')['routes'] if t.get('parts')])
    assert result['nonc4']['manual_routes_frozen_to_baseline']
    if s==11:assert result['validation_pass'] and result['counts']['same_plane_crossings']==3275
