"""True channel-10 traces and the three primary paired comparisons."""
from style import *
fig=start(153)
panel(fig,1,1,'a','Two routes for channel 10')
panel(fig,200,1,'b','Same initial 4,548 crossings')
ax=box(fig,28,31,159,51,grid='both')
clr=[GREY,TEAL]
for i,tag in enumerate(['off','on']):
    r=geom('F3_shortS_'+tag+'.json')
    t=trace(r,.125)
    ax.plot(150-t[:,1],t[:,0],lw=1.4,color=clr[i],ls='-'if i else (0,(3,1.4)))
    ax.text(81,125 if i else 109,('With'if i else'Without')+'   '+f'{t[-1,3]:.2f} mm',fontsize=7.05,c=clr[i],weight='bold',va='center')
ax.scatter(150-t[[0,-1],1],t[[0,-1],0],s=11,c=INK,zorder=4,clip_on=False)
ax.set(xlim=(0,150),ylim=(98,148),xticks=[0,50,100,150],yticks=[100,120,140],xlabel='Distance from north edge (mm)',ylabel='x (mm)',aspect='equal')
legend(fig,12,14,[swatch(GREY,(0,(3,1.4))),swatch(TEAL)],['Arc combinations off','Arc combinations on'],ncol=2,columnspacing=1.3)
u,v=r['parts'][2]['primitives'][:2]
assert u['kind']==v['kind']=='arc' and u['sweep']*v['sweep']<0
w=math.dist(u['p0'],v['p1'])
span=u['p0'][1]-v['p1'][1];dx=u['p0'][0]-v['p1'][0]
assert abs(span-math.sqrt(dx*(60-dx)))<1e-8
label(fig,107,118,f'Two opposing arcs, each of radius {u["radius"]:g} mm',7.2,INK,'bold',ha='center')
label(fig,107,131,f'{dx:.2f} mm offset in {span:.2f} mm of forward travel',7.12,GREY,ha='center')
label(fig,107,144,'The endpoint positions and tangents match.',7.06,GREY,ha='center')
f=supplemental('Geometry','ablation_pairs.csv').query("group == 'primary'").reset_index(drop=True)
assert len(f)==3 and all(f.start_events==4548)
ax=box(fig,236,30,133,95,grid='y')
ax.set(xlim=(-.52,2.52),ylim=(0,4800),xticks=[0,1,2],yticks=[0,1000,2000,3000,4000],ylabel='Final same-level crossings',xlabel='Paired run')
ax.set_xticklabels(['1','2','3'])
for i,row in enumerate(f.itertuples()):
    ax.plot([i,i],[row.on,row.off],lw=.85,color='#A4B7C2')
    for y,c,m,sign in [(row.on,TEAL,'o',-1),(row.off,GREY,'s',1)]:
        ax.scatter(i,y,s=20,c=c,lw=0,marker=m,zorder=3)
        ax.text(i,y+sign*391,f'{y:,}',va='center',ha='center',fontsize=7.2,color=c,weight='bold')
legend(fig,235,14,[swatch(GREY,'none','s'),swatch(TEAL,'none','o')],['Without','With'],ncol=2,columnspacing=1.6)
export(fig,'FigS1_short_S','Matched short S-bend comparisons on the same port map')
