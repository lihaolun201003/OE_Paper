"""Preflight all figures at the physical Word width; check three formats and rasterize PDFs."""
from pathlib import Path
from PIL import Image,ImageOps,ImageChops
import pymupdf as fitz
import re,csv,hashlib
from xml.etree import ElementTree as E
P=Path(__file__).resolve().parent.parent
Q=P.parent/'_work/figcheck'
Q.mkdir(parents=True,exist_ok=True)
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
rows=[]
for n in sorted((P/'PNG').glob('Fig*.png')):
    svg=P/'SVG'/(n.stem+'.svg');pdf=P/'PDF'/(n.stem+'.pdf')
    tag=n.stem.split('_')[0]
    s=E.parse(svg).getroot()
    t=list(s.iter('{http://www.w3.org/2000/svg}text'))
    images=list(s.iter('{http://www.w3.org/2000/svg}image'))
    assert len(t)>7 and not images
    with Image.open(n) as im:
        dpi=im.info['dpi'];assert abs(dpi[0]-600)<.2
        a=im.convert('RGB')
        bb=ImageChops.difference(a,Image.new('RGB',im.size,'white')).getbbox()
        margins=[bb[0],bb[1],im.width-bb[2],im.height-bb[3]]
        thumb=a.resize((1316,round(1316*im.height/im.width)),Image.Resampling.LANCZOS)
        thumb.save(Q/(tag+'.png'))
        thumb.convert('L').save(Q/(tag+'_gray.png'))
    doc=fitz.open(pdf)
    assert len(doc)==1
    page=doc[0]
    spans=[c for blk in page.get_text('dict')['blocks'] if 'lines' in blk for l in blk['lines'] for c in l['spans'] if c['text'].strip()]
    assert abs(page.rect.width-376)<.1 and not page.get_images() and len(spans)>10
    assert all(t[2]!='Type3' and t[1]!='n/a' for t in page.get_fonts())
    pix=page.get_pixmap(matrix=fitz.Matrix(3.5,3.5),alpha=False)
    pix.save(Q/(tag+'_pdf.png'))
    rec=dict(figure=tag,title=n.stem,width_pt=page.rect.width,height_pt=page.rect.height,px_w=a.width,px_h=a.height,dpi=round(dpi[0],3),
             whitespace_px_LTRB=' '.join(str(q) for q in margins),svg_text_elements=len(t),svg_raster_images=len(images),
             pdf_fonts=' '.join(sorted(set(t[3].split('+')[-1] for t in page.get_fonts()))),pdf_min_pt=round(min(c['size'] for c in spans),2),
             png_sha256=digest(n),pdf_sha256=digest(pdf),svg_sha256=digest(svg))
    rows.append(rec);print(tag,rec['whitespace_px_LTRB'],len(t),rec['pdf_min_pt'])
assert [r['figure']for r in rows]==[f'Fig{k}'for k in range(1,5)]+[f'FigS{k}' for k in range(1,6)]
with (P/'figure_preflight.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
for i in range(1,(len(rows)+1)//2+1):
    for kind in ['pdf','gray']:
        sel=rows[2*i-2:2*i];a=[]
        for row in sel:
            with Image.open(Q/(row['figure']+'_'+kind+'.png')) as im:
                a.append(im.resize((864,int(im.height*864/im.width)),Image.Resampling.LANCZOS).convert('RGB'))
        out=Image.new('RGB',(900,44+sum(im.height for im in a)),'white')
        y=8
        for im in a:out.paste(im,(18,y));y+=im.height+28
        out.save(Q/f'{kind}_pair_{i}.png')

