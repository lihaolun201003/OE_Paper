"""Isolated v2 experiment. No cost assigned by v3 is used in this figure."""
from style import *
x=data('F4_legacy_events.csv.gz')
assert x.groupby('board').size().to_dict()=={'LA':1296,'V':1266}
fig=start(156)
panel(fig,1,0,'a','Historical crossing weights')
panel(fig,193,0,'b','Change after loss-aware routing')
ax=box(fig,31,27,150,93,grid='y')
ax.set_yscale('log')
for test,color,marker,lab in [(x.angle_deg<40,BLUE,'o','Below 40°'),(x.angle_deg>=40,ORANGE,'s','40° and above')]:
    sub=x.loc[test]
    ax.scatter(sub.angle_deg,sub.sum_directions_db/2,s=4,marker=marker,c=color,edgecolor='none',label=lab,zorder=2)
ax.set(xlim=(3,92),ylim=(.02,.66),xticks=[5,20,40,60,75,90],yticks=[.03,.05,.10,.20,.4],
       yticklabels=['0.03','0.05','0.10','0.20','0.40'],ylabel='Mean loss per arm (dB)',xlabel='Crossing angle (°)')
ax.yaxis.set_minor_locator(NullLocator())
ax.axvline(40,c=GREY,lw=.63,ls='--')
ax.legend(loc='upper right',markerscale=1.8)
ax=box(fig,232,27,137,93,grid='y')
rec=[]
for name in ['V','LA']:
    g=x.loc[x.board==name]
    p=g.angle_deg
    for j,ok in enumerate([p<=10,(p>10)&(p<=20),(p>20)&(p<40),p>=40]):
        t=g.loc[ok]
        rec.append(dict(board=name,band=j,events=len(t),cost=t.sum_directions_db.sum()/1024))
r=pd.DataFrame(rec)
d=r[r.board=='LA'].set_index('band')[['events','cost']]-r[r.board=='V'].set_index('band')[['events','cost']]
assert d.events.sum()==30 and abs(d.cost.sum()+.02027212666967666)<1e-12
ax.bar(range(4),1000*d.cost,width=.61,color=[TEAL,TEAL,'#7798AE','#7798AE'])
ax.axhline(0,lw=.65,c=INK)
ax.set(xlim=(-.56,3.56),ylim=(-10,2.2),xticks=[0,1,2,3],xticklabels=['5–10','10–20','20–40','40–90'],
       yticks=[-10,-8,-6,-4,-2,0,2],ylabel='Change in mean loss (mdB)',xlabel='Angle band (°)')
for i,v in enumerate(d.events):
    ax.text(i,.39,('+' if v>0 else '−')+str(abs(int(v))),ha='center',va='bottom',weight='bold',color=TEAL if v<0 else ORANGE,fontsize=7.4)
ax.text(2.93,-8.0,'LA minus V',ha='right',va='center',fontsize=7.3,color=GREY)
label(fig,227,17,'Labels show changes in event counts',7,GREY)
label(fig,18,151,'v2 only. Each event contributes the losses of both intersecting channels.',7.2,GREY)
export(fig,'FigS2_Legacy','Event weights and angle-binned contributions in the earlier v2 loss-aware study.')

