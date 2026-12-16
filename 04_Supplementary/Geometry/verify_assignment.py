"""Audit fully routed assignment controls that were not accepted as the working baseline.

Run with the project's Python environment. All validator outputs go to isolated
copies inside OE_Paper/_work/geo/replay. No routing search is started.
"""
from pathlib import Path
import hashlib, json, os, shutil, sys
sys.dont_write_bytecode=True
paper=Path(__file__).resolve().parents[2]
root=paper.parent
target=paper/'_work/geo/replay'
target.mkdir(parents=True,exist_ok=True)
os.environ.update(TEMP=str(target),TMP=str(target),MPLCONFIGDIR=str(target/'mpl'))
def readonly(event,args):
    if event=='open' and not isinstance(args[0],int):
        path,mode,flags=args
        if (flags & (os.O_RDWR|os.O_CREAT|os.O_TRUNC|os.O_APPEND|os.O_WRONLY)) and not Path(path).resolve().is_relative_to(paper):
            raise PermissionError('External writes disabled',path)
    if event=='os.mkdir':
        path=Path(args[0])
        if not path.resolve().is_relative_to(paper):
            if path.is_dir():
                raise FileExistsError(str(path))
            raise PermissionError('External mkdir disabled',path)
    if event in ('os.remove','os.rmdir','os.rename'):
        if not Path(args[0]).resolve().is_relative_to(paper):
            raise PermissionError('External changes disabled',args)
sys.addaudithook(readonly)
project=root/'OpticalWaveguideRouter2D'
sys.path.insert(0,str(project))
from four_side_1024.fanout1024.coldstart20 import bootstrap
from four_side_1024.fanout1024.nonc4.validate_nc import validate_experiment
src=project/'experiments/COLD_START_20_HEIGHT_1024/04_initial_3d_and_e5_repair/nonc4_programme'
out={}
for name in ['E1_family_pure','E3_family_pure_sa_seed51']:
    base=src/name
    copy=target/name
    copy.mkdir(exist_ok=True)
    for file in ['assignment_1024.csv','layer_planes.json','physical_layer_stack.json','process_rules.json',
                 'routes_l3d.json','assignment_audit.json','fanout_selected.json','manual_frozen_check.json']:
        shutil.copyfile(base/file,copy/file)
    print('Checking',name,flush=True)
    check=validate_experiment(copy)
    h=hashlib.sha256((base/'routes_l3d.json').read_bytes()).hexdigest()
    if (check['routes_file_sha256']!=h or check['violation_count'] or
        check['nonc4']['manual_geometry_mismatch_count'] or
        not all(check[k] for k in ('validation_pass','geometry_pass','contract_pass','validator_consistency_passed'))):
        raise ValueError(('assignment replay failed',name,check.get('violations',[])[:2]))
    out[name]={k:check[k] for k in ('validation_pass','geometry_pass','contract_pass','violation_count',
         'violation_counts_by_check','routes_file_sha256','validator_consistency_passed','counts')}
    out[name]['frozen_U_mismatches']=check['nonc4']['manual_geometry_mismatch_count']
    print(name,h,check['validation_pass'],check.get('violations',[])[:2],flush=True)
target_report=Path(__file__).with_name('assignment_replay.json')
if '--write' in sys.argv[1:]:
    target_report.write_text(json.dumps(out,indent=2,ensure_ascii=False),encoding='utf-8')
elif json.loads(target_report.read_text(encoding='utf-8-sig'))!=out:
    raise ValueError('assignment replay differs from the archive')
