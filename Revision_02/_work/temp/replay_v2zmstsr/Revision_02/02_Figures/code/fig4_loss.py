"""Price components and empirical distributions. Only panels c–d change the selection objective."""
from style import *
df=table('board_metrics.csv').query("scope == 'fund'").set_index('board').loc[list(BS)]
ch=table('channel_comparison.csv')
sen=table('O2_scenario_rank.csv').sort_values('delta_peak_db')
r610=table('channels_610_741.csv').query("route_id == 610").set_index('board')
assert (ch.O0_lt_V_lt_Z8204==1).sum()==698 and len(sen)==22
fig=start(258)
panel(fig,1,1,'a','Predicted loss components')
colors=['#D9E5EB','#95ADBE','#385670','#FFFFFF']
titles=['Propagation','Planar bends','Height changes','Crossings']
ar=[Patch(facecolor=c,edgecolor=INK,lw=.48,hatch='////'if i==3 else None)for i,c in enumerate(colors)]
mpl.rcParams['hatch.linewidth']=.5
legend(fig,9,15,ar,titles,ncol=2,handlelength=1.6,columnspacing=1.9)
a=box(fig,42,45,138,58,grid='x')
idx=np.arange(3)[::-1]
a.set(yticks=idx,yticklabels=BN[:3],xticks=[0,.3,.6,.9,1.2],xlim=(0,1.365),ylim=(-.45,2.45))
a.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{x:g}'))
a.set_xlabel('Mean loss per channel (dB)')
for s,c in zip(a.get_yticklabels(),BC):s.set_color(c);s.set_weight('bold')
a.tick_params(axis='y',length=0,pad=4)
a.spines['left'].set_visible(False)
left=np.zeros(3)
for i,keys in enumerate([['propagation_db'],['planar_bend_db'],['vertical_transition_db','skew_turn_db','through_ramp_db','long_ramp_db'],['crossing_db']]):
    z=df[keys].sum(axis=1).values[:3]
    for k,(y,w) in enumerate(zip(idx,z)):
        if w>1e-10:a.barh(y,w,.56,left=left[k],color=colors[i],edgecolor=INK,lw=.44,hatch='////'if i==3 else None)
    left+=z
assert np.allclose(left,df['mean_db'].values[:3],rtol=0,atol=1e-11)
panel(fig,194,1,'b','Loss across 1,024 channels')
legend(fig,193,15,boardlines(),BN[:3],ncol=3,columnspacing=1.0,handlelength=1.65)
b=box(fig,232,37,138,66,grid='y')
for i,n in enumerate(BS[:3]):
    v=np.sort(ch[n+'_db'].values)
    b.step(v,np.arange(len(v),0,-1),where='pre',c=BC[i],ls=LS[i],lw=1.38,zorder=4-i)
    b.plot(v[-1],1,marker=SYM[i],c=BC[i],ms=3.7,clip_on=False,zorder=5)
b.set(xlim=(0,3.2),yscale='log',ylim=(1,1340),xticks=[0,.5,1,1.5,2,2.5,3],yticks=[1,10,100,1024])
b.yaxis.set_minor_locator(NullLocator());b.set_yticklabels(['1','10','100','1,024'])
b.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:f'{x:g}'))
b.set(xlabel='Loss threshold (dB)',ylabel='Channels at or above')

ax=box(fig,0,0,376,258,True);ax.set(xlim=(0,376),ylim=(258,0))
ax.plot([2,374],[132,132],lw=.65,c=GRID)
panel(fig,1,139,'c','Route choice for channel 610')
cc=box(fig,29,171,151,62,grid='y')
cc.set(xlim=(0,216),ylim=(170,589),xticks=[0,50,100,150,200],yticks=[225,325,425,525])
cc.set(xlabel='Path length from the input (mm)',ylabel='z (µm)')
for i in (2,3):
    n=BS[i]
    z=trace(route_at(n,610),.06)
    assert abs(z[-1,3]-r610.loc[n,'length_mm'])<.00001
    cc.plot(z[:,3],z[:,2]*1000,c=BC[i],lw=1.5,ls=LS[i])
    cc.plot(z[-1,3],z[-1,2]*1000,marker=SYM[i],ms=3.55,mec=WHITE,mew=.4,c=BC[i])
legend(fig,4,153,[swatch(BC[i],LS[i],w=1.45)for i in (2,3)],
       [BN[i]+'  %.3f dB'%r610.loc[BS[i],'total_db']for i in (2,3)],ncol=2,columnspacing=1.2,handlelength=1.85)
cc.text(129,280,'3 changes',fontsize=7.1,c=TEAL,weight='bold')
cc.text(107,542,'4 changes',fontsize=7.1,c=PURPLE,weight='bold')
panel(fig,194,139,'d','Peak-first minus Compact')
mk=[swatch(INK,'none',m='o',ms=3.6),swatch(GREY,'none',m='s',ms=3.6,mfc=WHITE),swatch(PURPLE,'none',m='D',ms=4)]
legend(fig,212,153,mk,['Peak','Mean','Nominal peak'],ncol=3,columnspacing=1.0)
dd=box(fig,228,171,142,62,grid='y')
dd.set(ylim=(-70,73),xlim=(.3,22.7),yticks=[-60,-30,0,30,60],xticks=[1,6,11,16,22])
dd.set(xlabel='Setting ranked by peak difference',ylabel='Difference (mdB)')
dd.axhline(0,c=GREY,lw=.65)
for i,r in enumerate(sen.itertuples(),1):
    p=1000*r.delta_peak_db;m=1000*r.delta_mean_db
    dd.plot(i,p,marker='D'if r.profile=='v3'else'o',ms=4.2 if r.profile=='v3'else 3,c=PURPLE if r.profile=='v3'else INK,zorder=5)
    dd.plot(i,m,marker='s',ms=3,c=GREY,mfc='white',mew=.65,zorder=4)
assert (sen.iloc[-2:].worst_id==421).all() and sen.iloc[-2:].profile.str.endswith('width_plus').all()
dd.text(16.7,48,'Ch. 421',ha='center',va='center',fontsize=7.12,c=INK,weight='bold',path_effects=halo())
dd.plot([18.8,20.4],[50,59],c=GREY,lw=.55)
dd.text(1.1,40,'11 higher peaks',fontsize=7.12,c=INK,weight='bold')
dd.text(12.1,-53,'22 lower means',fontsize=7.05,c=GREY)
export(fig,'Fig4_loss','Modeled component losses, empirical counts, route selection and sensitivity of the peak')
