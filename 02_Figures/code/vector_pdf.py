"""Place the original PDF figures in the existing image slots of a Word print export.

Use one fresh, unmodified print PDF of this draft per call. The supported Word snapshot
has one chart per figure page and no other bitmap. Page-content streams, clipping
rectangles, text, tags, links and coordinates are retained. No Word automation needed.
"""
from pathlib import Path
import argparse, hashlib, csv
import pymupdf as fitz

ROOT = Path(__file__).resolve().parents[1]
def links(d):
    return [(p.number, v.get('uri'), v.get('page'), tuple(v['from'])) for p in d for v in p.get_links()]

def restore(word_pdf, out, supplement=False):
    assert word_pdf.resolve() != out.resolve()
    with (ROOT/'figure_preflight.csv').open(encoding='utf-8-sig') as f:
        plots = [r for r in csv.DictReader(f) if r['title'].startswith('FigS') == supplement]
    with fitz.open(word_pdf) as d:
        contents = [p.read_contents() for p in d]
        toc, uris = d.get_toc(), links(d)
        slots = [(p.number,b) for p in d for b in p.get_image_info(xrefs=True)]
        assert len(slots) == len(plots) and len({b['xref'] for _,b in slots}) == len(slots)
        assert len({i for i,_ in slots}) == len(slots)
        tmp = d.new_page()
        for row,(index,ob) in zip(plots,slots):
            file = ROOT/'PDF'/(row['title']+'.pdf')
            assert hashlib.sha256(file.read_bytes()).hexdigest()==row['pdf_sha256']
            x = ob['xref']
            box = fitz.Rect(ob['bbox'])
            assert ob['transform'][0]>0 and ob['transform'][3]>0
            assert abs(box.width-float(row['width_pt']))<0.5
            assert abs(box.height-float(row['height_pt']))<0.5
            with fitz.open(file) as fig:
                assert len(fig)==1 and not fig[0].get_images()
                r=fig[0].rect
                assert r.x0==0 and r.y0==0
                form=tmp.show_pdf_page(tmp.rect,fig,0)
                d.xref_copy(form,x)
                assert d.xref_get_key(x,'Subtype')[1]=='/Form'
                d.xref_set_key(x,'Matrix',f'[{1/r.width:.14f} 0 0 {1/r.height:.14f} 0 0]')
                print(out.stem,index+1,row['title'],flush=True)
        d.delete_page(-1)
        meta=d.metadata
        meta['producer']='Microsoft Word + PyMuPDF (original vector plots)'
        d.set_metadata(meta)
        d.save(out,garbage=2,deflate=True)
    with fitz.open(out) as d:
        assert [p.read_contents() for p in d]==contents, 'Word layout stream changed'
        assert d.get_toc()==toc and links(d)==uris
        assert not any(p.get_images() for p in d)
        for i,ob in slots:
            block=fitz.Rect(ob['bbox'])
            assert len(d[i].get_text('words',clip=block))>=8, (out,i)
        print('PASS',len(d),'pages,',len(plots),'vector forms,',len(uris),'link annotations, identical text/layout streams.',flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source',type=Path)
    ap.add_argument('output',type=Path)
    ap.add_argument('--supplement', action='store_true')
    args=ap.parse_args()
    restore(args.source,args.output,args.supplement)

