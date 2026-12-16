"""One point per fixed connection. Analytical sign test on v3 prices, no resampling."""
from style import *
s=P.parent/'04_Supplementary'/'Data'
records=pd.read_csv(s/'reversal_by_route.csv.gz',float_precision='round_trip')
fund=records.query('scope=="fund"').set_index('route_id')
guided=records.query('scope=="guided"').set_index('route_id')
x=fund.Z8204_minus_V_nominal_db
y=fund.O0_minus_V_nominal_db
good=fund.nominal.astype(bool)
assert good.sum()==698 and all(good==((x>1e-9)&(y<-1e-9)))
fig=start(188)
panel(fig,2,1,'a','Same connection, two comparisons')
panel(fig,207,1,'b','Channels retaining both signs')
a=box(fig,34,24,163,134,grid='both')
a.set(xlim=(-.87,1.73),ylim=(-1.26,.41),xticks=[-.5,0,.5,1,1.5],yticks=[-1.2,-.9,-.6,-.3,0,.3],
      xlabel='Z8204 minus V (dB)',ylabel='O0 minus V (dB)')
a.plot([0,0],[-1.26,.41],lw=.7,c=GREY,zorder=2)
a.plot([-.87,1.73],[0,0],lw=.7,c=GREY,zorder=2)
a.scatter(x[~good],y[~good],s=5.5,marker='o',facecolors='none',edgecolors=GREY,alpha=.75,linewidths=.48)
a.scatter(x[good],y[good],s=5,marker='o',c=TEAL,alpha=.68,lw=0)
for i,px,py in [(741,1.22,-.68),(426,-.56,-1.03)]:
    a.plot(x[i],y[i],marker='D',ms=4.7,color=ORANGE,mec='white',mew=.65,zorder=5)
    a.annotate(str(i),(x[i],y[i]),(px,py),ha='center',va='center',fontsize=7.3,fontweight='bold',
               arrowprops=dict(arrowstyle='-',color=INK,shrinkA=1,shrinkB=3,lw=.6),path_effects=halo(1.8),zorder=6)
a.text(1.65,-1.10,'698 channels',c=TEAL,ha='right',va='center',fontsize=7.4,fontweight='bold',path_effects=halo(2.0))
a=box(fig,239,24,131,134,grid='y')
a.set(xlim=(-.01,.71),ylim=(-18,842),xticks=[0,.2,.4,.6],yticks=[0,200,400,600,800],
      xlabel='Required margin (dB)',ylabel='Number of channels')
def draw(d,robust,c,ls,label):
    l='low' if robust else 'nominal';r='high' if robust else 'nominal'
    m=np.minimum(d['Z8204_minus_V_'+l+'_db'],-d['O0_minus_V_'+r+'_db'])
    m=np.sort(m[m>1e-9])
    assert len(m)==d['all_registered_prices' if robust else 'nominal'].sum()
    a.step(np.r_[0,m,.71],np.r_[len(m),np.arange(len(m)-1,-1,-1),0],where='post',c=c,ls=ls,lw=1.05,label=label)
draw(guided,False,ORANGE,(0,(3.5,2.0)),'Three modes')
draw(fund,False,BLUE,'-','Mode 0')
draw(fund,True,INK,(0,(1.9,1.45)),'Mode 0, lower bound')
a.legend(loc='upper right',bbox_to_anchor=(1.015,1.008),fontsize=7,handlelength=1.65)
export(fig,'FigS6_Paired_channels','Simultaneous change of sign and common-price sensitivity by fixed port pair')

