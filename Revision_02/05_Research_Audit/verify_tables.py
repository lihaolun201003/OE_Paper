"""Read the final DOCX tables as XML and compare with the included quantitative exhibits.
Python 3.10+ standard library. Optional --write updates the CSV of comparisons.
"""
from pathlib import Path
from collections import Counter
from xml.etree import ElementTree as ET
import csv, gzip, zipfile, sys, json
if not __debug__:raise SystemExit("Run without -O.")
Q=Path(__file__).resolve().parent
P=Q.parent
Y=P/'02_Figures/data'
S=P/'04_Supplementary'
D=S/'Data'
M=P/'01_Manuscript'
def rows(f):
    with (gzip.open if f.suffix=='.gz' else open)(f,'rt',encoding='utf-8-sig',newline='')as s:
        return list(csv.DictReader(s))
w='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
def word(f):
    with zipfile.ZipFile(f)as z:root=ET.fromstring(z.read('word/document.xml'))
    return [[[ ''.join(g.text or '' for g in c.iter(w+'t')) for c in r.findall(w+'tc')]for r in t.findall(w+'tr')]for t in root.iter(w+'tbl')]
docs={'EN':word(M/'OE_Internal_Research_Draft_EN.docx'),'ZH':word(M/'OE_Chinese_Research_Draft.docx'),'S':word(S/'Supplement_1.docx')}
assert list(map(len,docs.values()))==[2,2,9]
out=[]
def test(edition,table,source,values,key=True):
    actual=docs[edition][table-1];offset=int(key)
    assert len(actual)-1==len(values)
    for j,line in enumerate(values,1):
        assert len(line)==len(actual[j])-offset
        for c,v in enumerate(line,offset):
            s=actual[j][c]
            assert s==str(v),(edition,table,j,c,s,v)
            out.append([edition,table,j,actual[j][0],actual[0][c],s,str(v),source,'PASS'])
def number(n):return format(int(n),',')
def fmt(x,n):return f"{float(x):.{n}f}".replace('-','−')
def pair(seq):return ', '.join(map(str,seq)).replace('-','−')
ctrl=rows(D/'construction_runs.csv')
main=[[ '—' ]*6]
for k in ctrl:
    assert k['matched_v3_mean_db']==''
    main.append([number(k[s])for s in ('routed','violations_on_routed','crossings_on_routed','lifts_on_routed')]+[fmt(k['run_s'],2 if k['seed']else 1),'—'])
board=[r for r in rows(D/'board_metrics.csv')if r['scope']=='fund'and r['board']!='O2']
assert [r['board'] for r in board]==['V','Z8204','O0']
second=[[number(r['same_level_events']),number(r['changes']),fmt(r['total_length_m'],2),fmt(r['mean_db'],3),fmt(r['peak_db'],3),fmt(100*float(r['equal_input_transmission']),2)]for r in board]
for ed in ('EN','ZH'):
    test(ed,1,'construction_runs.csv + 逐种子待核表.csv',main)
    test(ed,2,'board_metrics.csv',second)
    assert [r[0][-2:] for r in docs[ed][0][3:]]==[r['seed'] for r in ctrl[1:]]
assert [r[0]for r in docs['EN'][1][1:]]==['Reference','Early','Compact']
assert [r[0]for r in docs['ZH'][1][1:]]==['参考','初代','紧凑']
pending=rows(Q/'逐种子待核表.csv')
assert len(pending)==16 and all(r['已接通']=='NA' and r['整板全通']=='NA'for r in pending[:11])
for u,v in zip(pending[11:],ctrl):
    for key,other in [('已接通','routed'),('总升降','lifts_on_routed'),('同层交点','crossings_on_routed'),('零次升降','direct'),('两次升降','two'),('已布违规','violations_on_routed'),('耗时_s','run_s')]:
        assert u[key]==v[other]
groups=[Counter()for i in range(4)]
for r in rows(D/'initial_assignment.csv'):
    a,b=r['source_endpoint'][0],r['target_endpoint'][0]
    k=int(float(r['interface_z_mm'])>.5) if a==b else 2 if {a,b} in ({'N','S'},{'E','W'}) else 3
    groups[k][round(float(r['target_z_mm'])*1000)]+=1
