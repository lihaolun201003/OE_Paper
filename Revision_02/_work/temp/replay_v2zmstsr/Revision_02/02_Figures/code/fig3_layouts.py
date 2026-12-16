"""All 1,024 compact routes and a channel-level, fixed-neighbour geometric diagnostic."""
from style import *
comp=board('Z1778')
rr=[route_at(key) for key in BS[:2]]+[comp[740]]
d=[trace(a,.125) for a in rr]
stats=table('channels_610_741.csv').query("route_id == 741").set_index('board')
for q,key in zip(d,BS):
    assert abs(q[-1,3]-stats.loc[key,'length_mm'])<.0001
blocked=supplemental('Geometry','r741_intersections.csv')
cnt=supplemental('Geometry','longest_lines.csv')
assert len(blocked)==blocked.other_route.nunique()==367 and blocked.z_um.nunique()==19
assert sum(cnt.excluded_m1==19)==537 and 375 not in set(blocked.z_um)
fig=start(290)
panel(fig,1,1,'a','Compact layout, 1,024 paths')
aa=box(fig,28,21,126,126)
aa.set(xlim=(0,150),ylim=(0,150),aspect='equal',xticks=[0,50,100,150],yticks=[0,50,100,150])
aa.set(xlabel='x (mm)',ylabel='y (mm)')
for sp in aa.spines.values():sp.set_visible(True)
aa.set_facecolor('#FBFCFC')
curves=[trace(z,1.)[:,:2] for z in comp]
aa.add_collection(LineCollection(curves,colors='#426F87',alpha=.53,linewidths=.155,zorder=1))
aa.plot(*d[2][:,:2].T,c=TEAL,lw=1.8,path_effects=halo(3.25),zorder=5)
for q,k in [(0,'o'),(-1,'s')]:aa.plot(*d[2][q,:2],color=TEAL,marker=k,mec=WHITE,mew=.6,ms=4.3,clip_on=False,zorder=5)
aa.text(126,82,'741',color=TEAL,weight='bold',ha='center',fontsize=7.7,path_effects=halo(3.4))
arrow(aa,121,80,(104.94,74.9),c=INK,scale=5.4,lw=.65,zorder=7,path_effects=halo(1.7))
aa.scatter([104.94],[74.9],s=30,facecolor='none',edgecolor=INK,lw=.9,zorder=6,path_effects=halo(1.8))
panel(fig,164,1,'b','Channel 741')
ab=box(fig,185,19,77,128)
ab.set(xlim=(63,153),ylim=(4,154),aspect='equal',xticks=[70,110,150],yticks=[25,75,125])
ab.set(xlabel='x (mm)',ylabel='y (mm)')
for j in range(3):
    ab.plot(*d[j][:,:2].T,c=BC[j],lw=[1.55,1.1,1.6][j],ls=LS[j],path_effects=halo(1.65)if j==1 else [])
