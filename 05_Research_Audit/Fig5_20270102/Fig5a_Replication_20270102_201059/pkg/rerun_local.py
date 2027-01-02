"""Run the archived C4, E3-seed11 and G4-to-V2 stages and replay Z8204.

Read verified source files from local checkouts, or their specified revisions with
git show. The original trees are never written. Use Python 3.10+, NumPy, Shapely 2.
The original zero-board optimizer is NOT part of this replay.
"""
import argparse
import csv
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import recount

HERE = Path(__file__).resolve().parent
EXPERIMENT = 'experiments/COLD_START_20_HEIGHT_1024'
V2DIR = 'trial_results/V2_multi_radius_s1'
PREFIX = 'four_side_1024.fanout1024.coldstart20.'


def stage(repos, dst):
    """Pin input contents while allowing line-ending changes in a Windows checkout."""
    with (HERE/'data/sources.csv').open(encoding='utf-8-sig') as f:
        items = list(csv.DictReader(f))
    missing = []
    for it in items:
        root = repos/it['repo']
        target = dst/it['target']
        path = root/it['path']
        if not target.resolve().is_relative_to(dst) or not path.resolve().is_relative_to(root.resolve()):
            raise ValueError('Unexpected path in inventory')
        def valid(data):
            return hashlib.sha256(data.replace(b'\r\n',b'\n')).hexdigest()==it['sha256_lf']
        data = path.read_bytes() if path.is_file() else None
        if data is None or not valid(data):
            data = None
            if (root/'.git').exists() and shutil.which('git'):
                result = subprocess.run(['git','-C',str(root),'show',it['revision']+':'+it['path']],
                                        stdout=subprocess.PIPE,stderr=subprocess.PIPE)
                if result.returncode==0 and valid(result.stdout):
                    data=result.stdout
        if data is None:
            missing.append(it)
        else:
            target.parent.mkdir(parents=True,exist_ok=True)
            target.write_bytes(data)
    if missing:
        (dst/'missing.json').write_text(json.dumps(missing,indent=2),encoding='utf-8')
        raise RuntimeError('Missing or mismatched inputs. Inspect '+str(dst/'missing.json'))


def command(root,label,*argv):
    env={k:v for k,v in os.environ.items() if not k.upper().startswith('COLDSTART20_')}
    env.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',G4_ENABLE_MULTI_ARC='1',
               WAVEGUIDE_ROUTER_ROOT=str(root),PYTHONPATH=str(root),PYTHONUTF8='1',
               MPLCONFIGDIR=str(root/'mpl'))
    print('Running',label,flush=True)
    with (root/(label+'.log')).open('wb') as f:
        subprocess.run([sys.executable,'-B','-u',*map(str,argv)],cwd=root,env=env,
                       stdout=f,stderr=subprocess.STDOUT,check=True)


def cold(root):
    todo=[('initial','run_initial --stages ABCDEF --max-iters 3'),
          ('validate_c4','run_validate'),
          ('screen','run_nonc4 screen --seed 11 --time-budget 60'),
          ('seed11','run_nonc4 e3 --seed 11'),
          ('validate_e3','run_nonc4 select')]
    for tag,line in todo:
        module,*opts=line.split()
        command(root,tag,'-m',PREFIX+module,*opts)
    return {'C4':root/EXPERIMENT/'03_fanout_and_xy/run_initial_20h/routes_l3d.json',
            'E3':root/EXPERIMENT/'04_initial_3d_and_e5_repair/nonc4_programme/E3_family_pure_sa_seed11/routes_l3d.json'}


