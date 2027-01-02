"""Run four arms sequentially, after freezing, in isolated interpreters."""
from wg import *
import subprocess
from freeze import verify_frozen
os.chdir(CODE)
cfg=verify_frozen()
for group,_,_,_,directory in cfg['groups']:
    if group not in sys.argv[1:] and len(sys.argv)>1:continue
    require(not list((BASE/directory).iterdir()),'existing result '+group)
    path=BASE/'10_Reports'/(group+'_run.log')
    print(timestamp(),group,'starting',flush=True)
    with path.open('xb') as log:
        r=subprocess.run([sys.executable,'-B','-u','solve.py',group],stdout=log,stderr=subprocess.STDOUT)
    print(timestamp(),group,'exit',r.returncode,flush=True)
    if r.returncode:print(path.read_text(encoding='utf8')[-1000:],flush=True)

