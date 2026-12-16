"""All paths in each top view, one channel's true s-coordinate, all lift counts."""
from style import *
info=data('F6_summary').set_index('board')
top=data('F2_checkpoints').set_index('layout')
ch=data('F5_F6_channels.csv.gz').query('scope=="fund"')
mpl.rcParams['hatch.linewidth']=.45
fig=start(266)
cases=[('Base','Baseline','Base'),('V','Variable radius V','variable_radius'),('Z1778','Zero-crossing O0','O0')]
for k,(tag,title,code) in enumerate(cases):
    array=board(tag)
    left=[5,133,261][k]
    panel(fig,left-4,0,'abc'[k],title)
    ax=box(fig,left,17,109,109,True)
    ax.set(xlim=(-1,151),ylim=(-1,151),aspect='equal')
    # Each path is plotted as a separate vector polyline. Tolerance relates to display only.
    paths=[trace(r,1.)[:,:2] for r in array]
    ax.add_collection(LineCollection(paths,colors=BLUE,alpha=.34,linewidth=.137))
    ax.add_patch(Rectangle((0,0),150,150,edgecolor=GREY,lw=.47,facecolor='none'))
    r=paths[740]
    ax.plot(*r.T,lw=1.23,c=ORANGE,zorder=3,path_effects=halo(2.5))
    ax.scatter(*r[[0,-1]].T,s=12,c=ORANGE,edgecolors=WHITE,lw=.55,clip_on=False,zorder=4)
    if not k:
        ax.plot([96,146],[155,155],lw=1.24,c=INK,clip_on=False,zorder=6,solid_capstyle='butt')
        ax.text(121,165,'50 mm',color=INK,fontsize=6.8,ha='center',va='center',zorder=6)
    count=int(top.loc[tag,'crossings']) if tag!='Z1778' else int(info.loc[code,'crossings'])
    label(fig,left+54.5,134,f'{count:,} same-height crossings',7.12,INK,ha='center')
panel(fig,1,145,'d','Channel 741')
panel(fig,224,145,'e','Transitions per channel')
ax=box(fig,29,171,181,71,grid='both')
lifts=box(fig,250,171,121,71,grid='y')
labels=['V','Z8204','O0']
artists=[]
for k,(tag,name,c,m,ls) in enumerate([('V','variable_radius',BLUE,'o',(0,(4,1.6))),('Z8204','Z8204',ORANGE,'s','-'),('Z1778','O0',TEAL,'^',(0,(6,1.3,1.2,1.3)))]):
    t=data('F3_F5_'+tag+'_r741')
    group=ch.loc[ch.board==name]
    assert abs(group.loc[group.route_id==741,'length_mm'].iloc[0]-t.s_mm.max())<1e-6
    ax.plot(t.s_mm,t.z_mm*1000,lw=1.18,ls=ls,c=c,clip_on=True)
    ax.scatter(t.s_mm.iloc[-1],t.z_mm.iloc[-1]*1000,c=c,marker=m,s=16,edgecolor=WHITE,lw=.45,zorder=4)
    artists.append(swatch(c,ls,m,1,3.7))
    counts=group.lifts.value_counts()
    assert set(counts.index).isdisjoint({1,5})
    values=[counts.get(n,0) for n in [0,2,3,4]]+[counts.loc[counts.index>=6].sum()]
    assert sum(values)==1024
    lifts.bar(np.arange(5)+.26*(k-1),values,width=.24,color=c,edgecolor=WHITE,lw=.05,hatch=[None,'///','...'][k])
ax.set(xlim=(0,214),ylim=(72,672),yticks=[125,275,425,575],xticks=[0,50,100,150,200],xlabel='Arc length from input (mm)',ylabel='z (µm)')
lifts.set(xlim=(-.52,4.52),ylim=(0,970),xticks=range(5),xticklabels=['0','2','3','4','≥6'],
          yticks=[0,300,600,900],ylabel='Channels',xlabel='Number of transitions')
legend(fig,39,156,artists,labels,ncol=3,columnspacing=2.)
legend(fig,244,156,[Patch(facecolor=q,edgecolor=WHITE,lw=.05,hatch=h) for q,h in zip([BLUE,ORANGE,TEAL],[None,'///','...'])],labels,ncol=3,handlelength=1.06,columnspacing=1.5)
export(fig,'Fig5_Routed_layouts','Projected routes, physical path coordinate of link 741 and per-channel transition frequencies.')

