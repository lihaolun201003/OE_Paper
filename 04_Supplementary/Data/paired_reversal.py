"""Post-hoc paired test of O0 < V < Z8204. All route data refer to the same port IDs.
Replays registered lookups, counts and table sums without solving for any new route or field.
Requires Python 3.10+, no third-party dependencies. --refresh reads the local raw archives.
"""
from pathlib import Path
from collections import Counter
import json,gzip,csv,io,sys,argparse,math,hashlib
D=Path(__file__).resolve().parent
P=D.parents[1]
O=D.parent/'Optics'
F=P/'02_Figures/data'
PACK=D/'reversal_inputs.json.gz'
BOARDS={'variable_radius':'V','Z8204':'Z8204','Z1778':'O0'}
SCOPE=('fund','guided')
N=1024
RID=range(1,N+1)
EPS=1.e-9
def checked(x,msg):
    if not x:raise ValueError(msg)
def near(a,b,eps=1.e-11):
    checked(abs(float(a)-float(b))<eps,(a,b,eps))
def rows(path):
    with (gzip.open if path.suffix=='.gz' else open)(path,'rt',encoding='utf-8-sig',newline='') as f:
        yield from csv.DictReader(f)
def refresh():
    sys.path.insert(0,str(O)); import optical_sources as src
    index={r['source']:r for r in rows(O/'data/budgets_sources.csv')}
    paths=[src.DB/'library.csv',src.DB/'frozen_crossings.csv',src.V3/'01_geometry_extraction/route_recipes.csv.gz']
    for p in paths:
        checked(hashlib.sha256(p.read_bytes()).hexdigest()==index[src.rel(p)]['sha256'],p)
    prices={};geom={tag:{} for tag in BOARDS.values()}; crosses={}
    def charge(r):
        out={}
        for s in SCOPE:
            vals=[float(r[s+t]) for t in ['_lo_db','_db','_hi_db']]
            checked(vals[0]<=vals[1]<=vals[2],r['id'])
            out[s]=vals
        return out
    for r in rows(paths[0]):prices[r['id']]=charge(r)
    for r in rows(paths[1]):
        if r['board']=='variable_radius':
            k=r['id']
            checked(k not in prices,k)
            prices[k]=charge(r)
            crosses[r['route_id']]=(k,int(r['events']),r['route_hash'])
    checked(len(crosses)==N,'V lookup')
    used=set()
    for r in rows(paths[2]):
        if r['board'] not in BOARDS:continue
        i=r['route_id'];b=BOARDS[r['board']]
        checked(i not in geom[b],i)
        parts=json.loads(r['planar_ids'])+json.loads(r['vertical_ids'])+[item[1] for item in json.loads(r['special'])]
        events=0
        if b=='V':
            k,events,h=crosses[i]
            checked(h==r['route_hash'],(b,i,'frozen hash'))
            parts.append(k)
        used.update(parts)
        geom[b][i]=[r['route_hash'],float(r['length_mm']),int(r['lifts']),events,parts]
    checked(sum(g[3] for g in geom['V'].values())==2532,'V events')
    pack={'geometry':geom,'prices':{k:prices[k] for k in sorted(used)}}
    PACK.write_bytes(gzip.compress(json.dumps(pack,sort_keys=True,separators=(',',':')).encode(),mtime=0))

def output(path,records,write):
    f=io.StringIO();w=csv.DictWriter(f,fieldnames=records[0].keys(),lineterminator='\n')
    w.writeheader();w.writerows(records)
    content=f.getvalue().encode('utf-8-sig')
    if write:path.write_bytes(gzip.compress(content,mtime=0) if path.suffix=='.gz' else content)
    else:
        buf=path.read_bytes()
        if path.suffix=='.gz':buf=gzip.decompress(buf)
        checked(content==buf,path)
