"""Routed short-S example, analytic R variation, real 3D moves and controlled reruns."""
from style import *
from curves import transition
a=data('F3_ablation').query('kind=="primary"')
v=data('F3_radius')
o=geom('F3_F5_Z1778_r741.json')
fig=start(282)
panel(fig,1,0,'a','Two solutions for link 10')
panel(fig,193,0,'b','Tangent arc pairs')
ax=box(fig,29,22,149,47,grid='both')
for tag,col in [('off',ORANGE),('on',BLUE)]:
    r=geom('F3_shortS_'+tag+'.json')
    t=trace(r,.25)
    ax.plot(150-t[:,1],t[:,0],lw=1.4,color=col,ls='-' if tag=='on' else (0,(3,1.4)))
    ax.text(83,125 if tag=='on' else 109,tag.capitalize()+'   '+f'{t[-1,3]:.2f} mm',fontsize=7.1,c=col,va='center')
ax.scatter(150-t[[0,-1],1],t[[0,-1],0],s=11,c=INK,zorder=4,clip_on=False)
ax.set(xlim=(0,150),ylim=(98,148),xticks=[0,50,100,150],yticks=[100,120,140],xlabel='Distance from north edge (mm)',ylabel='x (mm)')
ax=box(fig,221,19,147,50,grid='y')
for k,(radius,col,ls) in enumerate([(15,BLUE,'-'),(30,TEAL,'--'),(50,PURPLE,':')]):
    # Two equal and opposite tangent arcs at the same lateral offset.
    d=8.75
    theta=np.arccos(1-d/(2*radius))
    s=np.linspace(0,theta,160);x=radius*np.sin(s);y=radius*(1-np.cos(s))
    u=np.r_[x,2*x[-1]-x[-2::-1]];w=np.r_[y,2*y[-1]-y[-2::-1]]
    assert abs(u[-1]-np.sqrt(4*radius*d-d*d))<1e-10
    ax.plot(u,w,c=col,lw=1.17,ls=ls,label=f'{radius} mm')
    ax.scatter(x[-1],y[-1],c=col,edgecolors=WHITE,lw=.42,s=12,marker=['o','s','D'][k],zorder=4)
ax.set(xlim=(0,43),ylim=(-.55,10.6),yticks=[0,4,8],xticks=[0,10,20,30,40],ylabel='Offset (mm)',xlabel='Longitudinal distance (mm)')
ax.legend(loc='upper left',handlelength=1.1)
panel(fig,1,95,'c','Vertical arc pair')
panel(fig,193,95,'d','Descent through a turn')
ax=box(fig,29,114,149,47,grid='y')
tr=o['parts'][3];assert tr['kind']=='transition'
t,l=transition(tr,.035)
f=np.linalg.norm(t[:,:2]-t[0,:2],axis=1)
mid=len(f)//2
for sl,col in [(slice(0,mid+1),BLUE),(slice(mid,len(t)),TEAL)]:
    ax.plot(f[sl],t[sl,2]*1000,lw=1.55,c=col)
ax.scatter(f[mid],t[mid,2]*1000,marker='o',c=WHITE,edgecolors=INK,lw=.8,s=14,zorder=4)
ax.set(xlim=(0,3),ylim=(362,540),yticks=[375,450,525],xticks=[0,1,2,3],xlabel='In-plane distance (mm)',ylabel='z (µm)')
ax.text(.13,504,'R = 15 mm',va='center',color=BLUE,fontsize=7.2)
ax.text(2.86,402,'150 µm rise',ha='right',va='center',color=TEAL,fontsize=7.2)
ax=box(fig,193,108,182,74,True)
# Orthographic view looking at the same real composite device.
ori=np.array(o['parts'][1]['pieces'][0]['start']);ori[2]=.375
def proj(t):
    return three_d((t-ori)*[-1,1,1],angle=40,elev=27,stretch=84)
z=[(k,s,p,l) for k,s,p,l in pieces(o,.12) if k==1]
pts=np.concatenate([p for k,s,p,l in z]);floor=pts.copy();floor[:,2]=ori[2]
p=proj(pts);foot=proj(floor)
assert p[:,0].min()>=-3 and p[:,0].max()<=31 and p[:,1].max()<=13.8 and foot[:,1].min()>=-3.8
for a1,b1 in zip(p[::max(1,len(p)//22)],foot[::max(1,len(foot)//22)]):
    ax.plot(*np.array([a1,b1]).T,c='#C5DAE5',lw=.42)
ax.add_patch(Polygon(np.r_[p,foot[::-1]],facecolor='#EDF5F9',edgecolor='none',zorder=-1))
ax.plot(*foot.T,ls='--',lw=.77,c='#7B93A6')
for k,s,q,l in z:
    col=ORANGE if s=='tilted_arc' else NAVY
    ax.plot(*proj(q).T,lw=1.7,c=col)
    if s=='tilted_arc':
        ax.scatter(*proj(q[[0,-1]]).T,c=ORANGE,edgecolor=WHITE,lw=.4,s=13,zorder=3)
ax.set(xlim=(-3,31),ylim=(-3.8,13.8),aspect='equal')
ax.text(-1.,12.64,'525 µm',color=BLUE,fontsize=7.2,va='center')
ax.text(10.4,9.4,'Tilted arc',color=ORANGE,fontsize=7.2,va='center',weight='bold')
ax.text(25.,-1.6,'375 µm',color=BLUE,fontsize=7.2,ha='center',va='center')
ax.text(0.,-2.6,'z ×84',color=GREY,fontsize=7.1,va='center')
ax.annotate('',p[int(len(p)*.47)],(13.1,8.3),arrowprops=dict(arrowstyle='-',lw=.55,color=ORANGE))
panel(fig,1,190,'e','Short S-bend ablation')
panel(fig,193,190,'f','Bend-radius control')
for side in [0,1]:
    if side==0:
        val=a.pivot(index='seed',columns='arm',values='final_crossings')[['on','off']]
        labels=['Enabled','Disabled'];marks=['o','s']
        ax=box(fig,44,220,136,38,grid='x');lx=40
        ax.set(xlim=(1700,4460),xticks=[2000,3000,4000],xticklabels=['2,000','3,000','4,000'])
    else:
        val=v.pivot(index='seed',columns='arm',values='crossings_3d_repaired')[['V2_multi_radius','V0_fixed_R15']]
        labels=['Variable R','Fixed 15 mm'];marks=['o','s']
        ax=box(fig,228,220,140,38,grid='x');lx=224
        ax.set(xlim=(1263,1283),xticks=[1265,1270,1275,1280],xticklabels=['1,265','1,270','1,275','1,280'])
    legend(fig,lx,203,[swatch(TEAL,'None','o',ms=4),swatch(ORANGE,'None','s',ms=4)],labels,ncol=2,columnspacing=1.4)
    for k,r in enumerate(val.itertuples(index=False)):
        ax.plot(r,[k,k],lw=1.05,c='#A6B8C4')
        for q,mark,c in zip(r,marks,[TEAL,ORANGE]):
            ax.scatter(q,k,s=18,c=c,marker=mark,zorder=4)
        diff=int(r[1]-r[0])
        ax.text((r[0]+r[1])/2,k,f'−{diff:,}',ha='center',va='center',fontsize=7,color=GREY,path_effects=halo(2.7))
    ax.set(ylim=(2.56,-.56),yticks=[0,1,2],yticklabels=val.index,xlabel='Crossings per board')
    ax.set_ylabel('Seed')
    ax.tick_params(axis='y',length=0,pad=3)
export(fig,'Fig3_Geometry','Tangent arcs and three-dimensional bends with two paired controls.')

