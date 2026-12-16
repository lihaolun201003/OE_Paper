"""Offline optical audit. Default check is portable. Rebuilds stay in this folder."""
from pathlib import Path
import argparse, subprocess, sys

HERE=Path(__file__).resolve().parent
def run(name):
    check=subprocess.run([sys.executable,'-B','-S',str(HERE/name)],cwd=HERE,stdout=subprocess.PIPE)
    if check.returncode:
        sys.stdout.buffer.write(check.stdout)
        raise SystemExit(check.returncode)
    if name.startswith('verify_'):
        print('PASS |',name,flush=True)
    else:
        sys.stdout.buffer.write(check.stdout)
        sys.stdout.buffer.flush()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--records',action='store_true',help='Rebuild from project tables and the included endpoint extract.')
    mode.add_argument('--raw',action='store_true',help='Also read native monitor, mode and FDTD files and regenerate the source map.')
    args=p.parse_args()
    if args.raw:
        run('verify_native.py')
        run('verify_controls.py')
    if args.records or args.raw:
        for section in ('legacy','domain','components','budgets','certificates','sensitivity'):
            run('verify_'+section+'.py')
    if args.raw:run('build_source_map.py')
    run('check_report.py')