def summarize(write):
    data=json.loads(gzip.decompress(PACK.read_bytes()))
    geom=data['geometry'];prices=data['prices']
    tab={(BOARDS.get(t['board'],t['board']),t['scope'],int(t['route_id'])):t for t in rows(F/'F5_F6_channels.csv.gz')
         if t['board'] in ('O0','variable_radius','Z8204')}
    check={(BOARDS.get(t['board'],t['board']),t['scope'],int(t['route_id'])):t for t in rows(O/'data/v3_route_totals.csv')
           if t['board'] in ('Z1778','variable_radius','Z8204')}
    checked(len(tab)==len(check)==6*N,'budget length')
    ports={int(t['route_id']):t for t in rows(F/'F1_ports.csv')}
    checked(len(ports)==N,'port rows')
    agg={(t['left'],t['right'],t['scope']):t for t in rows(O/'data/v3_contrasts.csv')}
    results=[];summary=[]
    def interval(counts,dp,s):
        lo=[dp];mid=[dp];hi=[dp]
        for k,c in counts.items():
            if c==0:continue
            a,m,b=prices[k][s];lo.append(min(a*c,b*c));hi.append(max(a*c,b*c));mid.append(c*m)
        return math.fsum(lo),math.fsum(mid),math.fsum(hi)
    def sign(x):return 1 if x>EPS else -1 if x<-EPS else 0
    for s in SCOPE:
        boardcounts={b:Counter() for b in BOARDS.values()}
        boardp={b:[] for b in BOARDS.values()}
        for i in RID:
            prop={};tot={};count={};events=0
            z=ports[i]
            row=dict(scope=s,route_id=i,source=z['src'],destination=z['dst'])
            for b in BOARDS.values():
                h,length,lifts,e,parts=geom[b][str(i)]
                key=(b,s,i);t=tab[key]
                checked(t['route_hash']==h and int(t['lifts'])==lifts and int(t['crossing_events'])==e,key)
                near(t['length_mm'],length,1.e-8)
                if b=='V':events=e
                prop[b]=length/200.;count[b]=Counter(parts)
                boardcounts[b].update(count[b]);boardp[b].append(prop[b])
                tot[b]=interval(count[b],prop[b],s)[1]
                near(tot[b],t['total_db']);near(tot[b],check[key]['total_db'])
                row[b+'_lifts']=lifts;row[b+'_loss_db']=f"{tot[b]:.12f}"
            row['V_incident_crossings']=events
            y={}
            for b in ('Z8204','O0'):
                diff=count[b].copy();diff.subtract(count['V'])
                dp=prop[b]-prop['V'];lo,mid,hi=interval(diff,dp,s)
                near(mid,tot[b]-tot['V'])
                checked(lo-1.e-12<=mid<=hi+1.e-12,key)
                y[b]=(lo,mid,hi,abs(dp)*.2)
                for suffix,num in zip(('low','nominal','high'),(lo,mid,hi)):
                    row[b+'_minus_V_'+suffix+'_db']=f'{num:.12f}'
                row[b+'_minus_V_sign']=sign(mid)
            q=y['Z8204'];p=y['O0']
            row['nominal']=int(q[1]>EPS and p[1]<-EPS)
            row['above_50_mdB_each']=int(q[1]>.05 and p[1]<-.05)
            row['all_registered_prices']=int(q[0]>EPS and p[2]<-EPS)
            row['all_prices_and_alpha_004_to_006']=int(q[0]-q[3]>EPS and p[2]+p[3]<-EPS)
            checked(row['all_prices_and_alpha_004_to_006']<=row['all_registered_prices']<=row['nominal'],key)
            results.append(row)
        for b in ('Z8204','O0'):
            diff=boardcounts[b].copy();diff.subtract(boardcounts['V'])
            dp=math.fsum(boardp[b])-math.fsum(boardp['V'])
            lo,mid,hi=[x/N for x in interval(diff,dp,s)]
            r=agg['Z8204','variable_radius',s] if b=='Z8204' else agg['variable_radius','Z1778',s]
            target=[float(r[k]) for k in ('shared_lo_db','difference_db','shared_hi_db')]
            if b=='O0':target=[-t for t in target[::-1]]
            for x,y in zip([lo,mid,hi],target):near(x,y)
    res={(r['scope'],r['route_id']):r for r in results}
    flags=['nominal','above_50_mdB_each','all_registered_prices','all_prices_and_alpha_004_to_006']
    for name,scopes in [('fund',['fund']),('guided',['guided']),('both',list(SCOPE))]:
        for group in ('all','V_zero','V_positive'):
            ids=[i for i in RID if group=='all' or (res['fund',i]['V_incident_crossings']>0)==(group=='V_positive')]
            a=dict(receivers=name,links=group,n=len(ids))
            for tag in flags:a[tag]=sum(all(res[s,i][tag] for s in scopes) for i in ids)
            summary.append(a)
    freq=[]
    for s in SCOPE:
        c=Counter((res[s,i]['Z8204_minus_V_sign'],res[s,i]['O0_minus_V_sign']) for i in RID)
        for u in [-1,0,1]:
            for v in [-1,0,1]:freq.append(dict(scope=s,Z8204_minus_V=u,O0_minus_V=v,channels=c[u,v]))
        checked(sum(c.values())==N,'cross-classification')
    output(D/'reversal_by_route.csv.gz',results,write)
    output(D/'reversal_summary.csv',summary,write)
    output(D/'reversal_counts.csv',freq,write)
    for r in summary:
        if r['links']=='all':print(r)
    print('PASS 6,144 per-route evaluations, all four board intervals and all paired signs.')
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--refresh',action='store_true')
    a=ap.parse_args()
    if a.refresh:refresh()
    summarize(a.refresh)

