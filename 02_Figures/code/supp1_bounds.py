"""Four upper-interface pairs and an analytic extremal corner construction."""
from style import *
s=data('F1_ports').set_index('route_id').loc[[609,610,611,612]]
assert set(s.z_um)=={525}
fig=start(159)
panel(fig,1,0,'a','Four upper-interface chords')
panel(fig,194,0,'b','Curvature bound at a corner')
ax=box(fig,13,17,164,135,True)
ax.set(xlim=(-33,186),ylim=(-21,174),aspect='equal')
ax.add_patch(Rectangle((0,0),150,150,edgecolor=GREY,facecolor=PALE,lw=.66))
for i,c,ls in zip(s.index,[BLUE,TEAL,ORANGE,PURPLE],['-','-','--','--']):
    t=s.loc[i];p=np.array([[t.x0_mm,t.y0_mm],[t.x1_mm,t.y1_mm]])
    ax.plot(*p.T,c=c,ls=ls,lw=1.1,marker='o',ms=3.1,mec=WHITE,mew=.3)
    x,y=p[0];dx,dy={609:(7,2),610:(7,0),611:(0,14),612:(0,-13)}[i]
    ax.text(x+dx,y+dy,i,color=c,fontsize=7.5,ha='left' if dx else 'center',weight='bold',va='center')
# Identify the two endpoints referenced in the southwest local coordinate system.
ax.add_patch(Rectangle((-2,-2),14,14,facecolor='none',edgecolor=INK,lw=.82))
ax.annotate('SW',xy=(2.,4.),xytext=(-8,32),ha='right',va='center',fontsize=7.3,color=INK,arrowprops=dict(arrowstyle='-',color=GREY,lw=.62))
ax.text(75,160,'N',ha='center',va='center',fontsize=7)
ax.text(75,-11,'S',ha='center',va='center',fontsize=7)
ax.text(-10,75,'W',ha='center',va='center',fontsize=7)
ax.text(160,75,'E',ha='center',va='center',fontsize=7)
ax=box(fig,217,22,137,113)
R=15.;L=R/np.sqrt(2);d=float(s.loc[610].x1_mm)
assert d==float(s.loc[611].y1_mm) and d<R*(np.sqrt(2)-1)
t=np.linspace(0,L,300);u=d+R-np.sqrt(R**2-t**2)
ax.add_patch(Rectangle((0,0),L,L,fc='#F0F5F9',ec=GREY,ls='--',lw=.65))
ax.plot(u,t,c=TEAL,lw=1.4)
ax.plot(t,u,c=ORANGE,lw=1.4,ls='--')
ax.scatter([d,0],[0,d],c=[TEAL,ORANGE],s=19,ec=WHITE,lw=.3,clip_on=False,zorder=3)
xt=(R+d-np.sqrt(2*R**2-(R+d)**2))/2
ax.scatter(xt,xt,s=24,fc=WHITE,ec=INK,lw=.8,zorder=4)
ax.annotate('Limiting arcs',(xt,xt),(1,9.65),ha='left',fontsize=7.1,va='center',arrowprops=dict(arrowstyle='-',color=GREY,lw=.6,shrinkA=1,shrinkB=3))
ax.text(.45,d-.72,'611',fontsize=7.2,c=ORANGE,weight='bold',va='center')
ax.text(d+.5,.78,'610',fontsize=7.2,c=TEAL,weight='bold')
ax.set(xlim=(0,11.1),ylim=(0,11.1),xticks=[0,d,L],yticks=[0,d,L],
       xticklabels=['0','5.625','10.607'],yticklabels=['0','5.625','10.607'],aspect='equal',
       xlabel='x from corner (mm)',ylabel='y from corner (mm)')
export(fig,'FigS1_Corner','Boundary order and limiting arcs for the endpoint lower bound.')

