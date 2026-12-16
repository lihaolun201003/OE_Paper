"""Portable checks using the small tables in this folder. Python 3.10+, stdlib only.

No raw project files are needed. The geometric exclusions themselves are a premise.
See Supplement 1, Section S4, geometry_verification.log and the raw-source index G14–G17.
"""
from pathlib import Path
from collections import Counter
from itertools import combinations
import csv, json, sys
sys.dont_write_bytecode=True
from certificate_audit import endpoint_bounds, endpoints, alternating, check

HERE=Path(__file__).resolve().parent

def table(name):
    with (HERE/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))

def document(name):
    return json.loads((HERE/name).read_text(encoding='utf-8-sig'))

def portable():
    reference=document('bound_audit.json')
    ports={int(r['route_id']):r for r in table('endpoint_map.csv')}
    direct={i for i,r in ports.items() if int(r['direct_V2'])}
    report=endpoint_bounds(ports,direct,{'min_bend_radius_mm':15})
    check(report==reference['endpoint'],'interval or corner calculation changed')
    observed={(int(r['route_a']),int(r['route_b'])):(int(r['events']),int(r['alternating']),int(r['z_um']))
              for r in table('direct_pairs_V2.csv')}
    total=0
    for z,board in endpoints(ports).items():
        for i,j in combinations(sorted(board.keys()&direct),2):
            n,flag,h=observed.get((i,j),(0,0,z))
            check(flag==alternating(board[i],board[j]) and n>=flag and z==h,'forced intersection')
            total+=n
    check(total==sum(n for n,_,_ in observed.values())==165,'events among direct pairs')
    print('Direct subset of the variable-radius reference (geometry label V2):',len(direct),'flat routes,',total,'observed events,',
          sum(r['forced_pairs'] for r in report['frozen_V2']),'forced pairs and at least',
          sum(r['min_must_change'] for r in report['frozen_V2']),'routes to change.')
    print('Port relaxation:',report['alternation_only_bound'],'transitions. With corner exclusion:',
          report['transition_lower'],'transitions.')
    peaks=table('Z8204_extrema.csv')
    groups=sum(int(r['runs']) for r in peaks)
    lower=sum(int(r['runs'])*((int(r['height_change_um'])+449)//450) for r in peaks)
    check((groups,lower)==(6280,6416),'extrema bound')
    print('Holding the Z8204 height extrema fixed:',groups,'runs and at least',lower,'transitions.')

    data=document('reduced_certificate.json')
    archive=reference['finite_library']
    costs,choice=data['costs'],data['selected']
    scale=data['scale']
    check(type(scale)==int and scale>0 and len(costs)==len(choice)==1024,'dimensions')
    check(sum(map(len,costs))==9427 and sum(min(r) for r in costs)==1723,'costs')
    check(data['proof_sha256']==archive['proof_sha256'],'source proof reference')
    for row,k in zip(costs,choice):
        check(type(k)==int and 0<=k<len(row) and all(type(v)==int and v>=0 for v in row),'choice or cost')
    witness=set()
    for i,k,j,l,a,b in data['witnesses']:
        check(0<=i<j<len(costs) and 0<=k<len(costs[i]) and 0<=l<len(costs[j])
              and min(a,b)>=0 and not (choice[i]==k and choice[j]==l),'mutually exclusive pair')
        witness.add((i,k,j,l))
    charges=Counter()
    used=set()
    for members,price in data['priced_cliques']:
        nodes=sorted(map(tuple,members))
        check(len(nodes)==len(set(nodes))>0 and type(price)==int and price>0,'clique price')
        for i,k in nodes:
            check(0<=i<len(costs) and 0<=k<len(costs[i]),'option range')
            charges[i,k]+=price
        for (i,k),(j,l) in combinations(nodes,2):
            if i!=j:
                check((i,k,j,l) in witness,'clique has an unsupported edge')
                used.add((i,k,j,l))
    check(used==witness,'unused exclusion')
    priced=sum(min(v*scale+charges[i,k] for k,v in enumerate(row)) for i,row in enumerate(costs))
    paid=sum(p for members,p in data['priced_cliques'])
    bound=(priced-paid+scale-1)//scale
    hist=Counter(costs[i][k] for i,k in enumerate(choice))
    incumbent=sum(v*n for v,n in hist.items())
    check(priced==archive['priced_minima_sum'] and paid==archive['price_deduction'] and
          bound==incumbent==archive['integer_lower']==1778,'clique arithmetic')
    check(dict(hist)=={0:209,2:675,3:132,4:8},'winning histogram')
    print('Reduced certificate:',len(used),'cross-net exclusions and',len(data['priced_cliques']),
          'priced cliques.',priced,'minus',paid,'at scale',scale,'gives',bound,'transitions.')
    print('Geometry is a premise here. See geometry_verification.log for the separate full replay.')

if __name__=='__main__':
    portable()
