"""Two independent records. A grouped construction and a one-window replacement."""
from style import *
fig=start(248)
ax=box(fig,0,0,376,248,True)
ax.set(xlim=(0,376),ylim=(248,0))
p=table('initial_assignment.csv')
r=table('initial_repair.csv')
assert p.manual_group.notna().sum()==368 and p.loc[p.route_id==741,'target_z_mm'].iloc[0]==.575
assert r.world_valid.tolist()==[1021,1024]
panel(fig,1,1,'a','Construction from assigned groups')
items=[('Allocate horizontal levels','Keep 368 group assignments. Place 656 links.'),
       ('Build port approaches and join them','Fit height changes, straights and arcs.'),
       ('Check the assembled curves','1,021 complete. Channels 219–221 remain open.'),
       ('Extend six leads from 0.25 to 8 mm','Reroute with a larger budget. All 1,024 connect.')]
for i,(t,s) in enumerate(items):
    y=24+25*i
    if i<3:arrow(ax,10,y+6.5,(10,y+18.5),lw=.78,scale=5.3,c='#7295A7')
    ax.add_patch(Circle((10,y),5.9,facecolor=NAVY,edgecolor='none'))
    label(fig,10,y+.1,str(i+1),7.15,WHITE,'bold','center')
    label(fig,22,y-3.6,t,7.55,INK,'bold')
    label(fig,22,y+6,s,7.08,GREY)
panel(fig,195,1,'b','Channel 741 on the constructed board')
initial=board('Base')
a=trace(initial[740],.1);b=trace(initial[860],.1)
hits=data('initial_741')
assert len(hits)==44
aa=box(fig,217,18,61,86)
aa.set(xlim=(54,158),ylim=(0,154),xticks=[70,110,150],yticks=[0,75,150],aspect='equal')
aa.plot(*a[:,:2].T,c=NAVY,lw=1.4)
aa.scatter(hits.x,hits.y,s=3.7,color=ORANGE,zorder=5,linewidth=0)
aa.plot(150,16.375,'o',ms=3.5,mfc=NAVY,mec=NAVY)
aa.plot(68.875,150,'s',ms=3.4,mfc=NAVY,mec=NAVY)
aa.add_patch(Rectangle((77,7),22,21,fc='none',ec=INK,lw=.65,zorder=6))
aa.text(114,128,'44 crossings',ha='center',color=ORANGE,fontsize=7.25,weight='bold')
aa.text(111,114,'at 575 µm',ha='center',color=GREY,fontsize=7)
aa.set(xlabel='x (mm)',ylabel='y (mm)')
ab=box(fig,301,22,69,66)
ab.set(xlim=(77,99),ylim=(7,28),aspect='equal')
for s,c,ls in [(a,NAVY,'-'),(b,GREY,(0,(3,1.5)))]:
    ab.plot(*s[:,:2].T,c=c,lw=1.5,ls=ls)
ab.set_facecolor('#F5F9FA')
ab.set(xticks=[],yticks=[])
for q in ab.spines.values():q.set_visible(True);q.set_color('#93AFBB')
ab.text(78.8,18,'741',weight='bold',color=NAVY,fontsize=7.2)
ab.text(89.8,9,'861',color=GREY,weight='bold',fontsize=7.2)
ab.scatter([88.125],[16.375],s=23,c=ORANGE,edgecolors=WHITE,lw=.7,zorder=6)
ab.text(90.4,18.3,'90°',fontsize=7.4,weight='bold',color=ORANGE)
label(fig,335,97,'Allowed crossing',7.45,INK,'bold','center')
label(fig,335,108,'Same height',7.1,GREY,ha='center')
from matplotlib.patches import ConnectionPatch
for u,v in [((99,28),(77,28)),((99,7),(77,7))]:
    fig.add_artist(ConnectionPatch(u,v,'data','data',axesA=aa,axesB=ab,lw=.52,color='#91ADB8',ls=(0,(3.2,2))))
ax.plot([2,374],[131,131],c=GRID,lw=.7)
panel(fig,1,138,'c','Turn replacement on a separate layout')
parent=geom('r741_parent.json');child=route_at('O0')
q0,q1=[trace(t,.055)for t in (parent,child)]
peak=child['parts'][1]['pieces'][3]
assert peak['kind']=='tilted_arc'
atr=box(fig,28,166,203,58,grid='y')
atr.set(xlim=(0,36),ylim=(362,540),xticks=[0,6,12,18,24,30,36],yticks=[375,425,475,525])
atr.set_xlabel('Path length from the input of channel 741 (mm)')
atr.set_ylabel('z (µm)')
for q,c,ls in [(q0,GREY,(0,(3.4,1.5))),(q1,TEAL,'-')]:
    atr.plot(q[:,3],q[:,2]*1e3,lw=1.45,c=c,ls=ls)
piece_starts=[0]
for k,t,v,inc in pieces(child,.055):
    if np.linalg.norm(v[0]-peak['start'])<1e-8:
        s0=piece_starts[-1];s1=s0+inc
    piece_starts.append(piece_starts[-1]+inc)
atr.axvspan(s0,s1,facecolor='#E4F2F0',zorder=0)
atr.text((s0+s1)/2,405,'Tilted turning arc',ha='center',va='center',color=TEAL,fontsize=7.1,weight='bold')
atr.text(25,493,'Level at 475 µm',ha='center',fontsize=7.1,color=GREY)
legend(fig,29,150,[swatch(GREY,(0,(3.4,1.5))),swatch(TEAL,w=1.5)],['Before','After merging the descents'],2)
panel(fig,247,138,'d','One accepted change')
price=table('patch_741.csv')
assert list(price.lifts)==[3,2]
label(fig,249,159,'14 boards, 7,011 options',7.15,GREY)
label(fig,249,172,'1,779 height changes',8.25,INK,'bold')
arrow(ax,253,180,(253,202),scale=6.5,lw=.95,c=TEAL)
label(fig,262,185,'Merge two descents',7.05,TEAL,'bold')
label(fig,262,196,'on channel 741.',7.05,TEAL)
label(fig,249,211,'1,778 height changes',8.25,TEAL,'bold')
label(fig,249,224,'Same 150 µm drop.',7.1,GREY)
label(fig,249,235,'Same return to 525 µm.',7.1,GREY)
export(fig,'Fig2_construction','Grouped construction and the independently documented window replacement on channel 741')
