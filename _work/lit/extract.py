import pymupdf as fitz, re, json, sys
from pathlib import Path
L=Path(__file__).resolve().parent
docs=list(json.loads((L/'local.json').read_text('utf8')).values())
for i in sys.argv[1:]:
 p=Path(docs[int(i)]['file'][0]) if i.isdigit() else L/(i+'.pdf')
 if not p.exists():continue
 with fitz.open(p) as doc:
  text='\n'.join(f'\nPAGE {j+1}\n'+page.get_text() for j,page in enumerate(doc))
  (L/(i+'.txt')).write_text(text,encoding='utf-8')
  print(i,len(doc),' '.join(text.split())[:230],re.findall(r'10\.[\d]{4,6}/[\w\.\-\(\)]+',text)[:7])
