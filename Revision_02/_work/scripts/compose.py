"""Build editable drafts from the user's exact template copy. No external services."""
from pathlib import Path
import os,sys,re,csv,math,json,copy,hashlib,datetime,zipfile,io
from lxml import etree as ET
from docx import Document
from docx.shared import Pt,RGBColor,Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH as Align, WD_TAB_ALIGNMENT as Tab
from docx.enum.table import WD_TABLE_ALIGNMENT as TA,WD_CELL_VERTICAL_ALIGNMENT as Vertical
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE as RT
import manuscript as ms
P=ms.P;W=P/'_work';F=ms.F;TEMP=W/'template/universal-template.docx'
sys.path.insert(0,str(P.parent/'_work/packages'))
import latex2mathml.converter as tex
XSL=ET.XSLT(ET.parse(os.environ.get('WORD_MML_XSL',r'C:\Program Files\Microsoft Office\root\Office16\MML2OMML.XSL')))
SHA=lambda v:hashlib.sha256(v).hexdigest()
assert SHA(TEMP.read_bytes())=='311e46ff6938f522a6e120cb22d9ad84f73b05bda206bfae4e8478f49cfd972a'
refdata={r['id']:r for r in json.loads((P/'03_References/verified_references.json').read_text('utf-8-sig'))}
WIDTH=377.30
TNR='Times New Roman';UE='Arial';MATH='Cambria Math';CN='宋体';CH='微软雅黑'
DEEP='1A4057';GREY='465D69';TEAL='00695F';BLUE='1E5485';HOT='943634'
cnre=re.compile(r'[\u3400-\u9fff\u3000-\u303F，。；（）【】、？：！「」]')
def el(name,**args):
    n=OxmlElement(name)
    for k,v in args.items():
        key=k if ':' in k else 'w:'+k
        n.set(qn(key),str(v))
    return n
def opt(obj,name,**attrs):
    node=obj.find(qn(name))
    if node is None:
        node=el(name);obj.append(node)
    for k,v in attrs.items():node.set(qn(k if ':' in k else 'w:'+k),str(v))
    return node
def paint(r,size=None,bold=None,italic=None,color=None,font=None,cnfont=None):
    if size is not None:r.font.size=Pt(size)
    if bold is not None:r.bold=bold
    if italic is not None:r.italic=italic
    if color:r.font.color.rgb=RGBColor.from_string(color)
    if font:r.font.name=font
    if cnfont or cnre.search(r.text or ''):
        rp=r._r.get_or_add_rPr()
        fe=rp.rFonts
        if fe is None:fe=rp.get_or_add_rFonts()
        fe.set(qn('w:eastAsia'),cnfont or CN)
        opt(rp,'w:lang',eastAsia='zh-CN',val='en-US')
    return r
def put(p,text,**kw):return paint(p.add_run(str(text)),**kw)
def field(p,code):
    a=p.add_run()
    a._r.append(el('w:fldChar',fldCharType='begin'))
    c=el('w:instrText');c.set(qn('xml:space'),'preserve');c.text=' '+code+' ';a._r.append(c)
    a._r.append(el('w:fldChar',fldCharType='separate'))
    put(p,'1',size=8.5,color=GREY,font=UE)
    p.add_run()._r.append(el('w:fldChar',fldCharType='end'))
def hlink(p,s,url,ink='000000',size=8):
    r=put(p,s,color=ink,size=size,font=TNR)
    node=OxmlElement('w:hyperlink')
    node.set(qn('r:id'),p.part.relate_to(url,RT.HYPERLINK,is_external=True))
    node.set(qn('w:tooltip'),url)
    node.append(r._r)
    p._p.append(node)
def zero(p):
    a=p.paragraph_format;a.left_indent=Pt(0);a.first_line_indent=Pt(0);a.right_indent=Pt(0)
    return p
def fmt(p,pre=None,post=None,keep=None,together=None,ls=None,align=None):
    f=p.paragraph_format
    if pre is not None:f.space_before=Pt(pre)
    if post is not None:f.space_after=Pt(post)
    if keep is not None:f.keep_with_next=keep
    if together is not None:f.keep_together=together
    if ls is not None:f.line_spacing=ls
    if align is not None:p.alignment=align
    f.widow_control=True
    return p
def outline(p,n):opt(p._p.get_or_add_pPr(),'w:outlineLvl',val=n)
def num(p,n):
    prop=p._p.get_or_add_pPr().get_or_add_numPr()
    prop.get_or_add_ilvl().val=0;prop.get_or_add_numId().val=n
