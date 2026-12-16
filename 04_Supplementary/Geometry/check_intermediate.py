"""Disambiguate the 2040 and 1995 numerical matches in the historical runs.

Only reads archived logs and boards. This cannot establish whether another
experiment exists elsewhere. No router, verifier or solver is started.
"""
import argparse, csv, hashlib, io, json, re, sys
from pathlib import Path
sys.dont_write_bytecode=True
from curve_metrics import check

HERE=Path(__file__).resolve().parent

def inspect():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--project',type=Path,default=HERE.parents[2])
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    project=args.project.resolve()
    root=project/'experiments/optimize_1024/runs'
    pattern=re.compile(r'^(\d+) changes \d+ lifts (2040|1995) ')
    rows=[]
    def sha(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()
    for label,origin in [('s1','epsilon'),('s2','epsilon'),('s3','b1')]:
        folder=root/label
        source=root/origin/'routes_spatial.json'
        final=folder/'routes_spatial.json'
        validation=folder/'validation.json'
        run=folder/'run.log'
        v=json.loads(validation.read_text(encoding='utf-8-sig'))
        check(v['source_sha256']==sha(source) and v['board_sha256']==sha(final),'board provenance')
        board=json.loads(final.read_text(encoding='utf-8-sig'))['routes']
        cost=sum(p['kind']!='flat' for r in board for p in r['parts'])
        check(v['experimental_geometry_pass'] and v['lifts']==cost and len(board)==1024,'final layout')
        lines=run.read_text(encoding='utf-8-sig').splitlines()
        check(int(lines[-1].split()[4])==cost,'log terminal count')
        for n,line in enumerate(lines,1):
            m=pattern.match(line)
            if m:
                check(n<len(lines) and int(m[2])!=cost,'not an intermediate result')
                rows.append(dict(log=run.relative_to(project).as_posix(),line=n,iteration=m[1],
                       intermediate_lifts=m[2],terminal_lifts=cost,source_board=source.relative_to(project).as_posix(),
                       source_sha256=sha(source),terminal_board_sha256=sha(final),log_sha256=sha(run)))
    check(len(rows)==8,'set of recorded intermediate matches changed')
    data=io.StringIO()
    writer=csv.DictWriter(data,fieldnames=rows[0].keys(),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    target=HERE/'intermediate_counts.csv'
    if args.write:target.write_bytes(data.getvalue().encode('utf-8'))
    else:check(target.read_text(encoding='utf-8-sig')==data.getvalue(),'changed intermediate-count report')
    print(len(rows),'matches are intermediate results. Verified terminal counts are',
          sorted({r['terminal_lifts'] for r in rows}))

if __name__=='__main__':
    inspect()
