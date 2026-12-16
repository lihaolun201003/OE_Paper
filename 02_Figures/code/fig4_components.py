"""Native energy flux, crossing lookup, lift library and port-matched controls."""
from style import *
fig=start(255)
panel(fig,1,0,'a','Fundamental mode at 1310 nm')
panel(fig,185,0,'b','Straight-guide crossings')
f=data('F4_mode').pivot(index='y_um',columns='x_um',values='sz_native')
v=f.to_numpy()/f.to_numpy().max()
assert v.shape==(97,97) and v.min()>=0 and v.max()==1
ax=box(fig,29,17,84,84)
ax.set_facecolor(mpl.colormaps['inferno'](0.0))
# One vector cell per native sample, with no filtering, fitting or interpolation.
mesh=ax.pcolormesh(f.columns,f.index,v,cmap='inferno',shading='nearest',antialiased=False,edgecolors='face',linewidth=.035,vmin=0,vmax=1)
ax.add_patch(Rectangle((-3.5,-3.5),7,7,fill=False,ls=(0,(3,1.75)),edgecolor=WHITE,lw=.8))
ax.set(xlim=(-12.125,12.125),ylim=(-12.125,12.125),xticks=[-12,-6,0,6,12],yticks=[-12,-6,0,6,12],xlabel='x (µm)',ylabel='y (µm)',aspect='equal')
ax.text(0,9.65,'7 × 7 µm² core',ha='center',va='center',color=WHITE,fontsize=7)
ca=box(fig,122,17,6.5,84)
bar=fig.colorbar(mesh,cax=ca,ticks=[0,.25,.5,.75,1],format=FuncFormatter(lambda x,_:f'{x:g}'))
bar.ax.set_ylabel('Normalized longitudinal flux',fontsize=7.2)
bar.outline.set_linewidth(.4)
bar.solids.set_rasterized(False)
bar.solids.set_edgecolor('face')
ax=box(fig,217,18,151,83,grid='y')
x=data('F4_angle')
ax.set_yscale('log')
q=np.unique(np.r_[x.angle_deg,np.linspace(5,90,1200)])
ax.plot(q,np.interp(q,x.angle_deg,x.through_db),lw=1,c=BLUE)
ax.scatter(x.angle_deg,x.through_db,s=4.2,c=BLUE,edgecolor='none')
fw=data('F4_fullwave_file').query('grid_um==0.12 and full_y==False')
ax.scatter(fw.angle_deg,fw.relative_db,marker='s',s=12,c=WHITE,edgecolors=ORANGE,lw=.78,zorder=3)
ax.set(xlim=(3,92),ylim=(.008,.7),xticks=[5,20,40,60,75,90],yticks=[.01,.03,.1,.3,.6],
       yticklabels=['0.01','0.03','0.1','0.3','0.6'],xlabel='Crossing angle (°)',ylabel='Excess loss (dB)')
ax.yaxis.set_minor_locator(NullLocator())
ax.legend([swatch(BLUE,'-','o',1,2.5),swatch(ORANGE,'None','s',ms=3.6,mfc=WHITE)],
          ['BeamPROP','FullWAVE, 0.12 µm'],loc='upper right')
panel(fig,1,128,'c','Vertical transitions')
panel(fig,185,128,'d','Port-matched turns')
x=data('F4_transition')
ax=box(fig,29,156,141,75,grid='y')
ax.set(xlim=(0,750),ylim=(0,.16),yticks=[0,.04,.08,.12,.16],xticks=[50,150,250,350,450,550,700],
       xlabel='Height change (µm)',ylabel='Excess loss (dB)')
# The two receiver symbols are dodged only on the page (1.75 pt either way).
from matplotlib.transforms import ScaledTranslation
tf=ax.transData+ScaledTranslation(-1.75/72,0,fig.dpi_scale_trans)
tg=ax.transData+ScaledTranslation( 1.75/72,0,fig.dpi_scale_trans)
ax.errorbar(x.height_um,x.fund_db,transform=tf,yerr=[x.fund_db-x.lower_db,x.upper_db-x.fund_db],fmt='none',elinewidth=.7,ecolor=BLUE,capsize=1.35,capthick=.65)
ax.scatter(x.height_um,x.guided_db,transform=tg,s=14,facecolor=WHITE,edgecolors=TEAL,marker='s',lw=.83,zorder=2)
ok=x.loc[x.status!='unconverged']
ax.scatter(ok.height_um,ok.fund_db,transform=tf,s=12,c=BLUE,marker='o',lw=.25,edgecolors=WHITE,zorder=3)
bad=x.loc[x.status=='unconverged']
ax.scatter(bad.height_um,bad.fund_db,transform=tf,marker='^',s=33,c=ORANGE,edgecolor=WHITE,lw=.38,zorder=4)
legend(fig,17,141,[swatch(BLUE,'None','o',ms=3.7),swatch(TEAL,'None','s',mfc=WHITE),swatch(ORANGE,'None','^',ms=4.3)],
       ['Mode 0','Three modes','Unconverged'],3,columnspacing=.8)
t=data('F4_pairs').query('scope=="fund"').sort_values('delta_db').reset_index(drop=True)
ax=box(fig,217,156,154,75,grid='y')
ax.set(xlim=(-.55,10.55),ylim=(-.215,.075),yticks=[-.2,-.15,-.1,-.05,0,.05],xticks=np.arange(11),
       xticklabels=t.route_id.astype(str),xlabel='Channel ID',ylabel='Loss difference (dB)')
ax.tick_params(axis='x',labelsize=6.9)
ax.axhline(0,c=GREY,lw=.7)
for r in t.itertuples():
    i=int(r.Index);c=TEAL if r.delta_db<0 else ORANGE
    ax.plot([i,i],[0,r.delta_db],lw=.75,c=c,zorder=2)
    m='D' if r.family=='E' else 'o'
    bad='unconverged' in (r.nominal_status_left,r.nominal_status_right)
    ax.scatter(i,r.delta_db,s=20,marker=m,facecolor=WHITE if bad else c,edgecolor=c,lw=.78,zorder=4)
legend(fig,213,141,[swatch(GREY,'None','D',ms=3.6),swatch(GREY,'None','o',ms=4.1)],['Skew turn','Ramp through a turn'],2)
ax.text(10.25,-.177,'8 lower, 3 higher',ha='right',va='center',color=GREY,fontsize=7.25)
export(fig,'Fig4_Optical_components','Numerical characterization at 1310 nm, including the native longitudinal flux and matched controls.')

