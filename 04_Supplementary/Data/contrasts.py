"""Offline identities used in the article. No fitting or new propagation runs."""
from pathlib import Path
import pandas as pd
import numpy as np
import math
D=Path(__file__).resolve().parent
fig=D.parents[1]/'02_Figures/data'
s=pd.read_csv(D/'v3_summary.csv').query('scope=="fund"').set_index('board')
o=pd.read_csv(D.parent/'Optics/data/v3_boards.csv').query('scope=="fund"').set_index('board')
for k,r in s.iterrows():
    assert np.allclose(r[['mean_db','max_db','p95_db','median_db']].astype(float),o.loc[k,['mean_db','max_db','p95_db','median_db']].astype(float),rtol=0,atol=1e-8)
v=s.loc['variable_radius']
result=[]
for k in ['Z8204','O0','O2']:
    r=s.loc[k]
    dc=(r.total_m-v.total_m)*100/1024
    dg=sum(r[c]-v[c] for c in ['planar_bend_db','vertical_transition_db','spatial_db'])
    incidence=v.crossings*2/1024
    gap=dg+dc*.05-v.crossing_db
    assert abs(gap-r.mean_db+v.mean_db)<1e-12
    result.append(dict(baseline='V',alternative=k,nonprop_nonX_db=dg,length_delta_cm_per_channel=dc,
                       alpha_db_per_cm=.05,propagation_delta_db=.05*dc,deleted_crossing_term_db=v.crossing_db,
                       break_even_crossing_term_db=dg+.05*dc,
                       baseline_per_arm_db=v.crossing_db/incidence,break_even_per_arm_db=(dg+.05*dc)/incidence,
                       mean_loss_delta_db=gap,mean_relative_change_pct=(r.mean_db/v.mean_db-1)*100,
                       through_relative_change_pct=(r.eta/v.eta-1)*100))
pd.DataFrame(result).to_csv(D/'common_attenuation.csv',index=False)
legacy=pd.read_csv(D/'legacy_summary.csv').set_index('board')
c=legacy.loc['V'];h=legacy.loc['LA']
x=pd.read_csv(fig/'F4_pairs.csv').query('scope=="fund"')
f=pd.read_csv(fig/'F6_scenarios.csv').query('board=="O2"').sort_values('delta_peak_db')
f.insert(0,'rank',np.arange(len(f))+1)
f.to_csv(D/'O2_scenario_rank.csv',index=False)
stats=[
 ('legacy','change in mean loss, dB',h.mean_db-c.mean_db),
 ('legacy','relative decrease in crossing term, %',100*(1-h.crossing_db/c.crossing_db)),
 ('legacy','relative decrease per arm, %',100*(1-h.per_incidence_db/c.per_incidence_db)),
 ('legacy','per-arm decrease needed to break even for crossing term, %',100*(1-c.events/h.events)),
 ('legacy','fraction of crossing saving from <=20 deg, %',100*(c.angle_le20_mean_db-h.angle_le20_mean_db)/(c.crossing_db-h.crossing_db)),
 ('v3','matched mean control excess loss, dB',x.traditional_db.mean()),
 ('v3','matched mean replacement excess loss, dB',x.spatial_db.mean()),
 ('v3','matched mean contrast, dB',x.delta_db.mean()),
 ('v3','matched cases with lower cost',int((x.delta_db<0).sum())),
 ('v3','O2 - O1 mean loss, dB',s.loc['O2','mean_db']-s.loc['O1','mean_db']),
 ('v3','O2 - O0 P99, dB',o.loc['O2','p99_db']-o.loc['O0','p99_db']),
 ('v3','O2 - O0 worst loss, dB',o.loc['O2','max_db']-o.loc['O0','max_db']),
 ('v3','O0 to O2, percent change in mean linear power',100*(s.loc['O2','eta']/s.loc['O0','eta']-1)),
 ('v3','O3 - O1 mean loss, dB',s.loc['O3','mean_db']-s.loc['O1','mean_db']),
 ('v3','O2 - O0 favorable peak cases',sum(f.delta_peak_db<0)),
 ('geometry','Fifty-micron shift at R15, footprint in mm',math.sqrt(.05*(60-.05))),
 ('geometry','Threshold a at R15, mm',15*(math.sqrt(2)-1))]
pd.DataFrame(stats,columns=['model','quantity','value']).to_csv(D/'mechanism_checks.csv',index=False)
print(pd.DataFrame(result).round(7).to_string(index=False))
for a,b,v in stats:print(a,b,round(v,9))

