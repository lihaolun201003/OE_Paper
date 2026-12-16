"""Grid sensitivity, independent solver checks, whole-channel residuals and repeat checks."""
from style import *
src=P.parent/'04_Supplementary/Optics/data'
g=pd.read_csv(src/'grid_components.csv').query('scope=="fund" and priority==True')
f=pd.read_csv(src/'whole_route_checks.csv')
w=data('F4_fullwave_file').query('full_y==False')
assert len(w)==12 and len(g)==49
fig=start(259)
panel(fig,1,0,'a','Spatial device checks')
panel(fig,193,0,'b','Local FullWAVE checks')
ax=box(fig,35,32,141,72,grid='y')
ax.set_yscale('log')
for key,lab,c,m in [('MF_db','M to F',BLUE,'o'),('FU_db','F to U',TEAL,'s'),('fft_difference_db','FFT check',ORANGE,'^')]:
    y=g[key].sort_values().to_numpy()*1000
    assert len(y)==49 and np.all(np.isfinite(y))
    ax.plot(np.arange(1,50),y,label=lab,c=c,lw=.8,marker=m,ms=2.1,markevery=2,solid_capstyle='round')
ax.axhline(5,ls='--',c=GREY,lw=.7)
ax.text(3.,8.9,'5 mdB',ha='left',fontsize=7.05,color=GREY)
ax.set(xlim=(0,50),ylim=(.0002,80),xticks=[1,10,20,30,40,49],yticks=[.001,.01,.1,1,10],
       yticklabels=['0.001','0.01','0.1','1','10'],xlabel='Rank within each comparison',ylabel='Absolute change (mdB)')
ax.yaxis.set_minor_locator(NullLocator())
legend(fig,16,13,*ax.get_legend_handles_labels(),ncol=3,columnspacing=1.)
ax=box(fig,223,32,147,72,grid='y')
for ang,c,m in [(40,ORANGE,'s'),(60,BLUE,'o'),(90,TEAL,'^')]:
    t=w.query('angle_deg==@ang').sort_values('grid_um')
    ax.plot(t.grid_um,t.relative_db*1000,marker=m,c=c,lw=.96,ms=3.05,label=f'{ang}°')
ax.set(xlim=(.25,.11),ylim=(0,84),yticks=[0,20,40,60,80],xticks=[.24,.18,.15,.12],
       xlabel='Grid spacing (µm)',ylabel='Excess loss (mdB)')
legend(fig,230,13,*ax.get_legend_handles_labels(),ncol=3,columnspacing=1.6)
panel(fig,1,135,'c','Whole path minus component sum')
panel(fig,193,135,'d','Repeated whole-path checks')
ax=box(fig,35,165,141,70,grid='y')
t=f.pivot(index=['board','route_id','tier'],columns='scope',values='difference_db').reset_index()
assert len(t)==15 and len(t.drop_duplicates(['board','route_id']))==11
t=t.sort_values('fund').reset_index(drop=True)
for i,r in t.iterrows():
    ax.plot([i+1,i+1],[r.fund,r.guided],lw=.73,c='#A6B8C4')
ax.scatter(t.index+1,t.fund,c=BLUE,s=14,marker='o',label='Mode 0',zorder=3)
ax.scatter(t.index+1,t.guided,s=14,fc=WHITE,ec=TEAL,lw=.82,marker='s',label='Three modes',zorder=3)
ax.set(xlim=(.3,15.7),ylim=(-.123,.158),yticks=[-.1,-.05,0,.05,.1,.15],xticks=[1,4,7,10,13,15],xlabel='Case rank by mode-0 residual',ylabel='Residual (dB)')
ax.axhline(0,lw=.55,c=INK)
legend(fig,36,146,*ax.get_legend_handles_labels(),ncol=2,columnspacing=1.65)
ax=box(fig,223,165,147,70,grid='y')
f0=f.query('scope == "fund" and board=="Z1778"')
labels=[16,116,118,610]
for i,chan in enumerate(labels):
    v=f0[f0.route_id==chan]
    assert len(v)==2
    m=float(v[v.tier.str.endswith('M')].difference_db.iloc[0])
    q=v[~v.tier.str.endswith('M')].iloc[0]
    ax.plot([i-.115,i+.115],[m,q.difference_db],c='#A6B8C4',lw=.9)
    ax.plot(i-.115,m,marker="o",ms=4,c=NAVY)
    ax.plot(i+.115,q.difference_db,marker='s' if chan!=118 else '^',mfc=WHITE,mew=.8,ms=4.35,c=TEAL if chan!=118 else ORANGE)
ax.axhline(0,c=INK,lw=.55)
ax.set(xlim=(-.5,3.5),ylim=(-.125,.069),yticks=[-.1,-.05,0,.05],xticks=np.arange(4),xticklabels=list(map(str,labels)),xlabel='Channel in the compact layout',ylabel='Mode-0 residual (dB)')
legend(fig,232,146,[swatch(NAVY,'none','o'),swatch(TEAL,'none','s',mfc=WHITE),swatch(ORANGE,'none','^',mfc=WHITE)],['Grid M','Grid F','Grid U'],ncol=3,columnspacing=.95)
export(fig,'FigS4_numerics','Component grid refinement and residuals in 15 selected whole-path propagation cases.')

