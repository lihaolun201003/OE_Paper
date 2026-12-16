"""Actual port coordinates. The dashed connector is a pairing, not a fabricated path."""
from style import *
ports=data('F1_ports')
rules=geom('F1_stack.json')
levels=sorted(rules['plane_heights_mm'].values())
z0,z1=rules['glass_z_range_mm']
edge=[]
for r in ports.itertuples():edge.extend([(r.src,r.x0_mm,r.y0_mm,r.z_um/1000),(r.dst,r.x1_mm,r.y1_mm,r.z_um/1000)])
pairs=pd.DataFrame(edge,columns=['name','x','y','z'])
pairs['conn']=pairs.name.str.split(':').str[0]
assert pairs.name.nunique()==2048 and pairs.conn.nunique()==64 and len(levels)==20
pair=ports.loc[ports.route_id==741].iloc[0]
slab=np.array([[0,0],[150,0],[150,150],[0,150]])
def project(a):return three_d(a,angle=-38,elev=33,stretch=45)
def layer(z):return project(np.c_[slab,np.full(4,z)])
fig=start(200)
panel(fig,1,1,'a','Fixed connections in a glass slab')
ax=box(fig,2,14,201,157,True)
bottom=layer(z0);top=layer(z1)
ax.set(xlim=(-108,132),ylim=(-29,157),aspect='equal')
for p,c in [(bottom,'#F2F6F8'),(np.vstack([bottom[[0,1]],top[[1,0]]]),'#E4F0F3'),
            (np.vstack([bottom[[3,0]],top[[0,3]]]),'#E4EFF6'),(top,'#F5F9FA')]:
    ax.add_patch(Polygon(p,closed=True,facecolor=c,edgecolor='#567D92',lw=.55,zorder=0))
for z in levels:
    a=layer(z)
    ax.plot(*a[[3,0,1]].T,c='#ABC5CE',lw=.29)
    if z in (.025,.525):ax.plot(*a[[1,2,3]].T,c='#789CAA',lw=.65)
for z,c in [(.525,NAVY),(.025,'#478696')]:
    k=pairs[pairs.z==z]
    dots=project(k[['x','y','z']].values)
    ax.scatter(*dots.T,s=1.55,c=c,lw=0,zorder=4)
p0,p1=project([[pair.x0_mm,pair.y0_mm,.525],[pair.x1_mm,pair.y1_mm,.525]])
ax.plot([p0[0],p1[0]],[p0[1],p1[1]],c=GREY,lw=1.15,ls=(0,(2.7,2.2)),zorder=4)
ax.plot(*p0,'o',mfc=ORANGE,mec=WHITE,mew=.85,ms=5.5,zorder=5)
ax.plot(*p1,'s',mfc=ORANGE,mec=WHITE,mew=.85,ms=5.4,zorder=5)
for p,txt,loc,h in [(p0,'E02',(123,104),'right'),(p1,'N08',(-54,140),'right')]:
    ax.annotate(txt,p,loc,ha=h,color=INK,weight='bold',arrowprops=dict(arrowstyle='-',color=INK,lw=.56,shrinkB=3),fontsize=7.4,zorder=5)
ax.text(25.5,82,'Pair 741',weight='bold',ha='center',color=INK,fontsize=7.6,path_effects=halo(3))
for j,off in [(1,(5,-9)),(3,(-5,-9))]:
    a,b=bottom[[0,j]]+off
    arrow(ax,*a,b,style='<->',lw=.55)
    ang=np.rad2deg(np.arctan2(*(b-a)[::-1]))
    ax.text(*((a+b)/2), '150 mm',rotation=ang if j==1 else ang-180,fontsize=7.1,color=GREY,ha='center',va='center',bbox=dict(facecolor='white',edgecolor='none',pad=1.5))
ax.text(-102,123,'1 mm thick',fontsize=7.2,ha='left',color=GREY)
ax.text(-102,111,'45× vertical',fontsize=7.2,ha='left',color=GREY)
label(fig,100,178,'64 connectors  ·  2,048 ports  ·  1,024 pairs',7.5,INK,'bold','center')
label(fig,100,191,'Dashed line identifies the two ports of channel 741.',7.05,GREY,ha='center')
panel(fig,210,1,'b','Port array on the east face')
ax=box(fig,241,24,127.5,45)
a=pairs[pairs.conn=='E02']
assert len(a)==32 and sorted(a.z.unique())==[.025,.525]
ax.set(xlim=(14.375,18.625),ylim=(-350,650),yticks=[-325,25,525],xticks=[15,16,17,18])
ax.set_xlabel('Edge coordinate y (mm)')
ax.set_ylabel('z (µm)')
ax.set_facecolor('#F5F9FA')
for z in levels:ax.axhline(z*1000,c='#BCD3DD',lw=.45,zorder=1)
for z,c in [(.525,NAVY),(.025,'#478696')]:
    v=a[a.z==z]
    ax.scatter(v.y,1000*v.z,s=10,fc=c,ec='none',zorder=3)
ax.scatter(pair.y0_mm,pair.z_um,s=24,fc=ORANGE,ec=WHITE,lw=.8,zorder=4)
ax.text(pair.y0_mm,288,'E02, row 2, column 8',ha='center',va='center',fontsize=7.05,color=INK,path_effects=halo(2))
label(fig,304,98,'20 heights at 50 µm pitch',7.2,INK,'bold',ha='center')
panel(fig,210,109,'c','Space for one height change')
ax=box(fig,241,132,130,43)
p=trace(route_at('Base'),.04)
sel=p[:,4]==1
t=150-p[sel,0];z=1000*p[sel,2]
assert abs(t[0]-.25)<1e-10 and abs(t[-1]-t[0]-math.sqrt(.05*59.95))<1e-10
xmax=2.25
ax.set(xlim=(0,xmax),ylim=(516,516+43/130*xmax*100),yticks=[525,575],xticks=[0,.5,1,1.5,2])
ax.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{x:g}'))
ax.set_xlabel('Inward distance (mm)');ax.set_ylabel('z (µm)')
for q in [525,575]:ax.axhline(q,c=GRID,lw=.6)
ax.plot(np.r_[0,t,xmax],np.r_[525,z,575],lw=1.75,color=NAVY)
for q,r in [(t[0],525),(t[-1],575)]:ax.plot([q,q],[r,587],lw=.5,c=GREY,ls='--')
arrow(ax,t[0],586,(t[-1],586),style='<->')
ax.text((t[0]+t[-1])/2,586,'1.731 mm',fontsize=7.3,ha='center',va='center',weight='bold',bbox=dict(facecolor='white',edgecolor='none',pad=1.4))
ax.text(.12,560,'R = 15 mm',color=GREY,fontsize=7.05,path_effects=halo(2.2))
ax.text(2.23,532,'10× vertical',ha='right',color=GREY,fontsize=7.05)
export(fig,'Fig1_space','Fixed port pairs, the 20-level stack and the geometric footprint on channel 741')
