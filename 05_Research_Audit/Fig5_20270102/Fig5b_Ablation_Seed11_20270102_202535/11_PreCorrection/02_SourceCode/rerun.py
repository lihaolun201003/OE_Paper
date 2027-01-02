"""Fresh identical experiment on Windows x64. Only sources, physics and netlist are copied."""
from pathlib import Path as P
import argparse,datetime,shutil,subprocess,sys,os
here=P(__file__).resolve().parent
root=here.parent
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--out',type=P,default=P.home()/('Fig5b_Ablation_Seed11_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S')))
    a=parser.parse_args();dest=a.out.resolve()
    if dest.is_relative_to(root):raise ValueError('choose a new sibling')
    dest.mkdir(parents=True,exist_ok=False)
    for d in ['01_Inputs','02_SourceCode','03_Configurations']:shutil.copytree(root/d,dest/d)
    for d in root.glob('0[4-9]_*'):(dest/d.name).mkdir()
    report=dest/'10_Reports';report.mkdir()
    os.chdir(dest/'02_SourceCode')
    os.environ.update(PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1')
    for script,tag in [('run_groups.py','campaign'),('postprocess.py','validation'),('compare.py','reconciliation')]:
        print(datetime.datetime.now(),script,flush=True)
        with (report/(tag+'.log')).open('xb')as f:
            subprocess.run([sys.executable,'-B','-u',script],stdout=f,stderr=subprocess.STDOUT,check=True)
    print(dest/'09_Origin_Data/Fig5b.csv')

