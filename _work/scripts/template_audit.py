from docx import Document
from docx.oxml.ns import qn
from zipfile import ZipFile
from pathlib import Path
import json,hashlib,re
from lxml import etree as et
P=Path(__file__).resolve().parents[2]
T=P/'_work/template'
template=Path.home()/'Downloads/universal-template.docx'
sha=lambda x:hashlib.sha256(x).hexdigest()
assert sha((T/template.name).read_bytes())==sha(template.read_bytes())
d=Document(template)
def simple(x):
    return re.sub(r' xmlns:\S+=".*?"| xmlns="[^"]+"| w:rsid\S+=".*?"','',et.tostring(x,encoding='unicode',pretty_print=False)).replace('w:','')
styles={i.style_id:simple(i.element) for i in d.styles if re.match('^[0-9]',i.name)}
pats={}
for i,p in enumerate(d.paragraphs):
    if p.style.style_id not in pats:pats[p.style.style_id]=[i,simple(p._p)]
print([(s.name,s.style_id,pats.get(s.style_id,[-1])[0]) for s in d.styles if s.style_id in styles])
print(simple(d.sections[0]._sectPr))
m=[]
with ZipFile(template) as z:
    for name in z.namelist():
        b=z.read(name);m.append([name,len(b),sha(b),'preserve' if name in ('word/styles.xml','word/numbering.xml','word/theme/theme1.xml','word/fontTable.xml','word/webSettings.xml') else 'review/replace'])
    (T/'package.json').write_text(json.dumps(m,indent=2))
    num=et.fromstring(z.read('word/numbering.xml'))
    (T/'numbering.xml').write_bytes(et.tostring(num,encoding='utf-8',pretty_print=True))
    (T/'examples.json').write_text(json.dumps(pats,ensure_ascii=False,indent=1),encoding='utf8')
    src=et.fromstring(z.read('word/document.xml'))
    txt=lambda tag:len(list(src.iter(qn(tag))))
    print('controls, drawings, text boxes and fields',*[txt(t) for t in ('w:sdt','w:drawing','w:txbxContent','w:instrText')])
    print([q[0] for q in m])
(T/'artifact.md').write_text(f"""# Optica universal DOCX · local template contract

Source {template} | SHA-256 {sha(template.read_bytes())}. Local reference copy is identical. Six pages rendered with Word 16.0, build 20625. Compare render/p-1.png through p-6.png. Inventory package.json, original numbering in numbering.xml, first sample of each paragraph role in examples.json and style.json. Original first page, continuation page, caption and image page, three-rule table page, back matter and references inspected as separate patterns.

One portrait US letter section, one column, margins and header offsets given below in twentieths of a point. No recurring header or footer in the source. Preserve page geometry. Add internal status and page number in unused margin. Rebuild the entire sample body from real named paragraph styles. Remove sample metadata, external hyperlinks, bookmarks, example figure and tables. No contact, rights, financial or conflict assertions to be inherited. Preserve listed unmodified package parts byte-for-byte. Relevant OOXML elements by style and table grid follow. Empty source slots may be repeated as needed. All native inline figures keep the next caption. Use centered three-rule tables, right-align numeric columns and repeat headers. Use native OMML for formulas, including structured scripts and sums. Retain reference number list, and consistent section labels. Provide CJK font fallback in the Chinese and workbook editions. Render and check all pages of all editions. Verify unchanged reference checksum after build.

## Page geometry

{simple(d.sections[0]._sectPr)}

## Slot map

1. Title, author, affiliation, email and abstract each replace the matching original front block with a new paragraph of that style. Preserve bold abstract label. All multiple-author example variants are removed.
2. Headers 1 and 2, first and subsequent text, figures, captions, equations and tables repeat through the manuscript. Use a single inline graphic per figure. Remove instructions and all sample captions.
3. Back matter and bibliography replace all examples, retaining the proper run-in titles, reference style and order. Use an internal disclosure marked for confirmation. Author workbook preserves blanks explicitly.
4. Numbering, spacing, indentation, fonts, tab stops, paragraph keep rules and character properties inherit from the styles below. Page flow may be constrained with keepNext, keepLines and pageBreakBefore. No latent template text in text boxes or headers. Source inventory of controls, drawings, text boxes and fields {tuple(txt(t) for t in ('w:sdt','w:drawing','w:txbxContent','w:instrText'))}.

## Source table 2

{simple(d.tables[1]._tbl.tblPr)}
{simple(d.tables[1]._tbl.tblGrid)}

## Named styles

"""+'\n\n'.join(styles.values()),encoding='utf8')
for k,s in styles.items():
    if re.match('0[5-9]|1[023]|2[56]',s.split('name val="')[-1]):print(s[:520])