vals=[]
for m in groups:
    ordered=sorted(m,key=lambda z:(z==525,z))
    vals.append([pair(ordered),pair(m[k]for k in ordered)])
test('S',1,'initial_assignment.csv + I08',vals)
test('S',2,'construction_runs.csv',[[k['seed']or'Grouped',k['frozen_curves'],k['direct'],k['two'],k['missing'],k['lifts_on_routed'],fmt(float(k['length_mm_on_routed'])/1000,3)]for k in ctrl],False)
ab=[r for r in rows(S/'Geometry/ablation_pairs.csv')if r['group']=='primary']
test('S',3,'ablation_pairs.csv',[[i,t['seed']]+[number(t[k])for k in ('off','on','off_d56_candidate_evals','on_d56_candidate_evals')]+[fmt(100*(1.-float(t['on'])/float(t['off'])),2)]for i,t in enumerate(ab,1)],False)
chain=rows(D/'library_lineage.csv')
v=[]
for key in ('master/core','master/hybrid','master/newest','master/slim','result'):
    g=[t for t in chain if t['output']==key]
    v.append([len(g),number(g[0]['unique_routes']),number(min(int(t['input_lifts'])for t in g)),number(g[0]['output_lifts'])])
test('S',4,'library_lineage.csv',v)
test('S',5,'turn_controls.csv',[[t['run'],t['seed'],t['sweeps']]+[number(t[k])for k in ('planar','control','target','open')]for t in rows(S/'Geometry/turn_controls.csv')],False)
settings=rows(S/'Optics/data/native_grid_settings.csv')
counts={r['set']:r for r in rows(S/'Optics/data/grid_counts.csv') if r['scope']=='fund'}
v=[]
for group,tiers in [('frame','MFUX'),('crossing','MFU')]:
    for tier in tiers:
        z=next(t for t in settings if t['group']==group and t['tier']==tier)
        n=z['n'] if group=='crossing' else ' + '.join(counts[q]['n_'+tier]for q in ('real','traditional'))
        v.append([group.capitalize()+' '+tier,fmt(z['dx_um'],3),fmt(z['dz_um'],3),fmt(z['y_halfwidth_um'],1),n,'('+z['pade_order']+','+z['pade_order_denominator']+')'])
test('S',6,'native_grid_settings.csv + grid_counts.csv',v,False)
v=[]
for b,design in [('Z1778','O0'),('O2','O2')]:
    one=json.loads(gzip.decompress((Y/f'F5_{b}.json.gz').read_bytes()))[609]
    zs=[round(t['z_mm']*1000) for t in one['parts'] if t['kind']=='flat']
    delta=pair(f'{j-i:+d}'for i,j in zip(zs,zs[1:]))
    m=next(t for t in rows(D/'channels_610_741.csv')if t['route_id']=='610' and t['board']==design)
    v.append([delta,fmt(m['length_mm'],3),fmt(m['vertical_transition_db'],5),fmt(m['total_db'],5)])
test('S',7,'F5_Z1778 / F5_O2 + channels_610_741.csv',v)
v=[['Fixed' if r['layout']=='G4' else 'Variable',r['seed'],r['events_A'],r['events_B'],fmt(r['mean_A_db'],5),fmt(r['mean_B_db'],5),fmt((float(r['mean_B_db'])-float(r['mean_A_db']))*1000,2)]for r in rows(S/'Matched_v2/pairs.csv')]
test('S',8,'Matched_v2/pairs.csv',v,False)
test('S',9,'order_screen.csv',[[number(r[k])for k in ('segments','eligible_intersections','directed_pairs','two_cycles','disjoint_triangles')]for r in rows(D/'order_screen.csv')])
header=['稿件','表号','数据行','行标签','栏名','Word值','回算值','输入','结果']
dst=Q/'表格逐格核验.csv'
if '--write'in sys.argv:
    with dst.open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,lineterminator='\n');writer.writerow(header);writer.writerows(out)
assert list(rows(dst))==[dict(zip(header,map(str,r)))for r in out]
print('PASS. All 13 manuscript and supplement tables.',len(out),'checked cells including reserved blanks.')

