"""Restore vector charts without moving any PDF text. Compare every pixel outside the plot slots."""
from pathlib import Path
import shutil,sys,subprocess
from PIL import Image,ImageChops,ImageDraw
import pymupdf as fitz
import numpy as np
P=Path(__file__).resolve().parents[2];W=P/'_work'
sys.path.insert(0,str(P/'02_Figures/code'))
from vector_pdf import restore
for tag,key in [('en','OE_Internal_Research_Draft_EN'),('zh','OE_Chinese_Research_Draft'),('sup','Supplement_1')]:
    out=W/'render'/key
    src=out/'word_source.pdf'
    dst=out/(key+'.pdf')
    copy=P/('04_Supplementary' if tag=='sup' else '01_Manuscript')/(key+'.pdf')
    if not src.exists():shutil.copyfile(copy,src)
    restore(src,dst,tag=='sup')
    old=out/'word_preview';old.mkdir(exist_ok=True)
    if not list(old.glob('p-*.png')):
        for path in out.glob('p-*.png'):shutil.copyfile(path,old/path.name)
    subprocess.run(['pdftoppm','-png','-r','108',str(dst),str(out/'p')],check=True)
    print(tag,src.stat().st_size,dst.stat().st_size)
    for n,p in enumerate(fitz.open(src)):
        file='p-'+str(n+1).zfill(len(str(len(p.parent))))+'.png'
        with Image.open(old/file) as x,Image.open(out/file) as y:
            diff=ImageChops.difference(x.convert('RGB'),y.convert('RGB'))
            if p.get_images():
                x0,y0,x1,y1=[round(i*1.5) for i in p.get_image_info()[0]['bbox']]
                crop=(x0-2,y0-2,x1+2,y1+2)
                pre=np.array(x.crop(crop).convert('L').reduce(4)).flatten()
                post=np.array(y.crop(crop).convert('L').reduce(4)).flatten()
                corr=np.corrcoef(pre,post)[0,1]
                print(n+1,round(corr,4))
                assert corr>0.90
                ImageDraw.Draw(diff).rectangle(crop,fill='black')
            assert diff.getbbox() is None,(key,n,diff.getbbox())
    shutil.copyfile(dst,copy)
    print('PASS all non-figure pixels identical',flush=True)
subprocess.run([sys.executable,'-B',str(W/'scripts/preview_pairs.py'),'en','zh','sup'],check=True)

