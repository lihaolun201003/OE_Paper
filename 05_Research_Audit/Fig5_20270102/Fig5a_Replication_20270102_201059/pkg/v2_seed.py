"""Select only the archived V2 seed 1 job. Run through rerun_local.py."""
from pathlib import Path
import sys

if __name__=='__main__':
    base=Path(sys.argv[1])
    sys.path.insert(0,str(base/'03_experiments'))
    import run_e2_variable_radius as driver
    build=driver.build_jobs
    def select(args):
        jobs=[q for q in build(args) if q['id']=='V2_multi_radius_s1']
        if len(jobs)!=1:
            raise ValueError('Unexpected E2 job list')
        print(jobs,flush=True)
        return jobs
    driver.build_jobs=select
    driver.main(['--budget','90','--pool','16','--rounds','1','--workers','6',
                 '--seeds-key','3','--seeds-other','2','--out',str(base/'trial_results')])
