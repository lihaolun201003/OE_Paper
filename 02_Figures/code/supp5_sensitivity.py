"""Common-component stress ranges and a separate complete-case sensitivity diagnostic."""
from style import *
q=P.parent/'04_Supplementary'
support=pd.read_csv(q/'Optics'/'data'/'v3_contrasts.csv')
cc=pd.read_csv(q/'Data'/'partial_coverage_paired.csv')
known=cc.delta_if_complete_db.dropna()
assert len(known)==1011 and cc.missing_key.notna().sum()==13
fig=start(239)
panel(fig,1,0,'a','Common v3 reference')
panel(fig,187,0,'b','Fixed transition budget')
def interval(ax,left,right,invert=False):
    v=support[(support.left==left)&(support.right==right)&(support.scope=='fund')]
    assert len(v)==1
    z=v[['shared_lo_db','difference_db','shared_hi_db']].values[0]
    if invert:z=-z[::-1]
    return z
a=box(fig,46,17,126,70,grid='x')
b=box(fig,224,17,141,70,grid='x')
for ax,names,groups,f,limits,ticks in [
 (a,['Z8204 − V','Z2177 − V','O0 − V'],[('Z8204','variable_radius'),('variable_radius','Z2177',True),('variable_radius','Z1778',True)],1,(-.408,.404),[-.4,-.2,0,.2,.4]),
 (b,['O1 − O0','O2 − O0','E2 − O0','R4 − O0'],[(u,'O0') for u in ['O1','O2','E2','R4']],1000,(-17.5,4),[-16,-12,-8,-4,0,4])]:
    for j,pr in enumerate(groups):
        lo,m,hi=interval(ax,*pr)*f
        assert lo<=m<=hi
        c=TEAL if hi<0 else ORANGE if lo>0 else NAVY
        ax.plot([lo,hi],[j,j],lw=1.25,c=c)
        ax.vlines([lo,hi],j-.125,j+.125,lw=.8,color=c)
        ax.scatter(m,j,s=26,marker='D' if lo<0<hi else 'o',color=c,edgecolor=WHITE,lw=.5,zorder=3)
    ax.axvline(0,c=GREY,lw=.65,ls=(0,(3,2)))
    ax.tick_params(axis='y',length=0,pad=3)
    ax.spines['left'].set_visible(False)
    ax.set(yticks=np.arange(len(names)),yticklabels=names,xlim=limits,xticks=ticks,ylim=(len(names)-.5,-.5),
           xlabel='Mean difference ('+('dB' if f==1 else 'mdB')+')')
    if f==1:ax.set_xticklabels(['−0.4','−0.2','0','0.2','0.4'])
panel(fig,1,119,'c','Post hoc test, 1,011 pairs')
panel(fig,187,119,'d','Post hoc test, channel 426')
c=box(fig,30,139,141,75,grid='y')
kk=np.sort(known.values)
assert np.isclose(kk[0],cc.loc[cc.route_id==426,'delta_if_complete_db'].iloc[0])
ii=np.arange(1,len(kk)+1)
c.plot(ii,kk,lw=1.1,color=NAVY)
c.set(ylim=(-1.04,.47),yticks=[-1,-.5,0,.4],xlim=(-18,1030),xticks=[1,250,500,750,1011],
    xticklabels=['1','250','500','750','1,011'],xlabel='Rank among paired routes',ylabel='LA minus V (dB)')
c.scatter([1],[kk[0]],s=16,c=ORANGE,zorder=4,lw=.4,edgecolor=WHITE)
c.annotate('426',(1,kk[0]),(157,-.8),ha='left',va='center',fontsize=7.3,arrowprops=dict(arrowstyle='-',lw=.6,color=GREY))
c.text(1000,-.42,'279 lower, 218 higher',color=INK,ha='right',va='center',fontsize=7.15)
c.text(1000,-.7,'514 tied',color=GREY,ha='right',va='center',fontsize=7.05)
x=data('F4_angle')
e=data('F4_legacy_events.csv.gz')
e=e[(e.route_a==426)|(e.route_b==426)]
d=box(fig,217,139,151,75,grid='y')
tot=[]
for lab,ink,sym in [('V',BLUE,'o'),('LA',ORANGE,'s')]:
    t=e.loc[e.board==lab,'angle_deg'].sort_values().to_numpy()
    loss=np.interp(t,x.angle_deg,x.through_db)
    idx=np.arange(1,len(t)+1)
    cum=np.cumsum(loss)
    d.step(np.r_[0,idx],np.r_[0,cum],where='post',lw=.9,c=ink)
    d.scatter(idx,cum,s=13,c=ink,marker=sym,lw=.32,edgecolor=WHITE,zorder=3)
    pos=(6.55,cum[-1]) if lab=='V' else (14,cum[-1]+.185)
    d.text(*pos,lab+', '+str(len(t))+' events',ha='left' if lab=='V' else 'right',va='center',c=ink,fontsize=7.35)
    tot.append(cum[-1])
d.set(xlim=(-.15,16.52),ylim=(-.01,1.34),xticks=[0,4,8,12,16],yticks=[0,.4,.8,1.2],
      xlabel='Events in order of increasing angle',ylabel='Accumulated loss (dB)')
assert np.isclose(tot[1]-tot[0],kk[0])
export(fig,'FigS5_Model_sensitivity','Shared-price extrema for frozen v3 layouts and a separate partial-coverage test for the historical layouts.')

