"""Read the three archived height schedules, reconstruct primitives and certify clearance.

No optimization is launched. Requires NumPy and Shapely 2 for the original checker.
"""
from pathlib import Path
import json, hashlib, sys, csv
sys.dont_write_bytecode=True
from curve_metrics import check,board_metrics
base=Path(__file__).resolve().parent
root=base.parents[2]
archive=root/'experiments/zero_crossing_1024'
sys.path.insert(0,str(archive))
import paths,certify

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def code(r):
    return {k:v for k,v in r.items() if k in
            ['route_id','source_endpoint','target_endpoint','source_side','target_side','relation',
             'start_z_mm','end_z_mm']}

ports={int(r['route_id']):r for r in csv.DictReader((root/'OpticalWaveguideRouter2D/experiments/COLD_START_20_HEIGHT_1024/10_best_valid/assignment_1024.csv').open(encoding='utf-8-sig'))}
target={r['route_id']:r for r in read(archive/'result/routes_l3d.json')['routes']}
meta=read(archive/'evidence/repeatability.json')
G4=root/'LOSS_AWARE_NATIVE_3D_ROUTING_1024/00_baseline_audit/G4/routes_l3d.json'
check(hashlib.sha256(G4.read_bytes()).hexdigest()==meta['primary_input_g4'],'input hash')
certify.self_test()
out=[]
for name in ('first_zero.txt','low_loss.txt','final.txt'):
    path=archive/'evidence'/name
    sig=hashlib.sha256(path.read_bytes()).hexdigest()
    check(sig==meta['hashes'][name]['original'],'schedule hash')
    rec=paths.restore('jitter5',path)
    routes=[dict(code(target[i]),parts=parts) for i,parts in sorted(rec.items())]
    if name=='final.txt':
        def shape(parts):
            return [{k:v for k,v in b.items() if k in ('kind','z_mm','start','end','z0','z1','primitives')} for b in parts]
        check(all(shape(parts)==shape(target[i]['parts']) for i,parts in rec.items()),'schedule mismatch')
    result,_,_=board_metrics(routes,ports)
    report=certify.certify(routes)
    check(report['clearance_pass'] and not report['violation_pairs'] and not report['unresolved_pairs'],'clearance')
    out.append(dict(schedule=name,sha256=sig,**result,clearance_pass=report['clearance_pass'],
                    unresolved=report['unresolved_pairs'],violations=report['violation_pairs']))
    print(name,result['transitions'],result['length_mm'],result['same_height_events'],report['clearance_pass'],flush=True)
check([r['transitions'] for r in out]==[9446,8230,8204],'transition counts')
if '--write' in sys.argv[1:]:
    (base/'schedule_replay.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
else:
    check(read(base/'schedule_replay.json')==out,'schedule replay differs from the archive')
