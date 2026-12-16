"""Reprice archived matched trials and test whether count ties can explain lower loss.

No optimizer, propagation calculation or network request is run. 
Default mode replays saved per-move ledgers, pairs and conditional price comparisons.
"""
from pathlib import Path
from collections import Counter
import math,sys,json,gzip,csv,hashlib,io,argparse
from bisect import bisect_right
HERE=Path(__file__).resolve().parent
S=HERE.parent
P=S.parent
PACK=HERE/'matched_inputs.json.gz'
sys.path[:0]=[str(S/'Optics'),str(S/'Geometry')]

seeds=[17,41,83]
groups=['G4','variable_radius']
names={'variable_radius':'V','G4':'G4'}
def near(a,b,tol=2e-10):
    assert abs(float(a)-float(b))<tol,(a,b,tol)
def normcsv(rows):
    f=io.StringIO();w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
    w.writeheader();w.writerows(rows)
    return f.getvalue()
def publish(n,t,write):
    target=HERE/n
    if write:target.write_text(t,encoding='utf-8',newline='\n')
    else:assert target.read_text('utf8')==t,n
def percentile(x,f):
    x=sorted(x);a=(len(x)-1)*f;k=math.floor(a)
    return x[k]+(x[k+1]-x[k])*(a-k)

def evaluate(write=False):
    data=json.loads(gzip.decompress(PACK.read_bytes()))
    assert Counter(r['decision'] for r in data['screen'])=={'included':12,'excluded_at_450_um':12}
    publish('trial_scope.csv',normcsv(data['screen']),write)
    native=data['native_db']
    lo=data['curve']['BeamPROP'];base,c=data['curve']['FullWAVE']['coefficients']
    def price(a,w=0):
        assert 5<=a<=90
        if w and abs(a-40)<w:
            h=(a-40+w)/(2*w)
            return (1-h)*price(40-w)+h*price(40+w)
        if a>=40:return base+c*(1/math.sin(math.radians(a))-1)
        knots=lo['knots_deg'];i=min(len(knots)-2,bisect_right(knots,a)-1)
        u=a-knots[i];d3,d2,d1,d0=lo['coefficients_descending'][i]
        return d0+u*(d1+u*(d2+u*d3))
    def scenario(r,w=0,alpha=.05,uniform=False):
        xsum=2*math.fsum(price(a,w)for a in r['angles'])
        if not uniform:xsum+=math.fsum(native-price(r['angles'][i],w) for i in r['applied'])
        return (math.fsum(r['intrinsic'])+(alpha-.05)*r['length_mm']/10+xsum)/1024
    mx=0.;rows=[];limits=[];sensitivity=[]
    for tag in groups:
        a=data['inputs'][tag];n0=a['n0'];bank={int(k):v for k,v in a['moves'].items()}
        costs={k:math.fsum(h['changes'].values())for k,h in bank.items()}
        dn={k:m['delta_n']for k,m in bank.items()}
        assert len(bank)=={'G4':62,'variable_radius':79}[tag]
        # Relax every interaction. Any count-minimizer reaching this count has
        # all negative increments on, all positive increments off and free zero ties.
        nmin=n0+sum(min(0,v)for v in dn.values())
        init=math.fsum(a['base'])
        floor=(init+math.fsum(costs[k] for k in bank if dn[k]<0 or (dn[k]==0 and costs[k]<0)))/1024
        relaxed=(init+math.fsum(min(0,k)for k in costs.values()))/1024
        # Independent second method. At each integer event count keep the lowest
        # attainable *accounting* value of subsets. No physical feasibility inferred.
        by_count={n0:init}
        for k in sorted(bank):
            updated=by_count.copy()
            for count,db in by_count.items():
                key=count+dn[k]
                updated[key]=min(updated.get(key,math.inf),db+costs[k])
            by_count=updated
        assert nmin==min(by_count)
        near(by_count[nmin]/1024,floor,2e-12)
        near(min(by_count.values())/1024,relaxed,2e-12)
        rec={(r['arm'],r['seed']):r for r in a['records']}
        assert len(rec)==6
        for r in a['records']:
            picked=set(r['ids'])
            assert picked.issubset(bank) and n0+sum(dn[k]for k in picked)==r['events']==len(r['angles'])
            v=a['base'].copy()
            for k in sorted(picked):
                for x,cost in bank[k]['changes'].items():v[int(x)-1]+=cost
            diff=max(abs(x-y)for x,y in zip(v,r['price_by_route']))
            assert diff<2e-10
            mx=max(mx,diff)
            avg=math.fsum(v)/1024
            near(avg,r['mean_db']);near(avg,r['archived_mean']);near(avg,scenario(r))
            near(max(v),r['peak_db']);near(percentile(v,.95),r['p95_db'])
            if r['arm']=='A':
                assert r['events']==nmin and avg>=floor-1e-12
                assert all(dn[k]<=0 for k in picked) and all(dn[k]>=0 for k in set(bank)-picked)
            else:assert r['events']>nmin and relaxed-1e-12<=avg<floor
        gaps=[]
        for seed in seeds:
            ra=rec['A',seed];rb=rec['B',seed]
            delta=rb['mean_db']-ra['mean_db']
            gaps.append(floor-rb['mean_db'])
            stress=[]
            for w in (0,2,5):
                for alpha in (.03,.05,.07):
                    z=scenario(rb,w,alpha)-scenario(ra,w,alpha)
                    stress.append(z)
                    sensitivity.append(dict(layout=names[tag],seed=seed,bridge_halfwidth_deg=w,alpha_db_cm=alpha,B_minus_A_db=f'{z:.12f}'))
            uniform=scenario(rb,uniform=True)-scenario(ra,uniform=True)
            assert max(stress)<0 and uniform<0
            rows.append(dict(layout=names[tag],seed=seed,options=len(bank),steps_per_arm=768,
                  events_A=ra['events'],events_B=rb['events'],lifts_A=ra['lifts'],lifts_B=rb['lifts'],
                  mean_A_db=f"{ra['mean_db']:.12f}",mean_B_db=f"{rb['mean_db']:.12f}",
                  B_minus_A_mdB=f'{1000*delta:.9f}',B_minus_A_db=f'{delta:.12f}',
                  count_tie_floor_db=f'{floor:.12f}',floor_minus_B_mdB=f'{1000*gaps[-1]:.9f}',
                  B_minus_A_uniform_angle_db=f'{uniform:.12f}',bridge_min_db=f'{min(stress):.12f}',bridge_max_db=f'{max(stress):.12f}'))
        limits.append(dict(layout=names[tag],base_events=n0,moves=len(bank),negative_dn=sum(x<0 for x in dn.values()),
               zero_dn=sum(x==0 for x in dn.values()),positive_dn=sum(x>0 for x in dn.values()),
               min_events=nmin,count_tie_loss_floor_db=f'{floor:.12f}',minimum_separation_mdB=f'{1000*min(gaps):.9f}'))
    for name,items in (('pairs.csv',rows),('tie_check.csv',limits),('sensitivity.csv',sensitivity)):
        publish(name,normcsv(items),write)
    print('PASS | six matched historical pairs, 12288 included route costs, max absolute replay error %.3g dB, 54 sensitivity checks.'%mx)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true',help='Rewrite only derived CSV summaries from the compact archive.')
    opts=p.parse_args()

    evaluate(opts.write)



