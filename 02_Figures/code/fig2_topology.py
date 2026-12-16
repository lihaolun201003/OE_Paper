"""An induced chord subgraph, height screening and fully routed checkpoints."""
from style import *
g=data('F2_groups').set_index('route_id')
e=data('F2_conflict_edges')
c=data('F2_screening')
b=data('F2_checkpoints').set_index('layout')
ids=[4,7,37,98,109]
s=g.loc[ids]
assert set(s.family)=={'NS'}
def ranking(side):
    return sorted(ids,key=lambda i:g.loc[i,'source_x_mm' if g.loc[i,'source_y_mm']==side else 'target_x_mm'])
north=ranking(150);south=ranking(0)
ee=e.loc[e.a.isin(ids)&e.b.isin(ids)]
assert len(ee)==5 and ee.same_height.sum()==1
fig=start(228)
panel(fig,1,0,'a','Endpoint order')
panel(fig,112,0,'b','Conflict graph')
panel(fig,227,0,'c','Height screening')
def by(i):
    return (BLUE,'o') if g.loc[i,'z_um']==-75 else (TEAL,'s')
ax=box(fig,2,14,102,84,True)
ax.set(xlim=(-.97,4.57),ylim=(-.40,1.40))
xs={0:[-.1,1.09,1.78,2.86,3.97],1:[0,1,2,3,4]}
for y,order,tag in [(1,north,'N'),(0,south,'S')]:
    ax.plot([-.38,4.4],[y,y],lw=.6,c=GREY,zorder=0)
    ax.text(-.75,y,tag,weight='bold',ha='center',va='center')
    for t,i in enumerate(order):
        t=xs[y][t]
        col,m=by(i)
        ax.text(t,y+(.2 if y==1 else -.2),i,ha='center',va='center',fontsize=7.2)
        ax.scatter(t,y,s=18,marker=m,facecolor=col,edgecolor=WHITE,lw=.42,zorder=3)
for k,i in enumerate(north):
    col,m=by(i)
    ax.plot([k,xs[0][south.index(i)]],[1,0],c=col,lw=1,ls='-' if m=='o' else (0,(2.5,1.2)),zorder=1)
label(fig,55,100,'Five links, ordered by x',7.15,GREY,ha='center')
ax=box(fig,112,13,104,85,True)
pos={4:(0,1),37:(1,1),7:(2,1),98:(.48,0),109:(1.95,0)}
ax.set(xlim=(-.4,2.45),ylim=(-.68,1.66))
for r in ee.itertuples():
    a,b0=np.array([pos[r.a],pos[r.b]]).T
    ax.plot(a,b0,color=ORANGE if r.same_height else '#879BA9',lw=1.8 if r.same_height else .85,ls='-' if r.same_height else (0,(3,1.8)),zorder=0)
for i,(x,y) in pos.items():
    col,m=by(i)
    ax.scatter(x,y,s=214 if m=='o' else 202,marker=m,c=col,edgecolors=WHITE,lw=.45,zorder=3)
    ax.text(x,y,i,color=WHITE,weight='bold',fontsize=7.35 if i<100 else 6.7,ha='center',va='center',zorder=4)
ax.text(1,1.46,'−75 µm',color=BLUE,fontsize=7.2,ha='center',va='center')
ax.text(1,-.46,'−125 µm',color=TEAL,fontsize=7.2,ha='center',va='center')
label(fig,164,100,'1 of 5 edges retained',7.15,ORANGE,ha='center')
ax=box(fig,260,19,109,64,grid='y')
for family,lab,marker,color,ls in [('Z1V','Opposite','o',BLUE,'-'),('Z2_NE','Adjacent','s',TEAL,'--')]:
    t=c.loc[c.family==family]
    ax.plot(t.planes,t.retained,c=color,marker=marker,ls=ls,lw=1,ms=3.4,label=lab)
ax.set(xlim=(.85,4.15),ylim=(0,1650),xticks=[1,2,3,4],yticks=[0,500,1000,1500],yticklabels=['0','500','1,000','1,500'],ylabel='Retained edges',xlabel='Heights per family')
ax.legend(loc='upper right')
panel(fig,1,115,'d','Same-height crossings after routing')
panel(fig,231,115,'e','Fixed proxy score')
ax=box(fig,51,135,169,68,grid='x')
picks=['Base','Family','SA11','Joint','V']
labels=['Baseline','By family','Annealed','Joint','Variable R']
sizes=b.loc[picks,'crossings'].to_numpy()
y=np.arange(5)
ax.barh(y,sizes,height=.58,color=['#9BAFBC','#668CA6',BLUE,'#3E837F',TEAL],zorder=2)
ax.set(yticks=y,yticklabels=labels,ylim=(4.58,-.58),xlim=(0,15400),xticks=[0,4000,8000,12000],
       xticklabels=['0','4,000','8,000','12,000'],xlabel='Crossings per board')
ax.tick_params(axis='y',length=0,pad=4)
for k,v in enumerate(sizes):
    ax.text(v+300,k,f'{v:,}',va='center',fontsize=7.25,color=INK)
label(fig,307,130,'Labels give routed links',7,GREY,ha='center')
ax=box(fig,265,139,105,64,grid='y')
s=b.loc[['SA11','SA23','SA37','SA51']]
assert s.chord_proxy.nunique()==1
ax.set(ylim=(2180,3770),xlim=(-.55,3.55),xticks=[0,1,2,3],xticklabels=s.seed.astype(int),yticks=[2500,3000,3500],yticklabels=['2,500','3,000','3,500'],ylabel='Crossings',xlabel='Annealing seed')
for i,r in enumerate(s.itertuples()):
    full=r.connected==1024
    ax.scatter(i,r.crossings,c=TEAL if full else WHITE,marker='o' if full else 's',s=24,lw=1,edgecolors=TEAL if full else ORANGE,zorder=3)
    ax.text(i,r.crossings-150,f'{r.connected:,}',fontsize=6.95,ha='center',va='top',color=TEAL if full else ORANGE)
ax.axhline(s.chord_proxy.iloc[0],c=GREY,ls='--',lw=.8)
ax.text(1.5,2380,'2,273 proxy edges',color=GREY,fontsize=7,ha='center',va='bottom',path_effects=halo(1.9))
export(fig,'Fig2_Topology','Conflict graph, height screening and geometric outcomes on the same netlist.')

