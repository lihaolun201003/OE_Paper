"""Recompute every numeric cell in the two article DOCX files, using standard Python only.
All input files are part of the discussion package. Default mode is read only.
"""
import csv,gzip,json,hashlib,math,re,sys,statistics,zipfile,collections,operator
from pathlib import Path
from xml.etree import ElementTree as XML
from math import fsum
S=Path(__file__).resolve().parent
P=S.parent
F=P/'02_Figures/data'
D=S/'Data'
O=S/'Optics/data'
G=S/'Geometry'
def read(p):
    op=gzip.open if p.suffix=='.gz' else open
    with op(p,'rt',encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def close(x,y,tag,eps=2e-10):
    if not math.isfinite(x-y) or abs(x-y)>eps:raise ValueError((tag,x,y))
def pct(a,p):
    x=(len(a)-1)*p
    i=math.floor(x)
    return a[i]+(a[math.ceil(x)]-a[i])*(x-i)
def fmts(vals,n):
    return [f"{v:,d}" if d==0 else f"{v:.{d}f}" for v,d in zip(vals,n,strict=True)]
def readtables(d):
    w='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
    with zipfile.ZipFile(d) as z:
        root=XML.fromstring(z.read('word/document.xml'))
    data=[]
    for t in root.iter(w+'tbl'):
        data.append([[''.join(a.text or '' for a in c.iter(w+'t')).strip() for c in row.findall(w+'tc')] for row in t.findall(w+'tr')])
    return data
def make():
    legacy=read(F/'F4_legacy_channels.csv.gz')
    events=read(F/'F4_legacy_events.csv.gz')
    ret=[[],[],[]]
    def append(k,tag,vals,prec,evid):
        ret[k-1].append((tag,vals,fmts(vals,prec),evid))
    for tag in ['V','LA']:
        t=[r for r in legacy if r['board']==tag]
        e=[r for r in events if r['board']==tag]
        assert sorted(int(r['route_id']) for r in t)==list(range(1,1025))
        cross=collections.defaultdict(list)
        for r in e:
            for arm in 'ab':cross[int(r['route_'+arm])].append(float(r['loss_'+arm+'_db']))
        for r in t:
            close(fsum(cross[int(r['route_id'])]),float(r['crossing_db']),'v2 incidence')
            close(sum(float(r[k+'_db']) for k in ['propagation','planar_bend','complete_lift','crossing']),float(r['total_db']),'v2 budget')
        h=sum(int(r['vertical_uses']) for r in read(O/'vr_la_registry_by_route.csv') if r['board']==('VR' if tag=='V' else tag))
        loss=fsum(fsum(list0) for list0 in cross.values())
        vals=[len(e),sum(float(r['angle_deg'])<=20 for r in e),h,loss/(2*len(e)),loss/1024,fsum(float(r['total_db']) for r in t)/1024]
        append(1,tag,vals,[0,0,0,5,5,6],'B06 L01 L03' if tag=='V' else 'B07 L02 L04')
    ch=read(F/'F5_F6_channels.csv.gz')+read(D/'r4_route_budget.csv.gz')
    grouped=collections.defaultdict(list)
    for r in ch:
        grouped[(r['board'],r['scope'])].append(r)
        close(float(r['length_mm'])*.005,float(r['propagation_db']),'propagation')
        close(fsum(float(r[k+'_db']) for k in ['propagation','planar_bend','vertical_transition','skew_turn','through_ramp','long_ramp','crossing']),float(r['total_db']),'v3 budget')
    assert len(grouped)==42
    vr={(r['board'],r['scope']):r for r in read(O/'v3_boards.csv')}
    for key,t in grouped.items():
        assert sorted(int(r['route_id']) for r in t)==list(range(1,1025))
        tt=sorted(float(r['total_db']) for r in t)
        v=vr[key]
        for a,b in [(fsum(tt)/1024,'mean_db'),(tt[-1],'max_db'),(pct(tt,.95),'p95_db'),(pct(tt,.99),'p99_db'),(pct(tt,.5),'median_db')]:
            close(a,float(v[b]),(key,b))
    for tag in ['V','Z8204','Z2188','Z2177','O0','O1','O2','O3','R4']:
        nm='variable_radius' if tag=='V' else tag
        t=grouped[nm,'fund']
        assert len(t)==1024
        def mean(k):return fsum(float(r[k+'_db']) for r in t)/1024
        lifts=sum(int(r['lifts']) for r in t)
        incidents=sum(int(r['crossing_events']) for r in t)
        assert incidents%2==0
        length=fsum(float(r['length_mm']) for r in t)/1000
        changes=fsum(mean(k) for k in ['vertical_transition','skew_turn','through_ramp','long_ramp'])
        a=[incidents//2,lifts,length,mean('propagation'),mean('planar_bend'),changes,mean('crossing'),mean('total')]
        src='V28' if tag=='R4' else 'V02' if tag.startswith('O') else 'V01'
        append(2,tag,a,[0,0,2,4,4,4,4,6],src)
        if tag in ('Z2188','Z2177'):continue
        tt=sorted(float(r['total_db']) for r in t)
        power=fsum(10**(-x/10) for x in tt)/1024
        worst=int(max(t,key=lambda r:float(r['total_db']))['route_id'])
        b=[pct(tt,.5),pct(tt,.95),pct(tt,.99),tt[-1],worst,power*100,-10*math.log10(power)]
        append(3,tag,b,[4,4,4,6,0,3,5],src)
    return ret
def primary():
    en=readtables(P/'01_Manuscript/OE_Internal_Research_Draft_EN.docx')
    zh=readtables(P/'01_Manuscript/OE_Chinese_Research_Draft.docx')
    exp=make()
    assert len(en)==len(zh)==3
    qa=[]
    for n,(a,b,c) in enumerate(zip(en,zh,exp),1):
        assert len(a)==len(b)==len(c)+1 and a[1:]==b[1:]
        for i,(tag,vals,fmt,src) in enumerate(c,1):
            if [tag]+fmt!=a[i]:raise AssertionError((n,i,[tag]+fmt,a[i]))
            for k,t in enumerate(fmt,1):
                qa.append(dict(table=n,layout=tag,column_en=a[0][k],column_zh=b[0][k],unrounded=vals[k-1],expected=t,word_en=a[i][k],word_zh=b[i][k],source_ids=src,status='PASS'))
    assert len(qa)==133
    if '--save-report' in sys.argv:
        with (P/'05_Research_Audit/正文表格逐格核验.csv').open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=qa[0]);w.writeheader();w.writerows(qa)
    print('PASS |',len(qa),'numeric cells per language in three native tables and all 43,008 v3 component budgets.')
def other():
    a=readtables(S/'Supplement_1.docx')
    assert len(a)==7
    def cell(t,idx,cell):
        return float(a[t-1][idx][cell].replace(',',''))
    n=0
    for ix,r in enumerate([r for r in read(G/'ablation_pairs.csv') if r['group']=='primary'],1):
        for k,name in enumerate(['seed','off','on','off_minus_on','off_d56_candidate_evals','on_d56_candidate_evals','decrease_pct']):
            close(cell(1,ix,k),round(float(r[name]),2),('S1',ix,k));n+=1
    for ix,r in enumerate(read(G/'turn_controls.csv'),1):
        assert r['run']==a[1][ix][0]
        for k,name in enumerate(['seed','sweeps','planar','control','target','savings_target','open'],1):
            close(cell(2,ix,k),float(r[name]),('S2',ix,k));n+=1
    grids=read(O/'native_grid_settings.csv')
    counts=read(O/'grid_counts.csv')
    for ix,line in enumerate(a[2][1:],1):
        group,tier=line[0].split()
        r=next(x for x in grids if x['group']==group.lower() and x['tier']==tier)
        for k,name in enumerate(['dx_um','dz_um','y_halfwidth_um'],1):close(cell(3,ix,k),float(r[name]),('S3',ix,k));n+=1
        assert line[5]=='('+r['pade_order']+','+r['pade_order_denominator']+')';n+=1
        if group=='Crossing':assert line[4]==r['n']
        else:
            qty='+'.join(next(z['n_'+tier] for z in counts if z['scope']=='fund' and z['set']==g) for g in ['real','traditional'])
            assert line[4].replace(' ','')==qty
        n+=1
    cs={q['tag']:q for q in read(O/'integer_certificates.csv')}
    for ix,line in enumerate(a[3][1:],1):
        r=cs[line[0]]
        assert line[1].replace(',','')==(r['cap'] or 'Free')
        for k,name in [(2,'admissible_columns'),(3,'selected_sum_ndb'),(5,'guarded_routes')]:
            close(cell(4,ix,k),float(r[name]),('S4',ix,k));n+=1
        close(cell(4,ix,4),round(float(r['peak_ndb'])*1e-9,6),('S4',ix,4));n+=2
    for ix,r in enumerate(read(D/'order_screen.csv'),1):
        for k,name in enumerate(['segments','eligible_intersections','directed_pairs','two_cycles','disjoint_triangles'],1):
            close(cell(5,ix,k),float(r[name]),('S5',ix,k));n+=1
    pairs=read(S/'Matched_v2/pairs.csv')
    assert len(pairs)==6 and len(a[5])==7
    for ix,r in enumerate(pairs,1):
        assert r['layout']==a[5][ix][0]
        for k,(name,digits) in enumerate([('seed',0),('events_A',0),('events_B',0),('mean_A_db',6),('mean_B_db',6),('B_minus_A_mdB',3)],1):
            v=float(a[5][ix][k].replace(',','').replace('−','-'))
            close(v,round(float(r[name]),digits),('S6',ix,k));n+=1
    signs=[s for s in read(D/'reversal_summary.csv') if s['links']=='all']
    assert len(signs)==3 and len(a[6])==4
    for ix,(r,label) in enumerate(zip(signs,['Mode 0','Three modes','Both tests']),1):
        assert a[6][ix][0]==label
        for k,name in enumerate(('nominal','above_50_mdB_each','all_registered_prices','all_prices_and_alpha_004_to_006'),1):
            close(cell(7,ix,k),float(r[name]),('S7',ix,k));n+=1
    print('PASS |',n,'supplement table entries checked.')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Use Python without optimization so every assertion runs.')
    primary();other()

