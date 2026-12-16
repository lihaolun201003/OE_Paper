"""Fundamental-receiver budgets, channel distributions, finite frontier and stress tests."""
from style import *
mpl.rcParams['hatch.linewidth']=.45
f=data('F6_summary').set_index('board')
ch=data('F5_F6_channels.csv.gz').query('scope=="fund"')
sc=data('F6_scenarios').query('board=="O2"')
front=data('F6_frontier').sort_values('lifts')
assert len(sc)==22 and len(front)==38 and set(front.gap)=={0}
fig=start(259)
panel(fig,1,0,'a','Mean loss by mechanism')
panel(fig,192,0,'b','Channel distributions')
names=['variable_radius','Z8204','O0','O2'];tags=['V','Z8204','O0','O2']
ax=box(fig,29,37,147,68,grid='y')
s=f.loc[names].copy()
s['all_transition_db']=s.vertical_transition_db+s.spatial_db
x=np.arange(len(s));b=np.zeros(len(s))
pa=[]
for col,c,h in [('propagation_db',NAVY,None),('planar_bend_db','#A4C6D8',None),('all_transition_db','#D88827','///'),('crossing_db',PURPLE,'...')]:
    y=s[col].to_numpy()
    ax.bar(x,y,width=.59,bottom=b,color=c,edgecolor=WHITE,lw=.12,hatch=h)
    pa.append(Patch(facecolor=c,edgecolor=WHITE,lw=.08,hatch=h))
    b+=y
assert np.allclose(b,s.mean_db,atol=1e-10,rtol=0)
for i,v in enumerate(b):ax.text(i,v+.055,f'{v:.3f}',ha='center',va='bottom',fontsize=7.15)
ax.set(xlim=(-.57,3.57),ylim=(0,1.56),xticks=x,xticklabels=tags,yticks=[0,.5,1,1.5],ylabel='Mean loss (dB)')
legend(fig,20,12,pa,['Propagation','Planar bends','Transitions','Crossings'],2,handlelength=1.25,columnspacing=1.9,labelspacing=.32)
ax=box(fig,222,32,149,73,grid='y')
art=[]
for k,(board,c,ls) in enumerate([('variable_radius',BLUE,'--'),('Z8204',ORANGE,'-'),('O0',TEAL,'-.')]):
    y=ch.loc[ch.board==board,'total_db'].sort_values().to_numpy()
    assert len(y)==1024
    ax.step(np.r_[0,y],np.r_[0,np.arange(1,1025)/10.24],where='post',lw=1.1,color=c,ls=ls)
    ax.scatter(f.loc[board,'p95_db'],95,marker='s',s=11,fc=c,ec=WHITE,lw=.35,zorder=5)
    ax.scatter(f.loc[board,'max_db'],100,marker='o',s=12,fc=WHITE,ec=c,lw=.78,zorder=4)
    art.append(swatch(c,ls))
ax.set(xlim=(0,3.16),ylim=(0,106),yticks=[0,25,50,75,100],xticks=[0,1,2,3],xlabel='Channel loss (dB)',ylabel='Cumulative share (%)')
legend(fig,224,12,art,tags[:3],ncol=3,columnspacing=1.5)
ax.legend([swatch(GREY,'None','s'),swatch(GREY,'None','o',mfc=WHITE)],['95th percentile','Maximum'],loc='lower right')
panel(fig,1,134,'c','Mean loss versus transition cap')
panel(fig,192,134,'d','O2 relative to O0')
ax=box(fig,35,158,140,76,grid='y')
ax.step(front.lifts,front.mean_db,where='post',c=TEAL,lw=.85)
ax.scatter(front.lifts,front.mean_db,s=6,marker='o',c=TEAL,ec=WHITE,lw=.22,zorder=3)
ax.set(xlim=(1776,1817),ylim=(.79296,.79597),xticks=[1778,1790,1802,1815],xticklabels=['1,778','1,790','1,802','1,815'],
       yticks=[.793,.794,.795],yticklabels=['0.793','0.794','0.795'],xlabel='Allowed transitions per board',ylabel='Minimum mean loss (dB)')
for name,pos in [('O1',(1782,.79559)),('O3',(1810,.79357))]:
    r=f.loc[name]
    ax.scatter(r.lifts,r.mean_db,s=19,c=NAVY,ec=WHITE,lw=.38,zorder=6)
    ax.annotate(name,(r.lifts,r.mean_db),pos,color=NAVY,ha='left',va='center',fontweight='bold',fontsize=7.4,arrowprops=dict(arrowstyle='-',color=GREY,lw=.58))
ax.text(1815,.79558,'38 exact budgets',fontsize=7.05,color=GREY,ha='right',va='center')
ax=box(fig,222,158,149,76,grid='y')
ax.set(xlim=(.3,22.7),ylim=(-75,74),xticks=[1,5,11,16,22],yticks=[-60,-30,0,30,60],
       xlabel='Model case, ordered by peak change',ylabel='Change in loss (mdB)')
sc=sc.sort_values('delta_peak_db').reset_index(drop=True)
assert (sc.delta_mean_db<0).all() and sum(sc.delta_peak_db<0)==11
assert sc.loc[10,'profile']=='v3'
xx=sc.index+1
ax.bar(xx,sc.delta_peak_db*1000,color=np.where(sc.delta_peak_db<0,TEAL,ORANGE),width=.71,edgecolor='none',zorder=2)
ax.axhline(0,color=INK,lw=.55,zorder=2)
ax.scatter(xx,sc.delta_mean_db*1000,facecolors=NAVY,edgecolors=WHITE,marker='o',s=12,lw=.42,zorder=4)
legend(fig,211,142,[Patch(color=TEAL),Patch(color=ORANGE),swatch(NAVY,'None','o')],['Peak lower','Peak higher','Mean'],3,handlelength=1.05,columnspacing=1.)
ax.annotate('Nominal',(11,sc.loc[10,'delta_peak_db']*1000),(13,-50),ha='left',va='center',fontsize=7.15,color=INK,arrowprops=dict(arrowstyle='-',lw=.6,color=INK,shrinkA=1,shrinkB=1.3))
ax.text(1.1,46,'11 lower peaks',fontsize=7.1,color=TEAL,va='center',ha='left')
ax.text(1.1,25,'11 higher peaks',fontsize=7.1,color=ORANGE,va='center',ha='left')
export(fig,'Fig6_Optical_tradeoffs','Mode-zero loss, transition limits and sensitivity to 22 common model choices.')



