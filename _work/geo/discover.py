import csv, re, gzip,zipfile
from pathlib import Path
from collections import Counter
path = Path('OE_Paper/_work/geo')
errors=[]
with gzip.open('OE_Paper/05_Research_Audit/项目完整文件索引.csv.gz','rt',encoding='utf-8-sig') as f:
    rows=list(csv.DictReader(f))
    files=[r['relative_path'] for r in rows if not re.search('node_modules|site-packages|/.git/',r['relative_path'],re.I)]
path.joinpath('all.txt').write_text('\n'.join(files),encoding='utf-8')
zip_pat=re.compile(r'(空板|blank[ _]?board|empty[ _]?board|ports?[ _]?only|from[ _]?scratch|from[ _]?ports?|1995次|2040次|先导实验|原始端口|空白板|五个种子|5[ +×]5组)', re.I)
all_hits=[]
for p in files:
    if zip_pat.search(p):all_hits.append((p,'path'))
    if p.endswith(('.docx','.pptx','.zip','.xlsx','.docm')):
        try:
            with zipfile.ZipFile('\\\\?\\'+str(Path.cwd().joinpath(p))) as z:
                for k in z.namelist():
                    if zip_pat.search(k):all_hits.append((p,k))
                    if k.startswith(('ppt/slides/slide','word/document.xml','ppt/notesSlides/notesSlide','xl/sharedStrings.xml')) and k.endswith('.xml'):
                        content=re.sub(r'<[^>]+>', '', z.read(k).decode('utf-8',errors='replace'))
                        match=zip_pat.search(content)
                        if match:
                            i=match.start();all_hits.append((p,k,content[max(0,i-25):i+45]))
        except Exception as err:
            errors.append((p,str(err)))
    if p.endswith(('.txt','.md','.json','.csv','.log','.py','.cpp','.ts','.yaml')) and not re.search('RSoft|tmp/|work/_backups|node_modules|/.git/',p,re.I):
        try:
            full=Path('\\\\?\\'+str(Path.cwd().joinpath(p)))
            if full.stat().st_size>3_000_000:continue
            content=full.read_text(encoding='utf-8',errors='ignore')
            match=zip_pat.search(content)
            if match:
                i=match.start();all_hits.append((p,content[max(0,i-25):i+45].strip()))
        except OSError as err:errors.append((p,str(err)))
path.joinpath('discoveries.txt').write_text('\n'.join(' | '.join(r).replace('\n',' ') for r in all_hits)+'\n\nErrors:\n'+'\n'.join(map(str,errors)),encoding='utf-8')
print(len(all_hits),len(errors))
print('\n'.join(' | '.join(r).replace('\n',' ') for r in all_hits if re.search('空板|先导实验|原始端口|1995次|2040次|五个种子|from[ _]?ports?|ports?[ _]?only', ' '.join(r), re.I))[:4500])