def radii(root, historical):
    base=root/'radius'
    engine=base
    tag='V2_current'
    if historical:
        tag='V2'
        engine=root/'staged_radius'
        for folder in ['02_engine','03_experiments','00_baseline_frozen']:
            shutil.copytree(base/folder,engine/folder)
        path=engine/'02_engine/vbr/router.py'
        s=path.read_text(encoding='utf-8')
        # Restore the documented E2 order: D56 search, THEN independent spatial repair.
        # This copy is for candidate production only. Repair uses the unchanged engine.
        gate="""            ok3d, blockers3d = self.obstacles.check(prims, task['route_id'])
            if not ok3d:
                rejected['transition_3d_clearance'] += 1
                continue
            crossing_eval = self.evaluate(task, prims)"""
        if s.count(gate)!=1:
            raise RuntimeError('Unexpected V2 source. Do not patch an unrecognized version.')
        path.write_text(s.replace(gate,'            crossing_eval = self.evaluate(task, prims)'),encoding='utf-8')
    command(root,tag+'_search',HERE/'v2_seed.py',engine)
    job=engine/V2DIR
    output=job/'routes_l3d_repaired.json'
    command(root,tag+'_repair',base/'99_manifest/repair_3d_clearance.py',
            '--payload',job/'routes_l3d.json','--out',output,'--policy','v2','--budget',80,'--pool',14)
    info=json.loads(output.with_suffix('.repair.json').read_text(encoding='utf-8'))
    recount.require(info['audit_valid'] and info['failed_bodies']==0 and info['remaining_body_parts']==1110,info)
    # Variable radii are checked against R >= 15, not the fixed 15 mm rule.
    command(root,tag+'_validate',HERE/'validate_v2.py',base,output,tag,root/(tag+'_validation'))
    return {tag:output}


def zero(root):
    # Projection from G4, locations/target heights recovered from the final archived board.
    spec=importlib.util.spec_from_file_location('historical_paths',root/'rebuild/paths.py')
    paths=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(paths)
    paths.AUDIT=root/'projection'
    folder=paths.AUDIT/'G4'
    folder.mkdir(parents=True,exist_ok=False)
    frozen=root/'radius/00_baseline_frozen'
    shutil.copyfile(frozen/'routes_l3d.json',folder/'routes_l3d.json')
    shapes=paths.restore('jitter5', HERE/'verified/Z8204_recovered_schedule.txt')
    routes=[]
    for i,p in recount.load_ports().items():
        z=float(p['interface_z_mm'])
        r={k:p[k] for k in ('source_endpoint','target_endpoint','source_side','target_side','relation')}
        r.update(route_id=i,parts=shapes[i],start_z_mm=z,end_z_mm=z)
        routes.append(r)
    result=root/'Z8204_replay.json'
    result.write_text(json.dumps({'routes':routes}),encoding='utf-8')
    command(root,'zero_clearance',root/'rebuild/certify.py',result,'--rules',frozen/'process_rules.json',
            '--out',root/'zero_clearance.json')
    return {'Z8204':result}


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--repos',type=Path,required=True,help='Parent folder of the three repository checkouts')
    cli.add_argument('--out',type=Path,required=True,help='New scratch directory')
    cli.add_argument('--steps',nargs='+',default=['cold','current','v2','zero'],
                     choices=['cold','current','v2','zero','prepare'])
    args=cli.parse_args()
    root=args.out.resolve()
    root.mkdir(parents=True,exist_ok=False)
    stage(args.repos.resolve(),root)
    if args.steps==['prepare']:
        print('Verified source files staged in',root)
        return
    actions={'cold':cold, 'current':lambda x:radii(x,False), 'v2':lambda x:radii(x,True), 'zero':zero}
    results={'G4':root/'radius/00_baseline_frozen/routes_l3d.json'}
    errors={}
    for step in actions:
        if step not in args.steps:
            continue
        try:
            results.update(actions[step](root))
        except Exception as exc:
            errors[step]=str(exc)
            print('Failed',step,exc,flush=True)
    ports=recount.load_ports()
    refs=json.loads((HERE/'data/inputs.json').read_text(encoding='utf-8'))['boards']
    summary=[]
    for n,path in results.items():
        try:
            totals,_,_=recount.measure(n,recount.normalize(path,n,ports),ports)
            same=totals==refs[n.split('_')[0]]['reference_totals']
            summary.append([n,*totals,same,hashlib.sha256(path.read_bytes()).hexdigest()])
            if not same and n!='V2_current':
                errors[n]='Reference metrics differ. Do not substitute an archived run.'
        except Exception as exc:
            errors[n]=str(exc)
    recount.write_table(root/'stage_results.csv','layout channels events pairs transitions length_m reference_match sha256'.split(),summary)
    (root/'issues.json').write_text(json.dumps(errors,indent=2),encoding='utf-8')
    print(*summary,sep='\n')
    if errors:
        raise SystemExit('See issues.json and the per-stage logs.')


if __name__=='__main__':
    main()
