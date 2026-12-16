from pathlib import Path
import csv,fitz,hashlib,json,os,re
L=Path(__file__).resolve().parent
roots=list(csv.DictReader(open('OE_Paper/05_Research_Audit/重点资料索引.csv',encoding='utf-8-sig')))
docs={}
for record in roots:
 p=Path(record['relative_path'])
 if p.suffix.lower()!='.pdf': continue
 try:
  sha=hashlib.sha256(p.read_bytes()).hexdigest()
  if sha in docs: docs[sha]['file'].append(p.as_posix());continue
  with fitz.open(p) as d:
   first='\n'.join(pg.get_text() for pg in list(d)[:1])
   docs[sha]=dict(file=[p.as_posix()],n=len(d),meta=d.metadata,head=first)
 except Exception as e: print(str(e)[:100])
(L/'local.json').write_text(json.dumps(docs,indent=2,ensure_ascii=False),encoding='utf-8')
with (L/'index.txt').open('w',encoding='utf-8') as o:
 for i,(hash,r) in enumerate(docs.items()):
  if r['n']>=2:print(i,r['n'],r['file'][0],' '.join(r['head'].split())[:115],file=o)
print(len(docs))
