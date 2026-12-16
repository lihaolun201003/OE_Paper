"""Final manuscript, table, figure, PDF, citation and source-style checks, read only."""
from pathlib import Path
import os,sys,io,csv,hashlib,re,json,zipfile,collections,urllib.parse
from lxml import etree as E
from PIL import Image,ImageChops
import pymupdf as fitz
P=Path(__file__).resolve().parents[2];W=P/'_work';A=P/'05_Research_Audit';R=P/'03_References'
M=P/'01_Manuscript';S=P/'04_Supplementary'
manifest={
  'en':(M/'OE_Internal_Research_Draft_EN',12,6,3,43,7,0),
  'zh':(M/'OE_Chinese_Research_Draft',12,6,3,43,7,0),
  'sup':(S/'Supplement_1',10,6,7,78,10,0),
  'wb':(M/'OE_Author_Workbook',6,0,4,0,0,21),
  'blank':(M/'OE_Author_Starter',2,0,0,0,0,25),
  'brief':(P/'06_Review/导师讨论提纲',1,0,1,0,0,0)}
headers=['edition','pages','vector_figures','word_tables','omml_count','display_equations','fillable_controls','bibliography_entries','body_rightmost_pt','body_bottom_pt','docx_sha256','pdf_sha256']
def sha(b):return hashlib.sha256(b).hexdigest()
def csvv(f):
 with f.open(encoding='utf-8-sig',newline='') as stream:return list(csv.DictReader(stream))
def seq(s):
 ids=[]
 for group in re.findall(r'\[([0-9]+(?:[,–-][0-9]+)*)\]',s):
    for term in group.split(','):
        tt=list(map(int,re.split(r'[–-]',term)))
        ids.extend(range(tt[0],tt[-1]+1))
 return list(dict.fromkeys(ids))
def clean(s):return ' '.join(s.split())
def save(f,vals,keys):
 with f.open('w',encoding='utf-8-sig',newline='') as h:
    d=csv.writer(h);d.writerow(keys);d.writerows(vals)
template=Path.home()/'Downloads/universal-template.docx'
assert sha(template.read_bytes())==sha((W/'template/universal-template.docx').read_bytes())=='311e46ff6938f522a6e120cb22d9ad84f73b05bda206bfae4e8478f49cfd972a'
tpl=zipfile.ZipFile(template)
seq_refs=csvv(R/'正文引用顺序.csv')
assert len(seq_refs)==25
entries=re.split(r'(?m)(?=^@)',(R/'cited_references.bib').read_text('utf8').strip())
assert len([e for e in entries if e.strip()])==25
for row,b in zip(seq_refs,[e for e in entries if e.strip()]):
 assert row['key']==b.split('{',1)[1].split(',',1)[0] and row['doi'].casefold() in b.casefold()
