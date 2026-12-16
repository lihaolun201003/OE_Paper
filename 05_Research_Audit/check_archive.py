"""Recheck the raw evidence tree in place, without editing the original files.
Run from the original project with its associated worktree and raw RSoft archives.
For a standalone check of the smaller extracts use ../04_Supplementary/replay_bundle.py.
"""
from pathlib import Path
from collections import Counter
import argparse,os,csv,sys,hashlib,datetime,gzip,functools
HERE=Path(__file__).resolve().parent
P=HERE.parent
S=P/'04_Supplementary'
G=S/'Geometry'
O=S/'Optics'
sys.path.insert(0,str(O))
import optical_sources as osrc

prefix=dict(V1=osrc.V1,V2=osrc.V2,V3=osrc.V3,EXP=osrc.EXT,RAW=osrc.RAW,SELF=O,OLD=osrc.OLD,
            PROJECT=osrc.PROJECT,ZERO=osrc.ZERO,SP3D=osrc.V3,SP3D_EX=osrc.EXT,
            OE_Paper=P)
prefix.update({'@here':G,'@spatial':osrc.MILP})
def expand(s):
    p=Path(s)
    if p.parts[0] in prefix:return prefix[p.parts[0]]/Path(*p.parts[1:])
    return osrc.PROJECT/p

@functools.lru_cache(None)
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):h.update(b)
    return h.hexdigest()

def examine(file,source,digest='sha256'):
    bad=[]
    with file.open(encoding='utf-8-sig',newline='') as f:
        rr=list(csv.DictReader(f))
        for r in rr:
            path=expand(r[source])
            if not path.is_file() or sha(path)!=r[digest]:bad.append(r[source])
    print(file.name,len(rr),'matched',len(rr)-len(bad),'differences',len(bad),flush=True)
    if bad:print('Check first unmatched items',bad[:3],flush=True)
    return len(bad)

def metadata():
    def manifest():
        with gzip.open(HERE/'项目完整文件索引.csv.gz','rt',encoding='utf-8-sig',newline='') as f:
            for r in csv.DictReader(f):yield r
    counts=Counter()
    base=Path("\\\\?\\"+str(osrc.PROJECT)) if os.name=='nt' else osrc.PROJECT
    target=base/P.name
    def scan(root):
        with os.scandir(root) as it:
            for ent in it:
                p=Path(ent.path)
                if p==target:continue
                st=ent.stat(follow_symlinks=False)
                if ent.is_symlink() or (getattr(st,"st_file_attributes",0)&1024):
                    yield p.relative_to(base).as_posix(),(st.st_size,"")
                    continue
                if ent.is_dir(follow_symlinks=False):
                    yield from scan(p)
                elif ent.is_file(follow_symlinks=False):
                    t=ent.stat(follow_symlinks=False)
                    yield p.relative_to(base).as_posix(),(t.st_size,datetime.datetime.fromtimestamp(t.st_mtime).isoformat(timespec='seconds'))
    current=dict(scan(base))
    for r in manifest():
        ref=r['relative_path']
        sig=current.pop(ref,None)
        if sig is None:counts['missing']+=1
        elif sig==(int(r['bytes']),r['modified_local']):counts['unchanged_size_and_timestamp']+=1
        else:
            counts["different"]+=1
            if counts["different"]<=3:print("Check",ref,sig)
    counts["additional_paths"]=len(current)
    if current:print("Additional examples",list(current)[:3])
    print('Indexed metadata only, independent of raw SHA-256 checks',dict(counts))
    return counts['missing']+counts['different']

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--inventory',action='store_true',help='Also check local office hashes and initial project metadata.')
    a=p.parse_args()
    bad=examine(HERE/'实验数据来源核对表.csv','source')
    bad+=examine(G/'source_manifest.csv','path')
    bad+=examine(S/'Matched_v2/matched_sources.csv','source')
    bad+=examine(O/'source_map.csv','original_file','original_sha256')
    for f in sorted((O/'data').glob('*_sources.csv')):bad+=examine(f,'source')
    if a.inventory:
        bad+=examine(HERE/'论文与组会材料索引.csv','relative_path')
        bad+=metadata()
    print('Unique hashed paths',sha.cache_info().misses,'total mismatches',bad)
    if bad:raise SystemExit(1)