def horizontal(p,side='bottom',color='A2B4BD',size=4,space=3):
    prop=p._p.get_or_add_pPr()
    bd=prop.find(qn('w:pBdr'))
    if bd is None:
        bd=el('w:pBdr');prop.insert_element_before(bd,'w:shd','w:tabs','w:spacing','w:ind','w:jc')
    opt(bd,'w:'+side,val='single',sz=size,space=space,color=color)
def omml(p,s,display=False,sz=10):
    # Keep operator separation when using Word's native converter.
    m=tex.convert(s,display='block' if display else 'inline')
    mml=ET.fromstring(m.encode())
    ns='{http://www.w3.org/1998/Math/MathML}'
    for n in mml.iter(ns+'mspace'):
        n.tag=ns+'mtext';w=n.attrib.get('width','');n.attrib.clear()
        n.text=('\u2003' if w in ['1em','1.0em'] else '\u2003\u2003' if w=='2em' else '\u2009' if 'negative' not in w else '')
    root=XSL(mml).getroot()
    node=root if ET.QName(root).localname=='oMath' else root.find(qn('m:oMath'))
    assert node is not None
    for pr in node.iter(qn('m:naryPr')):
        pr.find(qn('m:limLoc')).set(qn('m:val'),'subSup')
        pr.find(qn('m:grow')).set(qn('m:val'),'0')
        ct=el('m:ctrlPr');cs=el('w:rPr');ct.append(cs)
        opt(cs,'w:rFonts',ascii=MATH,hAnsi=MATH);opt(cs,'w:sz',val=round(sz*2))
        pr.append(ct)
    for mr in node.iter(qn('m:r')):
        rp=mr.find(qn('w:rPr'))
        if rp is None:
            rp=el('w:rPr')
            mr.insert_element_before(rp,'m:t') if hasattr(mr,'insert_element_before') else mr.insert(1 if mr.find(qn('m:rPr')) is not None else 0,rp)
        opt(rp,'w:rFonts',ascii=MATH,hAnsi=MATH,eastAsia=MATH)
        opt(rp,'w:sz',val=round(sz*2))
        opt(rp,'w:szCs',val=round(sz*2))
        text=mr.find(qn('m:t'))
        if text is None:continue
        if text.text=='min':
            q=mr.find(qn('m:rPr'))
            if q is None:q=el('m:rPr');mr.insert(0,q)
            opt(q,'m:sty',**{'m:val':'p'})
        if text.text and text.text.strip()!=text.text:text.set(qn('xml:space'),'preserve')
    p._p.append(node)
    return node
def add_eq(doc,s,n,sz=10.5):
    p=doc.add_paragraph(style='13. Equation')
    zero(p);fmt(p,pre=4,post=4,together=True,ls=1.,align=Align.LEFT)
    tabs=p.paragraph_format.tab_stops
    tabs.add_tab_stop(Pt(216),Tab.CLEAR);tabs.add_tab_stop(Pt(378),Tab.CLEAR)
    tabs.add_tab_stop(Pt((WIDTH-2)/2),Tab.CENTER)
    tabs.add_tab_stop(Pt(WIDTH-1),Tab.RIGHT)
    p.add_run('\t')
    omml(p,s,True,sz)
    put(p,'\t('+str(n)+')',font=TNR,size=10)
    return p
def add_textbox_free_header(d,short):
    sec=d.sections[0]
    sec.different_first_page_header_footer=False
    p=sec.header.paragraphs[0];p.style='Normal'
    zero(p);fmt(p,0,0,ls=1.0,align=Align.CENTER)
    put(p,ms.status,font=UE,size=8.7,color=HOT,bold=True)
    q=sec.footer.paragraphs[0];q.style='Normal';zero(q)
    fmt(q,0,0,ls=1.,align=Align.LEFT)
    put(q,short,font=UE,cnfont=CH,size=8,color=GREY)
    q.paragraph_format.tab_stops.add_tab_stop(Pt(WIDTH-1),Tab.RIGHT)
    q.add_run('\t');field(q,'PAGE')
