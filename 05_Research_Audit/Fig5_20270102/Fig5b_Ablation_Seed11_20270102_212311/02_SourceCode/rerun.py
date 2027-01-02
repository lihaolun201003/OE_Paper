"""Fresh Windows reproduction. The destination cannot refer to any existing experiment."""
from pathlib import Path
import argparse,datetime,sys,shutil,subprocess,os,json
if __name__=='__main__':
    sub=Path(__file__).resolve().parent;src=sub.parent
    parser=argparse.ArgumentParser(description='Fresh 4-arm single-seed weave comparison. Only input, source, executable and configuration are copied.')
    parser.add_argument('--out',type=Path,default=Path.home()/('Fig5b_Ablation_Seed11_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S')))
    a=parser.parse_args();dst=a.out.resolve()
    if dst.is_relative_to(src):raise ValueError('destination must be outside existing experiment')
    dst.mkdir(parents=True,exist_ok=False)
    for name in ['01_Inputs','02_SourceCode','03_Configurations']:
        shutil.copytree(src/name,dst/name,ignore=shutil.ignore_patterns('*.pdb','*.lib','__pycache__'))
    cfg=json.loads((dst/'03_Configurations/locked.json').read_bytes())
    for x in cfg['groups']:
        folder=dst/x[-1]
        if folder.resolve().parent!=dst:raise ValueError('invalid folder')
        folder.mkdir()
    for name in ['08_Validation','09_Origin_Data','10_Reports']:(dst/name).mkdir()
    os.environ.update(PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1')
    for name,log in [('source_audit','source_check'),('run','campaign'),('validate','validation'),('collect','collection'),('time_checkpoints','time_checkpoints')]:
        print(datetime.datetime.now(),name,dst,flush=True)
        with (dst/'10_Reports'/(log+'.log')).open('xb')as f:
            subprocess.run([sys.executable,'-B','-u',name+'.py'],cwd=dst/'02_SourceCode',stdout=f,stderr=subprocess.STDOUT,check=True)
    print(dst/'09_Origin_Data/Fig5b.csv')