for i,m in [(0,'o'),(-1,'s')]:ab.plot(*d[2][i,:2],color=INK,marker=m,ms=3.4)
ab.add_patch(Circle((105,75),5,fc='none',ec=INK,lw=.66))
ab.text(122,78,'(c)',weight='bold',fontsize=7.3)
ab.annotate('N08',d[2][-1,:2],(77,142),weight='bold',fontsize=7.1)
ab.text(151,28,'E02',ha='right',weight='bold',fontsize=7.1)
panel(fig,268,1,'c','Selected neighbors')
ac=box(fig,269,17,104,85,True)
p=rr[-1]['parts'][2]['primitives'][0]
p0=np.array(p['p0']);p1=np.array(p['p1'])
direct=(p1-p0)/np.linalg.norm(p1-p0)
trans=np.array([-direct[1],direct[0]])
ang=np.radians(33)
def project(u,v,z):return np.array([u, v*np.sin(ang)+8*(z/1000-.375)*np.cos(ang)])
xlo,xhi=43.76,46.29
ac.set(xlim=(43.55,46.51),ylim=(-.83,1.43),aspect='equal')
ac.add_patch(Polygon([project(x,y,375)for x,y in [(xlo,-.55),(xhi,-.55),(xhi,.55),(xlo,.55)]],closed=True,ec='#ADC0CA',fc='#F2F7F7',lw=.55))
for i,v in enumerate(blocked[blocked.other_route.isin([629,558,534,698])].itertuples()):
    r=comp[v.other_route-1]['parts'][int(v.part0)]
    q=r['primitives'][int(v.primitive0)]
    pxy=np.array([q['p0'],q['p1']])-p0
    u,vv=pxy@direct,pxy@trans
    assert round(r['z_mm']*1000)==v.z_um
    m=(u[1]-u[0])/(vv[1]-vv[0]);u0=u[0]-m*vv[0]
    assert abs(u0-v.along_mm)<2e-6
    z=v.z_um
    col=GREY if z==325 else NAVY
    a,b=sorted([(xlo-u0)/m,(xhi-u0)/m])
    start,end=max(a,-.55),min(b,.55)
    A=project(u0+start*m,start,z);B=project(u0+end*m,end,z)
    ac.plot(*np.array([A,B]).T,c=col,lw=1.18,path_effects=halo(2.15),zorder=3 if z>375 else 1.5)
    f=project(u0,0,z);g=project(u0,0,375)
    ac.plot(*np.array([f,g]).T,c=GREY,lw=.62,ls=(0,(1.5,1.35)),zorder=3)
    ac.plot(*f,'o',c=col,ms=2.8,zorder=5)
    ac.plot(*g,'o',c=TEAL,ms=2.6,zorder=6)
    tx,ty={629:(44.12,.56),558:(44.68,-.74),534:(45.91,-.74),698:(45.52,1.24)}[v.other_route]
    ac.text(tx,ty,str(v.other_route),color=col,weight='bold',fontsize=7.12,ha='center',va='center',path_effects=halo(1.55))
ac.plot([xlo,xhi],[0,0],lw=1.65,color=TEAL,path_effects=halo(2.8))
ac.text(46.35,.08,'741',weight='bold',fontsize=7.2,ha='right',color=TEAL)
label(fig,321,111,'Heights (µm), 8× vertical',7.15,INK,'bold','center')
for i,(s,t,c) in enumerate([('698','525',NAVY),('629','425',NAVY),('741','375',TEAL),('558, 534','325',GREY)]):
    h=124+10.65*i
    label(fig,284,h,s,7.14,c,'bold'if i==2 else 'normal')
    label(fig,355,h,t,7.14,c,'bold'if i==2 else 'normal','right')
legend(fig,6,170,boardlines(),BN[:3],ncol=3,columnspacing=1.12,handlelength=2.2)
panel(fig,1,187,'d','Height profiles of channel 741')
ad=box(fig,28,206,153,59,grid='y')
ad.set(xlim=(0,212),ylim=(97,665),xticks=[0,50,100,150,200],yticks=[125,375,625])
ad.set(xlabel='Path length from the input (mm)',ylabel='z (µm)')
for i in range(3):
    q=d[i]
    ad.plot(q[:,3],q[:,2]*1e3,c=BC[i],ls=LS[i] if i!=1 else (0,(1.3,1.1)),lw=[1.2,1.18,1.45][i])
    ad.scatter(q[-1,3],q[-1,2]*1e3,s=10,marker=SYM[i],c=BC[i],lw=0,zorder=5)
panel(fig,194,187,'e','Intersections along one straight')
ae=box(fig,224,205,145,60)
ae.set(xlim=(0,117.06804),ylim=(-375,675),xticks=[0,30,60,90,117],yticks=[-325,-75,175,375,625])
ae.set(xlabel='Distance along the straight (mm)',ylabel='z (µm)')
for z in range(-325,626,50):ae.axhline(z,c='#DAE4E8',lw=.38,zorder=0)
ae.scatter(blocked.along_mm,blocked.z_um,c=NAVY,s=2.3,linewidths=0,zorder=3)
ae.axhline(375,c=TEAL,lw=1.5)
ae.axvspan(xlo,xhi,fc='#EEDDA9',zorder=1)
label(fig,292,177,'367 intersections on 19 other levels',7.24,INK,'bold',ha='center')
export(fig,'Fig3_layouts','Compact board, channel 741 and true projected intersections with fixed horizontal segments')