def base(title,short):
    d=Document(TEMP)
    # Remove every template example, link, image, sample-specific XML part and custom metadata.
    body=d._element.body
    for child in list(body):
        if child.tag!=qn('w:sectPr'):body.remove(child)
    for rid,r in list(d.part.rels.items()):
        if r.is_external or r.reltype.rsplit('/',1)[-1] in ['image','customXml']:
            del d.part.rels[rid]
    for rid,r in list(d.part.package.rels.items()):
        if r.reltype.rsplit('/',1)[-1] in ['custom-properties','thumbnail']:del d.part.package.rels[rid]
    cp=d.core_properties;cp.title=title;cp.subject=ms.status
    cp.author='';cp.last_modified_by='';cp.comments='';cp.category='Internal research';cp.keywords='glass waveguides, numerical routing'
    cp.identifier='';cp.language='';cp.revision=2
    cp.created=cp.modified=datetime.datetime(2026,12,16,0,0,0,tzinfo=datetime.timezone.utc)
    settings=d.settings.element
    for node in list(settings):
        if ET.QName(node).localname in ['attachedTemplate','mailMerge','trackRevisions','documentProtection','removePersonalInformation','printerSettings','doNotAutoCompressPictures','rsids','revisionView']:settings.remove(node)
    s=el('w:doNotAutoCompressPictures');settings.insert_element_before(s,'w:compat','w:rsids','m:mathPr','w:themeFontLang')
    for k in settings.iter():
        if ET.QName(k).localname=='defaultImageDpi':k.set(qn('w14:val'),'600')
    add_textbox_free_header(d,short)
    return d