plots=csvv(P/'02_Figures/figure_preflight.csv')
brief={x['board']:x for x in csvv(S/'Data/v3_summary.csv') if x['scope']=='fund'}
lines=[];pp=[]
for code,(base,np,nf,nt,nm,nd,nc) in manifest.items():
 docx=base.with_suffix('.docx');pdf=base.with_suffix('.pdf')
 z=zipfile.ZipFile(docx)
 assert z.testzip() is None
 for name in ('word/styles.xml','word/numbering.xml','word/theme/theme1.xml','word/fontTable.xml','word/webSettings.xml'):
    assert tpl.read(name)==z.read(name)
 root=E.fromstring(z.read('word/document.xml'));ns=root.nsmap
 path=lambda node,lookup:node.xpath(lookup,namespaces=ns)
 def itemname(a):return '{'+ns['w']+'}'+a
 def st(p):return next(iter(path(p,'./w:pPr/w:pStyle/@w:val')),'')
 def txt(p):return ''.join(p.itertext())
 tr=E.fromstring(tpl.read('word/document.xml'))
 for k in ('pgSz','pgMar','cols','docGrid'):
    assert path(root,'//w:sectPr/w:'+k)[-1].attrib==path(tr,'//w:sectPr/w:'+k)[-1].attrib
 assert not path(root,'//w:del|//w:ins|//w:commentRangeStart|//w:altChunk|//w:object|//w:bookmarkStart')
 assert not any(x.startswith('customXml') or 'comments' in x for x in z.namelist())
 body=path(root,'//w:body')[0]
 words=txt(body)
 assert not any(a in words for a in ['Universal manuscript template','@optica.org','2,040','1,995','2040次','1995次','[TO DO]','[TBD]','MERGEFIELD','[REF]','[@'])
 if code in ('en','zh'):
    assert '0.14686' in words and '614' in words and '698' in words
    assert len(path(body,'./w:p[w:pPr/w:pStyle/@w:val="08SectionHeader10"]'))==5
    assert all(('[' in txt(node) and ']' in txt(node)) for node in list(body)[1:4])
 assert len(path(root,'//w:tbl'))==nt and len(path(root,'//m:oMath'))==nm
 assert len(path(root,'//wp:inline'))==nf and len(path(root,'//wp:docPr/@descr'))==nf
 assert len(path(root,'//w:sdt'))==len(set(path(root,'//w:sdtPr/w:tag/@w:val')))==len(path(root,'//w:showingPlcHdr'))==nc
 if nc:
    assert len(path(root,'//w:sdtPr/w:richText'))==nc
    assert not path(root,'//w:sdtPr/w:lock|//w:sdtPr/w:dataBinding')
 if nd:
    eqs=[p for p in body if st(p)=='13Equation'];assert len(eqs)==nd
    for i,p in enumerate(eqs,1):
        assert len(path(p,'.//m:oMath'))==1 and txt(p).endswith('('+('S' if code=='sup' else '')+str(i)+')')
 imgs=[i for i in z.namelist() if i.startswith('word/media')]
 assert len(imgs)==nf
 sect='S' if code=='sup' else ''
 fignum=tnum=0
 for k,e in enumerate(body):
    if e.tag==itemname('tbl'):
        tnum+=1
        assert st(body[k-1])=='14TableCaption', (code,k,st(body[k-1]))
        if code not in ('wb',):
            assert re.match(r'(?:表|Table)\s*'+sect+str(tnum)+r'(?:\s|\.)',txt(body[k-1]))
    if nf and st(e)=='11Figure':
        fignum+=1
        cap=body[k+1]
        assert st(cap).startswith('12FigureCaption') and re.match(r'(?:图|Fig\.)\s*'+sect+str(fignum)+r'(?:\s|\.)',txt(cap)), (code,k,txt(cap))
        assert 'OpenAI Codex' in txt(cap)
 assert (fignum,tnum)==(nf,nt)
 if nf:
    assert {sha(z.read(a)) for a in imgs}=={p['png_sha256'] for p in plots if p['figure'].startswith('FigS')==(code=='sup')}
 relmap={a.get('Id'):a.get('Target')for a in E.fromstring(z.read('word/_rels/document.xml.rels')) if a.get('TargetMode')=='External'}
 nref=0
 if code in ('en','zh'):
    seqps=[p for p in body if st(p)=='26References']
    links=[relmap[path(p,'.//w:hyperlink/@r:id')[0]] for p in seqps]
    assert links==[r['url'] for r in seq_refs]
    assert set(relmap.values())==set(links)|{'https://arxiv.org/abs/2604.12566','https://arxiv.org/abs/2612.19748'}
    assert [clean(''.join(path(p,'.//w:hyperlink[1]/w:r/w:t/text()'))) for p in seqps]==[clean(r['title'].rstrip('.')) for r in seq_refs]
    assert all(path(p,'./w:pPr/w:numPr/w:numId/@w:val')==['1']for p in seqps)
    nref=len(links)
    assert seq(' '.join(txt(p) for p in body if st(p)!='26References'))==list(range(1,26))
    if code=='en':
        abstract=txt(list(body)[4]).split(' ',1)[1]
        assert len(abstract.split())==98 and '[' not in abstract
        print('PASS | 98-word standalone abstract, first-use sequence and 25 title/DOI matches.')
 if code=='brief':
    tb=path(body,'./w:tbl')[0]
    for i,b in enumerate(['variable_radius','Z8204','O0','O1','O2'],1):
        rr=brief[b]
        cells=[txt(u)for u in path(tb,'./w:tr')[i].findall(itemname('tc'))]
        assert cells[1:]==[f"{int(rr['crossings']):,}",f"{int(rr['lifts']):,}",f"{float(rr['total_m']):.2f}",f"{float(rr['mean_db']):.6f}",f"{float(rr['max_db']):.6f}"]
        print('PASS | one-page brief',b)

 d=fitz.open(pdf);assert len(d)==np and not d.is_repaired
 root_render=W/'render'/base.name
 shots=sorted(root_render.glob('p-*.png'),key=lambda p:int(p.stem[2:]))
 assert len(shots)==np and (root_render/pdf.name).read_bytes()==pdf.read_bytes()
 if code in ('en','zh'):
    external=set(a.get('uri')for page in d for a in page.get_links())
    assert external==set(relmap.values()),external^set(relmap.values())
 uu=[];hh=[]
 if nf:
    output=fitz.open(root_render/'word_source.pdf')
    assert len(output)==np and output.get_toc()==d.get_toc()
    assert [p.read_contents() for p in d]==[p.read_contents()for p in output]
    assert sum(len(p.get_images())for p in output)==nf
    assert sum(len(p.get_images())for p in d)==0
 else:output=d
 for n,p in enumerate(d):
    assert p.rect==fitz.Rect(0,0,612,792)
    text=p.get_text()
    assert clean(text).count('Internal research draft — Not for submission')==1,code
    assert not any(x in text for x in ['\ufffd','Error!','错误!','错误！','☐'])
    footer=clean(p.get_text(clip=fitz.Rect(0,715,612,790)))
    assert footer.endswith(str(n+1)),(n,footer)
    hd=clean(p.get_text(clip=fitz.Rect(0,0,612,70)))
    assert hd=='Internal research draft — Not for submission',hd
    blocks=[b for b in output[n].get_text('blocks') if b[1]>=65 and b[3]<729]
    a0,a1=min(b[0]for b in blocks),min(b[1]for b in blocks)
    a2,a3=max(b[2]for b in blocks),max(b[3]for b in blocks)
    assert a0>111.9 and a1>85 and a2<508 and a3<706,(code,n,a0,a1,a2,a3)
    uu.append(a2);hh.append(a3)
    with Image.open(shots[n]) as img:
        assert img.size==(918,1188)
        box=ImageChops.invert(img.convert('L')).getbbox()
        assert box[0]>150 and box[2]<775 and box[1]>40 and box[3]<1158,box
    info=output[n].get_image_info()
    if info:
        assert len(info)==1
        assert len(p.get_text('words',clip=fitz.Rect(info[0]['bbox'])))>=8
    pp.append([code,n+1,*(round(v,2)for v in (a0,a1,a2,a3)),int(bool(info)),len(p.get_links()),'PASS'])
 print('PASS |',code,np,'pages',nf,'figures',nt,'tables',nm,'equations',nc,'controls',nref,'references',flush=True)
 lines.append([code,np,nf,nt,nm,nd,nc,nref,round(max(uu),2),round(max(hh),2),sha(docx.read_bytes()),sha(pdf.read_bytes())])
save(A/'checks/document_structure.csv',lines,headers)
save(A/'checks/page_preflight.csv',pp,['edition','page','body_x0_pt','body_y0_pt','body_x1_pt','body_y1_pt','vector_figure','hyperlink_areas','geometry_header_footer'])
print('PASS all',len(pp),'page snapshots. No change to template hash or five format definitions.')

