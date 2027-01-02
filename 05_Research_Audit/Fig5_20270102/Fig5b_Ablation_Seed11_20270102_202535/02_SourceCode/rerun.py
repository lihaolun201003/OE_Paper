"""Direct fresh Windows rerun. A completed terminal snapshot is never retried."""
from pathlib import Path as P
import argparse,datetime,shutil,subprocess,sys,os,json
here=P(__file__).resolve().parent
root=here.parent

def interrupted_only(dest,groups):
    """Archive only an external kill with no final snapshot. No search work is reused."""
    report=dest/'10_Reports'
    retries=[]
    backup=dest/'12_Timeout_Attempt1'
    for group,_,_,_,folder in groups:
        site=(dest/folder).resolve()
        log=(report/(group+'_run.log')).resolve()
        if (site/'timing.json').is_file():continue
        if site.parent!=dest or log.parent!=report or site.name!=folder or backup.resolve().parent!=dest:
            raise ValueError('Invalid run directory')
        if (site/'native/final.moves').exists() or not log.exists() or 'subprocess.TimeoutExpired:' not in log.read_text(encoding='utf-8',errors='replace'):
            raise RuntimeError('Inspect the failed run in '+str(site))
        backup.mkdir(exist_ok=True)
        if (backup/folder).exists() or (backup/log.name).exists():raise FileExistsError(backup)
        site.rename(backup/folder)
        log.rename(backup/log.name)
        site.mkdir()
        retries.append(group)
    if retries:shutil.copy2(report/'campaign.log',backup/'campaign.log')
    return retries

if __name__=='__main__':
    parser=argparse.ArgumentParser(description='Create a fresh experiment directory. Run four arms in sequence. Only external interruptions without a terminal snapshot are restarted once.')
    parser.add_argument('--out',type=P,default=P.home()/('Fig5b_Ablation_Seed11_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S')))
    a=parser.parse_args();dest=a.out.resolve()
    if dest.is_relative_to(root):raise ValueError('choose a new sibling')
    dest.mkdir(parents=True,exist_ok=False)
    for d in ['01_Inputs','02_SourceCode','03_Configurations']:shutil.copytree(root/d,dest/d)
    conf=json.loads((dest/'03_Configurations/locked.json').read_bytes())
    groups=conf['groups']
    for g,_,_,_,folder in groups:
        if not folder.startswith('0') or (dest/folder).resolve().parent!=dest:raise ValueError(folder)
        (dest/folder).mkdir()
    for folder in ('08_Validation','09_Origin_Data','10_Reports'):(dest/folder).mkdir()
    report=dest/'10_Reports'
    os.chdir(dest/'02_SourceCode')
    os.environ.update(PYTHONUTF8='1',PYTHONDONTWRITEBYTECODE='1')
    def execute(script,tag,*args):
        print(datetime.datetime.now(),script,*args,flush=True)
        with (report/(tag+'.log')).open('xb')as f:
            subprocess.run([sys.executable,'-B','-u',script,*args],stdout=f,stderr=subprocess.STDOUT,check=True)
    execute('run_groups.py','campaign')
    retries=interrupted_only(dest,groups)
    if retries:execute('run_groups.py','restart1',*retries)
    if not all((dest/g[-1]/'timing.json').is_file()for g in groups):
        raise RuntimeError('Missing terminal data. All logs retained at '+str(dest))
    execute('postprocess.py','validation')
    if not all((dest/g[-1]/'final/review.json').is_file()for g in groups):
        raise RuntimeError('Validation failed. Inspect '+str(report/'validation.log'))
    execute('compare.py','reconciliation')
    print(dest/'09_Origin_Data/Fig5b.csv')

