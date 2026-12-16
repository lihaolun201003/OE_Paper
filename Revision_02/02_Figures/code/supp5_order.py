"""Conditional process check using only two strict, interior projected crossings."""
from style import *
s=P.parent/'04_Supplementary'
w=pd.read_csv(s/'Write_order/O0_projected_crossings.csv')
f=pd.read_csv(s/'Data/order_witnesses.csv')
for r in w.itertuples():
    t=f.loc[(f.route_a==9)&(f.route_b==341)&(f.y_mm==r.y_mm)]
    assert set(t.board)=={'Z1778','O2'} and (t.z_a_um==r.z9_um).all() and (t.z_b_um==r.z341_um).all()
fig=start(129)
panel(fig,1,0,'a','Two projected intersections')
panel(fig,230,0,'b','Height at each site')
ax=box(fig,29,33,188,66,grid='both')
for i,c,ls in [(9,BLUE,'-'),(341,ORANGE,'--')]:
    t=data('F3_F5_Z1778_r'+str(i))
    ax.plot(t.y_mm,t.x_mm,c=c,lw=1.3,ls=ls,label=f'Channel {i}')
ax.set(xlim=(70,151),ylim=(124,152),yticks=[130,140,150],xticks=[70,90,110,130,150],xlabel='y (mm)',ylabel='x (mm)',aspect='equal')
for r in w.itertuples():
    ax.scatter(r.y_mm,r.x_mm,s=20,fc=WHITE,ec=INK,lw=.77,zorder=5)
    ax.annotate(r.point,(r.y_mm,r.x_mm),(r.y_mm+(-4 if r.point=='A' else 4.5),r.x_mm-5.8),weight='bold',ha='center',va='center',fontsize=7.7,arrowprops=dict(arrowstyle='-',color=GREY,lw=.54,shrinkB=3))
legend(fig,35,14,*ax.get_legend_handles_labels(),ncol=2,columnspacing=2.3)
ax=box(fig,257,29,112,72,grid='y')
ax.set(xlim=(-.64,1.64),ylim=(-98,45),xticks=[0,1],xticklabels=['Site A','Site B'],yticks=[-75,-25,25],ylabel='z (µm)')
for i,r in enumerate(w.itertuples()):
    ax.plot([i,i],[-25,r.z9_um],c='#9FB6C5',lw=.9)
    for z,col,m,n in [(r.z9_um,BLUE,'o','9'),(-25,ORANGE,'s','341')]:
        ax.scatter(i,z,s=24,fc=col,marker=m,ec='none',zorder=3)
        ax.text(i-.125,z,n,va='center',ha='right',color=col,fontsize=7.22,weight='bold')
    ax.text(i+.108,(r.z9_um-25)/2,'50 µm',ha='left',va='center',color=GREY,fontsize=7.15)
    ax.text(i,-137,'9 first' if not i else '341 first',ha='center',va='center',fontsize=7.2,color=INK,weight='bold',clip_on=False)
label(fig,312,18,'Incidence from +z',7.15,GREY,ha='center')
export(fig,'FigS5_write_order','Two intersections with opposite depth order under a conditional deeper-first rule.')