def finish(d,dst):
    buf=io.BytesIO();d.save(buf)
    retain={'word/styles.xml','word/numbering.xml','word/theme/theme1.xml','word/fontTable.xml','word/webSettings.xml'}
    dst.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(TEMP) as z,zipfile.ZipFile(io.BytesIO(buf.getvalue())) as inp,zipfile.ZipFile(dst,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as out:
        for k in inp.namelist():
            if k in retain:v=z.read(k)
            elif k=='docProps/app.xml':
                v=b'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"><Application>Microsoft Office Word</Application><Company></Company></Properties>'
            else:v=inp.read(k)
            out.writestr(k,v)
    with zipfile.ZipFile(dst) as z,zipfile.ZipFile(TEMP) as tpl:
        assert z.testzip() is None and not any(k.startswith('customXml') for k in z.namelist())
        assert all(tpl.read(k)==z.read(k) for k in retain)
        assert 'Universal manuscript template' not in z.read('word/document.xml').decode()
    d2=Document(dst)
    print(dst.name,'|',len(d2.paragraphs),'paragraphs,',len(d2.inline_shapes),'images,',len(d2.tables),'tables |',dst.stat().st_size,'bytes')


def refs_from(blks):
    ref=[]
    for b in blks:
        en=re.findall(r'\[@([^\]]+)\]',b['en']);zh=re.findall(r'\[@([^\]]+)\]',b['zh'])
        assert en==zh,(en,zh)
        for z in en:
            for key in z.split(','):
                assert key in refdata,key
                if key not in ref:ref.append(key)
    return ref
keys=refs_from(ms.body)
def cite(chunk,seq=keys):
    ids=sorted(set(seq.index(s)+1 for s in chunk[2:-1].split(',')))
    parts=[]
    while ids:
        p=q=ids.pop(0)
        while ids and ids[0]==q+1:q=ids.pop(0)
        parts.append(str(p) if p==q else str(p)+'–'+str(q) if q-p>1 else str(p)+','+str(q))
    return '['+','.join(parts)+']'
def rich(p,string,zh=False,seq=keys,size=None):
    for t in re.split(r'(\$[^$]+\$|\[@[^\]]+\])',string):
        if not t:continue
        if t.startswith('$'):omml(p,t[1:-1],False,size or 10);continue
        if t.startswith('[@'):t=cite(t,seq)
        # Keep unit symbols with their values where possible.
        t=re.sub(r'(?<=\d) (?=(?:µm|mm|cm|nm|dB|mdB|m|GHz|s)\b)','\u00a0',t)
        put(p,t,cnfont=CN if zh else None,size=size)
def pic(d,b,lang,scale=1):
    zh=lang=='zh';tag=b['id'][1:]
    fname,=list((F/'PNG').glob('Fig'+tag+'_*.png'))
    p=d.add_paragraph(style='11. Figure')
    fmt(p,8,0,True,True,1.,Align.CENTER);zero(p)
    r=p.add_run();r.font.size=Pt(7)
    pic=r.add_picture(str(fname),width=Pt(376*scale))
    pic._inline.docPr.set('descr',b['extra']);pic._inline.docPr.set('title',f'Figure {tag}')
    p=d.add_paragraph(style='12. Figure Caption Long')
    fmt(p,5,6,False,True,1. if not zh else 1.1)
    put(p,('图 '+tag+'　' if zh else 'Fig. '+tag+'. '),cnfont=CN if zh else None)
    rich(p,b[lang],zh,size=8)
    put(p,' 绘图代码由 OpenAI Codex 辅助编写。' if zh else ' OpenAI Codex assisted with plotting code.',cnfont=CN if zh else None)
    return p
def note(d,t,zh=False):
    p=d.add_paragraph(style='16. Table Footnote')
    zero(p);fmt(p,3,5,False,True,1.04 if zh else 1.)
    rich(p,t,zh,size=8);return p
def gridrules(t,top=True):
    pr=t._tbl.tblPr
    opt(pr,'w:tblW',w=round(WIDTH*20),type='dxa')
    bd=opt(pr,'w:tblBorders')
    for side in ['top','left','bottom','right','insideH','insideV']:
        if side in ['top','bottom'] and top:opt(bd,'w:'+side,val='single',sz=6,space=0,color='202020')
        else:opt(bd,'w:'+side,val='nil')
    mar=opt(pr,'w:tblCellMar')
    for key,val in [('top',20),('left',38),('bottom',20),('right',38)]:opt(mar,'w:'+key,w=val,type='dxa')
    # Position before tblLayout and tblLook to respect the native schema.
    for item,before in [(bd,('w:shd','w:tblLayout','w:tblCellMar','w:tblLook')),(mar,('w:tblLook',))]:
        pr.remove(item);pr.insert_element_before(item,*before)
def native_table(d,rset,widths,align,zh=False,carry=True,first_header=True,pad=1.0):
    table=d.add_table(rows=len(rset),cols=len(widths))
    table.alignment=TA.CENTER;table.autofit=False;gridrules(table)
    ww=[Pt(WIDTH*v/sum(widths)) for v in widths]
    for col,w in zip(table.columns,ww):col.width=w
    for i,(row,line) in enumerate(zip(table.rows,rset)):
        head=first_header and i==0
        pr=row._tr.get_or_add_trPr()
        opt(pr,'w:cantSplit')
        if head:opt(pr,'w:tblHeader')
        for k,(c,txt,w,al) in enumerate(zip(row.cells,line,ww,align)):
            c.width=w
            c.vertical_alignment=Vertical.CENTER
            p=c.paragraphs[0];p.style='15. Table Body';zero(p)
            fmt(p,0,pad,carry and (i<len(rset)-1 or carry=='all'),True,1.,{'l':Align.LEFT,'r':Align.RIGHT,'c':Align.CENTER}[al])
            put(p,str(txt),bold=head,cnfont=CN if zh else None)
            if head:
                cell=c._tc.get_or_add_tcPr()
                b=el('w:tcBorders');opt(b,'w:bottom',val='single',sz=4,color='202020')
                cell.insert_element_before(b,'w:shd','w:tcMar','w:vAlign')
    return table
def addtab(d,b,lang):
    zh=lang=='zh';v=b['extra'];num=b['id'][1:]
    p=d.add_paragraph(style='14. Table Caption')
    zero(p);fmt(p,8,5,True,True,1.,Align.CENTER)
    put(p,('表 '+num+'　' if zh else 'Table '+num+'. ')+b[lang],cnfont=CN if zh else None)
    n=v['notes'][int(zh)]
    native_table(d,[v[lang]]+(v.get('zhrows',v['rows']) if zh else v['rows']),v['widths'],v['align'],zh,'all' if n else True,pad=1.0)
    if n:note(d,n,zh)
venues={'Optics Express':'Opt. Express','Journal of Lightwave Technology':'J. Lightwave Technol.',
'Applied Optics':'Appl. Opt.','Advanced Photonics Research':'Adv. Photonics Res.',
'IEEE Transactions on Components, Packaging and Manufacturing Technology':'IEEE Trans. Compon. Packag. Manuf. Technol.',
'IEEE Transactions on Computer-Aided Design of Integrated Circuits and Systems':'IEEE Trans. Comput.-Aided Des. Integr. Circuits Syst.',
'IEEE Transactions on Microwave Theory and Techniques':'IEEE Trans. Microw. Theory Tech.',
'Optics Letters':'Opt. Lett.','Nature Methods':'Nat. Methods','Mathematical Programming Computation':'Math. Program. Comput.',
'The American Mathematical Monthly':'Am. Math. Mon.','Advanced Optical Materials':'Adv. Opt. Mater.',
'Microsystems & Nanoengineering':'Microsyst. Nanoeng.','Science':'Science','IEICE Transactions on Electronics':'IEICE Trans. Electron.'}
def namer(v):
    if 'name' in v:return v['name']
    if v.get('given')=='S. J. Ben' and v['family']=='Yoo':return 'S. J. Ben Yoo'
    def initial(word):
        return '-'.join(p[0].upper()+'.' for p in word.split('-') if p)
    return ' '.join(initial(s) for s in v['given'].split() if s)+' '+v['family']+(', '+v['suffix'] if v.get('suffix') else '')
def refentry(d,t):
    p=d.add_paragraph(style='26. References')
    fmt(p,0,0,False,True,1.,Align.LEFT);num(p,1)
    names=[namer(v) for v in t['author_parts'][:3]]
    if len(t['authors'])>3:
        put(p,', '.join(names)+', ');put(p,'et al.',italic=True);put(p,', ')
    elif len(names)==1:put(p,names[0]+', ')
    elif len(names)==2:put(p,names[0]+' and '+names[1]+', ')
    else:put(p,', '.join(names[:2])+', and '+names[2]+', ')
    put(p,'“')
    hlink(p,t['title'].rstrip('.'),t['url'])
    put(p,',” ')
    year=t['year'];pages=t['pages'].replace('-','–')
    if t['kind']=='inproceedings':
        venue={'Huang2020':'Opto-Electronics and Communications Conference (OECC)','Ling2021':'Optical Fiber Communication Conference (OFC)','Castro2025':'Optical Fiber Communication Conference (OFC)','Condrat2012':'IEEE 55th International Midwest Symposium on Circuits and Systems (MWSCAS)'}.get(t['id'],t['venue'])
        put(p,'in ');put(p,venue,italic=True)
        pp='paper ' if 'Th' in pages or 'W' in pages else 'pp. '
        pub='Optica Publishing Group' if t['id'] in ['Ling2021','Castro2025'] else 'IEEE'
        put(p,f' ({pub}, {year}), {pp}{pages}.')
    elif t['kind']=='preprint':
        put(p,'arXiv:');hlink(p,t['eprint'],'https://arxiv.org/abs/'+t['eprint'])
        put(p,f' (preprint, {year}).')
    else:
        put(p,venues[t['venue']]+' ');put(p,t['volume'],bold=True)
        put(p,('('+t['issue']+')' if t['issue'] else '')+f', {pages} ({year}).')
    return p
def bibliography(d,zh,items=keys):
    p=d.add_paragraph(style='25. Reference Section Header')
    fmt(p,6,5,True,True);outline(p,0)
    put(p,'参考文献' if zh else 'References',cnfont=CH if zh else None)
    for k in items:refentry(d,refdata[k])
def refindex():
    with (P/'03_References/正文引用顺序.csv').open('w',encoding='utf-8-sig',newline='') as f:
        wt=csv.writer(f);wt.writerow(['number','key','title','doi','url','blocks'])
        for i,k in enumerate(keys):
            v=refdata[k];wt.writerow([i+1,k,v['title'],v['doi'],v['url'],','.join(b['id'] for b in ms.body if any(k in s.split(',') for s in re.findall(r'\[@([^\]]+)\]',b['en'])))])
def cons(p,front=False):
    fmt(p,keep=True,together=True)
    if front:p.paragraph_format.page_break_before=True
def heading(d,t,zh=False,level=1,auto=True,front=False):
    p=d.add_paragraph(style='08. Section Header '+str(level))
    if level==1:
        if auto:num(p,5)
        else:zero(p);num(p,0)
    outline(p,level-1)
    cons(p,front)
    put(p,t,cnfont=CH if zh else None,italic=False if zh and level==2 else None,bold=True if zh and level==2 else None)
    return p
def basetext(d,txt,first=False,zh=False,seq=keys):
    p=d.add_paragraph(style='09. Body First Paragraph' if first else '10. Body Subsequent Paragraph')
    fmt(p,ls=1.065 if zh else 1.)
    if zh:
        prop=p._p.get_or_add_pPr()
        opt(prop,'w:autoSpaceDE',val='0');opt(prop,'w:autoSpaceDN',val='0')
        if not first:p.paragraph_format.first_line_indent=Pt(20)
    rich(p,txt,zh,seq)
    return p
def endpara(d,b,lang):
    styles={'BF':'20. Funding Section Header','BA':'21. Acknowledgments Section Header','BD':'22. Disclosures Section Header',
            'BX':'23. Data Availability Section Header','BS':'24. Supplemental Document Section','BI':'16. Table Footnote'}
    p=d.add_paragraph(style=styles[b['id']]);zero(p);num(p,0)
    zh=lang=='zh'
    fmt(p,5 if b['id']!='BI' else 7,0,False,True,1.06 if zh else 1.,Align.LEFT)
    head,value=b[lang].split('|')
    put(p,head+('' if zh else ' '),font=UE,size=8,bold=True,cnfont=CH if zh else None)
    put(p,value,font=TNR,size=8,bold=False,cnfont=CN if zh else None)
    return p


def titleblock(d,lang):
    zh=lang=='zh'
    parts=[('01. Title',ms.title[int(zh)]),
           ('02. Author - OE','[作者姓名与顺序待确认]' if zh else '[Author names and order to confirm]'),
           ('03. Author Affiliation','[学院、单位、城市、邮编及国家待确认]' if zh else '[Department, institution, city, postal code and country to confirm]'),
           ('04. Email','[通讯作者及电子邮箱待确认]' if zh else '[Corresponding author and email to confirm]')]
    for i,(st,t) in enumerate(parts):
        if zh and i==0:t=t.replace('互连的损耗','互连的\n损耗')
        p=d.add_paragraph(style=st);cons(p)
        put(p,t,cnfont=(CH if i<=1 else CN) if zh else None)
    a=d.add_paragraph(style='06. Abstract Body')
    fmt(a,together=True,ls=1.10 if zh else 1.)
    put(a,'摘要　' if zh else 'Abstract. ',bold=True,cnfont=CH if zh else None,font=UE,size=9)
    rich(a,ms.abstract[int(zh)],zh)
def emit_blocks(d,blocks,lang='en',scales=None,fronts=None,seq=keys):
    zh=lang=='zh';first=True;scales=scales or {};fronts=fronts or set()
    for i,b in enumerate(blocks):
        t=b[lang];kind=b['kind'];name=b['id']
        after=blocks[i+1]['kind'] if i+1<len(blocks) else ''
        if kind in ['head','sub','shead']:
            p=heading(d,t,zh,level=2 if kind=='sub' else 1,auto=kind!='shead');first=True
        elif kind=='eq':
            p=add_eq(d,t,name,sz=10 if name in ['4','6'] else 10.5);first=False
        elif kind=='text':
            p=basetext(d,t,first,zh,seq)
            if after=='eq':p.paragraph_format.keep_with_next=True
            first=False
        elif kind=='fig':
            p=pic(d,b,lang,scales.get(name,1.));first=False
            if name in fronts:p=d.paragraphs[-2]
        elif kind=='table':addtab(d,b,lang);first=False;continue
        elif kind=='end':p=endpara(d,b,lang)
        else:raise ValueError(kind)
        if name in fronts:p.paragraph_format.page_break_before=True
def generate(lang):
    zh=lang=='zh'
    d=base(ms.title[int(zh)],'三维玻璃光波导布线　　研究稿第二版' if zh else 'Three-dimensional waveguide routing     ·     Revision 2')
    titleblock(d,lang)
    blocks=list(ms.body)
    f=next(b for b in blocks if b['id']=='F2');blocks.remove(f)
    blocks.insert(next(i for i,b in enumerate(blocks) if b['id']=='M2'),f)
    blocks=[dict(b)for b in blocks]
    for b in blocks:
        if b['kind']=='sub':
            no={'M':'3','O':'4','R':'5'}[b['id'][0]]+'.'+b['id'][1]
            b[lang]=no+'  '+b[lang]
    fronts={'P','M','F2','M3','O2','F3','R3','R33'}
    emit_blocks(d,blocks,lang,fronts=fronts)
    bibliography(d,zh)
    d.paragraphs[-len(keys)-1].paragraph_format.page_break_before=True
    dst=P/'01_Manuscript'/('OE_Chinese_Research_Draft.docx' if zh else 'OE_Internal_Research_Draft_EN.docx')
    finish(d,dst)
if __name__=='__main__':
    refindex()
    for action in sys.argv[1:] or ['en','zh']:
        if action in ('en','zh'):generate(action)
