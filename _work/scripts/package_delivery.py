"""Build the two internal archives. Test every ZIP entry and a clean, offline unpack."""
from pathlib import Path
from urllib.parse import unquote
from zipfile import ZipFile, ZIP_DEFLATED
import csv,sys,os,hashlib,tempfile,subprocess,re,json,io
P=Path(__file__).resolve().parents[2]
W=P/'_work'
A=P/'05_Research_Audit'
unused={'项目扫描统计.json','项目完整文件索引.csv.gz','论文与组会材料索引.csv','重点资料索引.csv'}
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def audit(p):
    seen=0
    for md in [p/'README.md',*sorted(f for sub in p.glob('0[1-6]_*') for f in sub.rglob('*.md'))]:
        t=md.read_text('utf-8-sig')
        for link in re.findall(r'\]\(([^)]+)\)',t):
            if '://' in link or link.startswith('#'):continue
            root=(md.parent/unquote(link.split('#')[0])).resolve()
            assert root.is_relative_to(p.resolve()) and root.exists(),(md,link)
            seen+=1
    print('Documentation links resolved:',seen)
    r=rows(p/'05_Research_Audit/checks/document_structure.csv')
    assert len(r)==6 and sum(int(x['pages']) for x in r)==43
    for suf in ('docx','pdf'):
        paths={sha(t.read_bytes())for d in ('01_Manuscript','04_Supplementary','06_Review')for t in (p/d).glob('*.'+suf)}
        assert paths=={i[suf+'_sha256']for i in r}
    t=(p/'README.md').read_text('utf8')
    d={i['board']:i for i in rows(p/'04_Supplementary/Data/v3_summary.csv') if i['scope']=='fund'}
    for name in ('V','Z8204','O0','O1','O2'):
        s=d['variable_radius' if name=='V' else name]
        txt=next(line for line in t.splitlines() if line.startswith('| '+name+'，'))
        vals=[x.strip().replace(',','')for x in txt.split('|')[2:-1]]
        assert vals==[s['crossings'],s['lifts'],f"{float(s['total_m']):.2f}",f"{float(s['mean_db']):.6f}",f"{float(s['max_db']):.6f}"],(txt,vals)
    print('PASS six PDF/DOCX pairs, 43 pages and 25 overview values.')
    assert len(rows(p/'05_Research_Audit/实验数据来源核对表.csv'))==122
    assert len(rows(p/'05_Research_Audit/论文核心结论与证据对应表.csv'))==69
    assert len(rows(p/'03_References/检索记录.csv'))==130
    assert len(rows(p/'06_Review/Validation/validation_template.csv'))==52
    assert all(x['proposed_status']=='NOT_RUN' and not x['output_fund_db'] for x in rows(p/'06_Review/Validation/validation_template.csv'))
    assert 'Byte-identical regenerated figures by format' in (p/'05_Research_Audit/checks/portable_replay.log').read_text('utf-8-sig')
    for script in (f for sub in p.glob('0[1-6]_*') for f in sub.rglob('*.py')):
        compile(script.read_text('utf-8-sig'),script.name,'exec')
    print('PASS claim/source counts, no simulated outputs in planned observation fields, all Python parses.')
def zip_verified(target,entry):
    assert target.parent==P
    out=W/'temp'/(target.name+'.tmp')
    with ZipFile(out,'w',compression=ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
        for rel,p in entry.items():
            assert p.is_file() and p.resolve().is_relative_to(P) and not p.is_symlink()
            assert not Path(rel).is_absolute() and '..' not in Path(rel).parts and '_work/' not in rel
            z.write(p,rel)
    with ZipFile(out) as z:
        assert z.testzip() is None
        assert set(z.namelist())==set(entry) and len(z.infolist())==len(entry)
        for rel,p in entry.items():assert sha(z.read(rel))==sha(p.read_bytes()),rel
    out.replace(target)
    print('ZIP passed',target.name,len(entry),'entries',round(target.stat().st_size/1048576,2),'MiB',sha(target.read_bytes()))
def deliver(full):
    audit(P)
    kit=[P/'README.md']+sorted(f for d in P.glob('0[1-6]_*')for f in d.rglob('*') if f.is_file() and f.name not in unused and f.suffix not in ('.pyc','.tmp') and not f.name.startswith(('~$','.')) and '__pycache__' not in f.parts)
    assert not any(f.suffix.lower() in ['.exe','.dll','.msi','.html','.cmd','.sh'] for f in kit)
    assert len(kit)==len(set(kit))
    sums=P/'SHA256SUMS.csv'
    with sums.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(['relative_path','bytes','sha256'])
        for t in kit:w.writerow([t.relative_to(P).as_posix(),t.stat().st_size,sha(t.read_bytes())])
    pdfs={'01_导师讨论提纲.pdf':P/'06_Review/导师讨论提纲.pdf','02_English_draft.pdf':P/'01_Manuscript/OE_Internal_Research_Draft_EN.pdf','03_中文工作稿.pdf':P/'01_Manuscript/OE_Chinese_Research_Draft.pdf','04_Supplement_1.pdf':P/'04_Supplementary/Supplement_1.pdf'}
    small=P/'导师讨论包.zip'
    zip_verified(small,pdfs)
    archive=P/'OE_Research_Kit.zip'
    zip_verified(archive,{'OE_Paper/'+p.relative_to(P).as_posix():p for p in kit+[sums]})
    with tempfile.TemporaryDirectory(prefix='unpack_',dir=W/'temp') as td:
        loc=Path(td).resolve();assert loc.is_relative_to(W.resolve())
        with ZipFile(archive) as z:z.extractall(loc)
        root=loc/'OE_Paper'
        for r in rows(root/'SHA256SUMS.csv'):
            p=root/r['relative_path']
            assert p.stat().st_size==int(r['bytes']) and sha(p.read_bytes())==r['sha256']
        audit(root)
        env=dict(os.environ,PYTHONPATH='',PYTHONDONTWRITEBYTECODE='1',MPLCONFIGDIR=str(root/'_work/mpl'))
        cmd=[sys.executable,'-B','04_Supplementary/replay_bundle.py']
        if full:cmd+=['--full']
        run=subprocess.run(cmd,cwd=root,env=env,capture_output=True,encoding='utf8',errors='replace')
        print(run.stdout)
        if run.returncode:print(run.stderr);run.check_returncode()
    print('PASS clean unpack & digest checks, original sources excluded. Checked entries',len(kit))
if __name__=='__main__':deliver('--full' in sys.argv)

