"""Page review pairs assembled from complete, unmodified 108 dpi print renders."""
from pathlib import Path
from PIL import Image
import sys
P=Path(__file__).resolve().parents[2]
mnames=dict(en='OE_Internal_Research_Draft_EN',zh='OE_Chinese_Research_Draft',wb='OE_Author_Workbook',sup='Supplement_1',blank='OE_Author_Starter')
art=P/'_work'/'pairs';art.mkdir(exist_ok=True)
for label in sys.argv[1:] or ('en','zh','sup','wb'):
    d=P/'_work/render'/mnames[label]
    pages=sorted(d.glob('p-*.png'),key=lambda x:int(x.stem[2:]))
    for k in range(0,len(pages),2):
        imgs=[]
        for v in pages[k:k+2]:
            with Image.open(v) as im:
                im=im.convert('RGB')
                assert im.width==918 and im.height==1188
                imgs.append(im.crop((121,43,797,1143)))
        panel=Image.new("RGB",(len(imgs)*682-6,1100),'#dadfe1')
        for i,im in enumerate(imgs):panel.paste(im,(682*i,0))
        panel.save(art/f'{label}{k//2+1}.png')
    print(label,len(pages))

