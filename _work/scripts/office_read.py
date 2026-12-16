from pathlib import Path
from zipfile import ZipFile
from lxml import etree as ET
import hashlib,csv,json,re,collections
P=Path(__file__).resolve().parents[2]
R=P.parent
A=P/'05_Research_Audit'
W=P/'_work'/ 'papers_local'
W.mkdir(exist_ok=True)
memo={};out=[]
for row in csv.DictReader((A/'重点资料索引.csv').open(encoding='utf-8-sig')):
    fn=row['relative_path']
    if row['extension'] not in ('.docx','.pptx') or Path(fn).name.startswith('~'):continue
    if not (fn.startswith(('01_汇报与展示/','毕业设计/论文/','汇报记录','参考文献.docx')) or re.search(r'1217.*pptx$|汇报.*pptx$|[毕论]业?论文.*docx$|RSoft.*REPORT.*docx$',fn,re.I)):continue
    src=R/fn
    try:
        sha=hashlib.sha256(src.read_bytes()).hexdigest()
        if sha not in memo:
            with ZipFile(src) as z:
                tags=['word/document.xml'] if row['extension']=='.docx' else sorted([s for s in z.namelist() if re.match(r'ppt/slides/slide\d+.xml$',s)],key=lambda s:int(re.search(r'(\d+)',s)[1]))
                bundle=[]
                for tag in tags:
                    e=ET.fromstring(z.read(tag))
                    t=[''.join(p.itertext()).strip() for p in e.xpath('//*[local-name()="p"]')]
                    bundle.append('\n'.join(x for x in t if x))
                txt='\n\n'.join('[%04d]\n%s'%(i+1,x) for i,x in enumerate(bundle))
                (W/(sha[:12]+'.txt')).write_text(txt,encoding='utf8')
                memo[sha]=(len(tags),len(txt),';'.join(k for k in ['12338','6803','3275','1283','1266','1296','1778','1618','8204','2040','1995','空板','组合圆弧','损耗感知','交叉角','仿真','基模'] if k in txt),txt.split('\n')[1][:90])
        out.append([fn,row['modified_local'],sha,*memo[sha]])
    except Exception as e:print(fn,str(e)[:100])
with (A/'论文与组会材料索引.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['relative_path','modified_local','sha256','slide_count_or_one_document','text_chars','matched_terms_not_evidence','opening']);w.writerows(out)
print(len(out),len(memo))
for r in out:
    if re.search(r'1217[^/]+pptx|/1217.pptx|/论文.*docx|汇报记录',r[0]) and len(r[0].split('/'))<6: print(r[0],r[2][:12],r[3],r[4],r[5][:60])

