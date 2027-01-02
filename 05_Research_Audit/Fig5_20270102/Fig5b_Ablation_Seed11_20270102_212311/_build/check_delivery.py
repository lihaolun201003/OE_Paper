"""Integrity check for the completed seed 11 delivery. No solver invocations."""
import ast,csv,re,sys,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'02_SourceCode'))
from experiment import *
f=check()
R=BASE/'10_Reports';D=BASE/'09_Origin_Data'
def data(n):
    with (D/(n+'.csv')).open(encoding='utf-8-sig',newline='') as fp:return list(csv.DictReader(fp))
assert len(f['files'])==28 and f['seed']==11 and f['limit_s']==3600 and f['rounds']==760
qa=read(R/'fairness.json');src=read(R/'source_audit.json')
assert qa['pass_all'] and all(qa['comparisons'].values()) and all(all(x.values())for x in qa['groups'].values())
assert qa['locked_sha256']==sha(CFG/'locked.json')
assert all(b['code_equal']for b in src['original_blocks'].values())
assert src['derived_sha256']==sha(CODE/'weave.cpp') and src['source_sha256']==sha(CODE/'original_A'/'weave.cpp')
for py in list(CODE.rglob('*.py'))+list((BASE/'_build').glob('*.py')):ast.parse(py.read_text(encoding='utf-8-sig'))
counts={'Fig5b':4,'Module_Switches':4,'Validation_Summary':12,'Channel_Status':4096,'Missing_Channels':1935,'Convergence_History':3052,'Structure_Counts':16,'Stage_Times':4,'Time_Checkpoints':16,'Saved_States':8,'B4_Residual_Pairs':100,'A_B4_Input_Comparison':1024,'A_B_Conflict_Trace':761,'B3_B4_Choices':1024}
for name,n in counts.items():assert len(data(name))==n,(name,n)
for p in D.glob('*.json'):
    if p.with_suffix('.csv').exists() and type(read(p))==list:assert len(data(p.stem))==len(read(p))
assert [t['group']for t in data('Fig5b')]==[p[0]for p in G]
for g,m,lay,geo,dirname in G:
    b=BASE/dirname
    cases=[i for i in data('Validation_Summary')if i['group']==g]
    assert [i['stage'] for i in cases]==['best_diagnostic','terminal_all','final']
    for item in cases:
        name=item['stage']
        assert sha(b/name/'routes.json')==item['geometry_sha256']
        assert item['board_pass']=='False' and (item['geometry_valid']=='True')==(name=='final')
    assert sha(b/'catalogue/paths.in')==read(b/'catalogue/summary.json')['paths_sha']
    assert len((b/'native/final.moves').read_text().splitlines())==1024
    assert read(b/'timing.json')['stop']=='round_limit' and read(b/'failure_record.json')['board_pass']==False
    assert not (b/'native/first_full.moves').exists()
x,=list((BASE/'outputs').glob('*/Fig5b.xlsx'))
with zipfile.ZipFile(x) as wb:
    assert wb.testzip() is None
    sheets=ET.fromstring(wb.read('xl/workbook.xml')).findall('.//{*}sheet')
    assert len(sheets)==6
    print('Excel:',[t.get('name')for t in sheets])
assert sha(BASE/'中文实验总结.md')==sha(R/'中文实验总结.md')
for link in re.findall(r'\]\((.*?)\)',(BASE/'README.md').read_text(encoding='utf8')):
    assert (BASE/link).exists(),link
print('Verified:',len(f['files']),'locked files,',len(counts),'tables with reference counts,',len(qa['comparisons']),'paired controls')
manifest=BASE/'SHA256SUMS.txt';files=[]
for current,dirs,names in os.walk(BASE):
    at=Path(current)
    dirs[:]=[d for d in dirs if d not in ['__pycache__','node_modules'] and (at!=BASE/'_build' or d=='workbook')]
    for name in names:
        p=at/name
        if p==manifest or name.endswith(('.pdb','.lib','.inspect.ndjson','.pyc')):continue
        if p.is_relative_to(BASE/'_build') and p.suffix not in ['.py','.ps1','.log','.mjs']:continue
        files.append(p)
lines=[sha(p)+'  '+rel(p) for p in sorted(files)]
manifest.write_text('\n'.join(lines)+'\n',encoding='utf8')
for line in manifest.read_text(encoding='utf8').splitlines():
    h,path=line.split('  ',1);assert sha(BASE/path)==h,path
print('SHA-256 verified:',len(files),'files,',sum(p.stat().st_size for p in files),'bytes')
print('PASS',sha(manifest))

