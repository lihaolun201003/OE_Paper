"""Grid sensitivity, independent solver checks, whole-channel residuals and peak geometry."""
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
panel(fig,193,135,'d','Worst channel, ID 610')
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
for tag,lab,c,ls in [('Z1778','O0, 3 transitions',BLUE,'--'),('O2','O2, 4 transitions',ORANGE,'-')]:
    t=data('F3_F5_'+tag+'_r610')
    ax.plot(t.s_mm,t.z_mm*1000,lw=1.06,color=c,ls=ls,label=lab,zorder=4 if tag=='Z1778' else 3)
    ax.scatter(t.s_mm.iloc[-1],t.z_mm.iloc[-1]*1000,s=10,c=c,marker='o')
ax.set(xlim=(-3,217),ylim=(196,550),xticks=[0,50,100,150,200],yticks=[225,325,425,525],xlabel='Arc length from input (mm)',ylabel='z (µm)')
legend(fig,207,146,*ax.get_legend_handles_labels(),ncol=2,columnspacing=.95)
export(fig,'FigS3_Numerical_checks','Component grid refinement and residuals in 15 selected continuous propagation cases.')

