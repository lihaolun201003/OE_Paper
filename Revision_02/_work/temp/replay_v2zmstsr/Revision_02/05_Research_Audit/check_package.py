"""Read-only checks for a pristine copy. Python 3.10+, standard library.
Verifies internal consistency with the manifest, not cryptographic authorship.
"""
from pathlib import Path
import csv,hashlib,re,zipfile,gzip
from urllib.parse import unquote
if not __debug__:
    raise SystemExit('Run without -O or PYTHONOPTIMIZE.')
root=Path(__file__).resolve().parents[1]
audit=root/'05_Research_Audit'
def records(p):
    with p.open('r',encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    stored={}
    for line in (root/'SHA256SUMS.txt').read_text('utf-8-sig').splitlines():
        digest,name=line.split('  ',1)
        target=(root/name).resolve()
        assert target.is_relative_to(root) and target.is_file(),name
        assert name not in stored and sha(target)==digest,'Changed or repeated file: '+name
        stored[name]=digest
    print('SHA-256 verified:',len(stored),'files')
    links=0
    for k in stored:
        f=root/k
        if f.suffix=='.docx':
            with zipfile.ZipFile(f) as z:assert z.testzip() is None,k
        if f.suffix=='.gz':
            with gzip.open(f,'rb') as z:
                while z.read(1024*1024):pass
        if f.suffix!='.md':continue
        value=f.read_text('utf-8-sig')
        assert 'Internal research draft — Not for submission' in value,k
        assert value.count(chr(96))%2==0,k
        cols=None
        for line in value.splitlines():
            if not line.startswith('|'):cols=None
            else:
                if cols is None:cols=line.count('|')
                assert cols==line.count('|'),(k,line[:80])
        for link in re.findall(r'\]\(([^)]+)\)',value):
            if link.startswith(('https://','http://','#')):continue
            other=(f.parent/unquote(link.split('#')[0])).resolve()
            assert other.is_relative_to(root) and other.exists(),(k,link)
            if other.is_file():
                assert other.relative_to(root).as_posix() in stored or other.name=='SHA256SUMS.txt',(k,link)
            links+=1
    print('Internal links resolved:',links)
    traces=records(audit/'实验数据来源核对表.csv')
    ids={r['ID'] for r in traces}
    n=records(audit/'数字与文件对应表.csv')
    c=records(audit/'结论与证据对应表.csv')
    assert len(traces)==len(ids)==265 and len(n)==59 and len(c)==21
    assert all(re.fullmatch(r'[a-f0-9]{64}',r['sha256']) for r in traces)
    ni={r['编号']:r for r in n}
    assert set(ni)=={f'N{x:02d}' for x in range(1,60)}
    assert {t['编号'] for t in c}=={f'C{x:02d}' for x in range(1,22)}
    for r in n:
        assert set(r['原始 ID'].split())<=ids
        for f in r['随稿证据'].split():assert f in stored,f
    for r in c:
        linked=set(r['数字编号'].split())
        assert linked<=set(ni)
        assert set(r['原始 ID'].split())=={i for k in linked for i in ni[k]['原始 ID'].split()}
    print('Verified 21 claims, 59 numerical exhibits and 265 source identifiers.')
    for d in records(audit/'checks/document_structure.csv'):
        for ext in ('pdf','docx'):
            assert sum(f.endswith('.'+ext) and h==d[ext+'_sha256'] for f,h in stored.items())==1,d['edition']
    for r in records(root/'02_Figures/figure_preflight.csv'):
        for ext in ('png','pdf','svg'):
            key='02_Figures/'+ext.upper()+'/'+r['title']+'.'+ext
            assert stored[key]==r[ext+'_sha256'],key
    print('PASS. Document, figure and audit records match the package.')
if __name__=='__main__':main()
