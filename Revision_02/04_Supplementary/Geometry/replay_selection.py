"""Offline check of the two selectors on the same 9,427 alternatives. Python 3.10+.
Rebuilds both integer bounds and all 24 source memberships from archived records.
The original validators supply the geometric incompatibility witnesses and final
clearance checks. This program checks their use in the proofs. No solver runs.
"""
from pathlib import Path
from itertools import combinations
from collections import Counter,defaultdict
import hashlib,json,gzip,csv,math,sys
if not __debug__:raise RuntimeError('Run without -O')
HERE=Path(__file__).resolve().parent
C=HERE/'Proof'
D=HERE.parent/'Data'
F=HERE.parents[1]/'02_Figures/data'
def raw(p):return gzip.decompress(p.read_bytes()) if p.suffix=='.gz' else p.read_bytes()
def obj(p):return json.loads(raw(p))
def read(p):return list(csv.DictReader(raw(p).decode('utf-8-sig').splitlines()))
def sha(data):return hashlib.sha256(data).hexdigest()
def tag(row):return sha(json.dumps(row,sort_keys=True,separators=(',',':'),allow_nan=False).encode())
def verify():
    pf=obj(C/'geometry_proof.json.gz')
    red=obj(HERE/'reduced_certificate.json')
    assert sha(raw(C/'geometry_proof.json.gz'))==red['proof_sha256']
    cert=obj(C/'optical_bound.json.gz')
    receipt=obj(C/'optical_receipt.json')
    sol=obj(C/'optical_solution.json')
    assert cert['cliques_sha256']==sha((C/'cliques.json.gz').read_bytes())
    assert cert['solution_sha256']==sha((C/'optical_solution.json').read_bytes())
    assert sol['proof_sha256']==red['proof_sha256']
    assert receipt['proof_sha256']==sha((C/'optical_bound.json.gz').read_bytes())
    costs=read(D/'library_costs.csv.gz')
    routes=obj(C/'candidates.json.gz')
    assert len(costs)==len(routes)==pf['unique_routes']==9427
    assert len(set(r['route_hash']for r in costs))==9427
    n=len(routes)
    assert len(pf['domains'])==1024 and len(pf['inputs'])==24
    groups=[];h=[];usd=[];owner=[];q=0
    source=[[None]*1024 for _ in pf['inputs']]
    for i,opts in enumerate(pf['domains']):
        groups.append([])
        for k,opt in enumerate(opts):
            u=routes[q];r=costs[q];groups[-1].append(q);owner.append(i)
            assert (int(r['index']),int(r['route_id']),int(r['variant']))==(q,i+1,k)
            assert u['route_id']==i+1 and tag(u)==r['route_hash']==opt['sha256']
            hj=sum(x['kind']!='flat'for x in u['parts']);h.append(hj)
            assert hj==int(r['lifts'])==opt['lifts']==red['costs'][i][k]
            cj=round(float(r['fund_db'])*10**9);usd.append(cj)
            assert cj==int(r['mean_cost_ndb']) and int(r['unknown'])==0
            assert abs(float(r['fund_db'])-math.fsum(float(r[s])for s in (
                'propagation_db','planar_bend_db','vertical_transition_db','skew_turn_db','through_ramp_db','long_ramp_db','crossing_db')))<1e-10
            for z in opt['sources']:
                assert source[z][i] is None
                source[z][i]=q
            q+=1
    assert q==n and all(None not in row for row in source)
    for a,t in zip(source,pf['inputs']):assert sum(h[x]for x in a)==t['lifts']
    assert [j+1 for j,(x,y)in enumerate(zip(source[0],source[1]))if x!=y]==[741]
    assert (source[1][740],source[0][740])==(7066,7059)
    assert obj(C/'parent_741.json.gz')==routes[7066]
    assert pf['selected_indices']==red['selected']
    choices=[]
    for key,sel,btag in [('O0',pf['selected_indices'],'Z1778'),('O2',sol['selected_indices'],'O2')]:
        pick=[g[m] for g,m in zip(groups,sel)]
        assert len(pick)==1024 and pick==[int(t['index'])for t in costs if t[key+'_selected']=='1']
        assert sum(h[a]for a in pick)==1778
        assert [routes[j]for j in pick]==obj(F/('F5_'+btag+'.json.gz'))
        choices.append(pick)
    geo,opt=choices
    assert sum(a!=b for a,b in zip(geo,source[0]))==204 and geo[740]==source[0][740]
    assert sum(a!=b for a,b in zip(geo,opt))==452
    assert sum(min(h[a]for a in g)for g in groups)==1723
    assert len(pf['rounds'])==1
    witnesses=pf['rounds'][0]['witnesses']
    edges={(groups[i][k],groups[l][m])for i,k,l,m,u,v in witnesses}
    assert len(witnesses)==len(edges)==62871 and all(i<j for i,j in edges)
    for row in source+choices:
        chosen=set(row)
        assert all(a not in chosen or b not in chosen for a,b in edges)
    assert {tuple(it[:4])for it in red['witnesses']}<={tuple(it[:4])for it in witnesses}
    cliques=obj(C/'cliques.json.gz')
    edge_set=set()
    for row in cliques:
        assert row==sorted(set(row))
        edge_set.update((a,b) for a,b in combinations(row,2)if owner[a]!=owner[b])
    assert len(cliques)==15438 and edge_set==edges
    print('Catalogue, board identities, conflicting choices and both selectors verified.')
    scale=red['scale'];charge=[v*scale for v in h];paid=0
    for group,price in red['priced_cliques']:
        ids=sorted(groups[g][i]for g,i in group)
        assert price>0 and len(ids)==len(set(ids))
        assert all(owner[x]==owner[y]or (x,y) in edges for x,y in combinations(ids,2))
        paid+=price
        for a in ids:charge[a]+=price
    lb=sum(min(charge[x]for x in g) for g in groups)-paid
    assert lb==1778*scale and pf['lower_bound']==pf['upper_bound']==1778
    print('Geometric lower bound on the finite library = 1,778 changes.')
    peak=max(min(usd[i]for i in g)for g in groups)
    assert sol['spec']['threshold']==peak==max(usd[a]for a in opt)==min(usd[x]for x in groups[609])==1394420792
    assert sol['spec']['cap']==1778 and receipt['peak_ndb_constraint']==peak
    # Constraints are stored as (sparse coefficients, right-hand side) with <= sense.
    rows=[(dict.fromkeys(g,1),1)for g in cliques+groups]+[(dict(enumerate(h)),1778)]
    assert len(rows)==cert['base_rows']==16463
    for d,terms in cert['cg']:
        assert type(d)is int and d>=2
        ab=Counter();rhs=0
        for ri,m in terms:
            assert 0<=ri<len(rows) and type(m)is int and m>0
            v,w=rows[ri];rhs+=w*m
            for j,a in v.items():ab[j]+=a*m
        # Integer variables are nonnegative. Rounding coefficients down gives a valid cut.
        rows.append(({j:c//d for j,c in ab.items() if c>=d},rhs//d))
    assert len(cert['cg'])==23
    os=set(opt)
    for a,b in rows:assert sum(k for j,k in a.items()if j in os)<=b
    bad=[defaultdict(set)for r in costs]
    for x,y in edges:
        bad[x][owner[y]].add(y);bad[y][owner[x]].add(x)
    def reduce_domains(dom):
        while True:
            unsupported=[]
            for i,s in enumerate(dom):
                assert s
                for x in s:
                    if any(dom[k]<=blocked for k,blocked in bad[x].items()):unsupported.append((i,x))
            if not unsupported:return dom
            for i,x in unsupported:dom[i].remove(x)
    scale=cert['price_scale']
    assert type(scale)is int and scale>0
    def check_leaf(dom,leaf):
        valid=reduce_domains(dom);aug=[y*scale for y in usd];sum_b=0
        for i,m in leaf['prices']:
            assert 0<=i<len(rows) and type(m)is int and m>0
            a,b=rows[i];sum_b+=m*b
            for k,v in a.items():aug[k]+=m*v
        # A feasible board pays at most sum_b. Minimize independently before subtraction.
        value=sum(min(aug[k]for k in g) for g in valid)-sum_b
        low=-(-value//scale)
        assert low==leaf['lower']
        return low
    root=cert['tree'];j=root['split'];k=owner[j]
    dom=reduce_domains([{a for a in g if usd[a]<=peak}for g in groups])
    assert j in dom[k] and len(dom[k])>=2
    yes=[v.copy()for v in dom]
    yes[k]={j};dom[k].remove(j)
    total=min(check_leaf(yes,root['yes']),check_leaf(dom,root['no']))
    assert total==sum(usd[a]for a in opt)==sol['integer_sum']==receipt['upper']==receipt['lower']==814614351730
    print('Optical integer bounds at fixed cap verified. Peak =',peak,'total =',total,'(units of 1e-9 dB).')
if __name__=='__main__':verify()
