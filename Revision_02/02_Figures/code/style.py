"""Shared typography, color and output settings. Physical units are points."""
import os, gzip,json,math
from pathlib import Path
P=Path(__file__).resolve().parent.parent
D=P/'data'
Q=P.parent/'_work/figcheck'
Q.mkdir(parents=True,exist_ok=True)
os.environ.setdefault('MPLCONFIGDIR',str(Q.parent/'mpl'))
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle,Polygon,FancyArrowPatch,Patch,Circle
from matplotlib.collections import LineCollection
from matplotlib.ticker import FuncFormatter,FixedLocator,NullLocator
import matplotlib.patheffects as pe
from PIL import Image
import numpy as np
import pandas as pd
from curves import trace,three_d,pieces
INK='#142C42';GREY='#495E6E';GRID='#D9E2E7';SKY='#90BAD7';BLUE='#2166A0';NAVY='#194875';TEAL='#007F77';GREEN='#138E79';ORANGE='#BF4F16';GOLD='#E5AB45';PURPLE='#76539D';PALE='#F0F6F9';WHITE='#FFFFFF';VERM='#B43A32'
W=376
mpl.rcParams.update({
'font.family':'sans-serif','font.sans-serif':['Arial','Liberation Sans','DejaVu Sans'],
'mathtext.fontset':'custom','mathtext.rm':'Arial','mathtext.it':'Arial:italic','mathtext.bf':'Arial:bold','mathtext.sf':'Arial',
'font.size':7.5,'axes.labelsize':7.6,'axes.labelpad':2.2,
'xtick.labelsize':7.1,'ytick.labelsize':7.1,
'xtick.major.pad':2,'ytick.major.pad':2,'xtick.major.size':2.4,'ytick.major.size':2.4,
'xtick.major.width':.55,'ytick.major.width':.55,'xtick.color':INK,'ytick.color':INK,
'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':GREY,'axes.labelcolor':INK,
'axes.linewidth':.6,'axes.axisbelow':True,'text.color':INK,'axes.unicode_minus':True,
'grid.color':GRID,'grid.linestyle':'-','grid.linewidth':.4,
'figure.facecolor':'white','axes.facecolor':'white','legend.frameon':False,
'legend.fontsize':7.1,'legend.labelspacing':.32,'legend.handlelength':1.3,
'legend.handletextpad':.38,'legend.columnspacing':.95,'legend.borderpad':.15,
'legend.borderaxespad':.3,'lines.solid_capstyle':'round','lines.solid_joinstyle':'round',
'lines.linewidth':1.,'pdf.fonttype':42,'ps.fonttype':42,'svg.fonttype':'none',
'svg.hashsalt':'glass_routing_OE_2026','path.simplify':False,'pdf.compression':9,
'figure.dpi':144,'savefig.dpi':600,'savefig.transparent':False})
def data(name):
    return pd.read_csv(D/(name if name.endswith('gz') else name+'.csv'),float_precision='round_trip')
def geom(file):
    p=D/file
    with (gzip.open if file.endswith('gz') else open)(p,'rt',encoding='utf-8-sig') as f:return json.load(f)
def board(name):
    b=geom('F5_'+name+'.json.gz')
    assert len(b)==1024 and all(r['route_id']==i+1 for i,r in enumerate(b))
    return b
def start(h):
    fig=plt.figure(figsize=(W/72,h/72))
    fig.h=h
    return fig
def box(fig,x,y,w,h,off=False,grid=None):
    a=fig.add_axes([x/W,1-(y+h)/fig.h,w/W,h/fig.h])
    if off:a.set_axis_off()
    if grid:a.grid(axis=grid)
    return a
def label(fig,x,y,s,size=7.4,c=INK,weight='normal',ha='left',va='center',**kwargs):
    return fig.text(x/W,1-y/fig.h,s,fontsize=size,color=c,fontweight=weight,ha=ha,va=va,**kwargs)
def panel(fig,x,y,letter,title):
    label(fig,x,y+5.4,'('+letter+')',8.7,INK,'bold')
    if title:label(fig,x+15.5,y+5.4,title,8.45,INK,'bold')
def light(a,x,y,t,c=GREY,**kw):
    return a.text(x,y,t,color=c,fontsize=7,**kw)
def halo(w=1.5):
    return [pe.Stroke(linewidth=w,foreground='white'),pe.Normal()]
def clean(a):
    a.spines[:].set_visible(False);a.tick_params(length=0)
def swatch(c,ls='-',m=None,w=1.2,ms=3.4,**kw):
    return Line2D([],[],lw=w,c=c,ls=ls,marker=m,ms=ms,**kw)
def legend(fig,x,y,artists,legends,ncol=1,**kw):
    return fig.legend(artists,legends,loc='upper left',bbox_to_anchor=(x/W,1-y/fig.h),ncol=ncol,**kw)
def export(fig,basename,desc):
    for ext in ['pdf','svg','png']:
        d=P/ext.upper();d.mkdir(exist_ok=True)
        f=d/(basename+'.'+ext)
        meta={'Title':desc,'Creator':'Python and Matplotlib | Internal research draft — Not for submission'}
        if ext=='pdf':meta['CreationDate']=None;meta['ModDate']=None
        if ext=='svg':meta['Date']=None
        fig.savefig(f,dpi=600,metadata=meta,facecolor=WHITE)
    with Image.open(f) as im:
        assert min(im.info['dpi'])>599.9
        rgb=im.convert('RGB')
        im2=rgb.resize((1316,round(1316*fig.h/W)),Image.Resampling.LANCZOS)
        im2.save(Q/(basename.split('_')[0]+'.png'))
        im2.convert('L').save(Q/(basename.split('_')[0]+'_gray.png'))
        print(f.name,im.size,'px',round(im.info['dpi'][0]),'dpi')
    plt.close(fig)


S=P.parent/'04_Supplementary'
def supplemental(folder,filename):
    return pd.read_csv(S/folder/filename,float_precision='round_trip')
def table(name):return supplemental('Data',name)
BS=('V','Z8204','O0','O2')
BN=['Reference','Early','Compact','Peak-first']
BC=[BLUE,ORANGE,TEAL,PURPLE]
LS=[(0,(3.5,1.6)),(0,(1.1,1.5)),'-',(0,(4.2,1.5,1.1,1.5))]
SYM=['s','^','o','D']
def boardlines(n=3):
    return [swatch(c,l,w=1.5) for c,l in zip(BC[:n],LS[:n])]
def route_at(key,rid=741):
    return board('Z1778'if key=='O0'else key)[rid-1]
def arrow(a,x,y,xy,style='-|>',c=GREY,lw=.6,scale=6,**kw):
    a.add_patch(FancyArrowPatch((x,y),xy,arrowstyle=style,color=c,lw=lw,mutation_scale=scale,
                                shrinkA=0,shrinkB=0,**kw))

