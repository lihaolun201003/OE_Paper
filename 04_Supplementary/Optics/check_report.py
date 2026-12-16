"""Portable static checks for the numerical tables and links in the optical supplements.
This program needs only this directory with its data subdirectory and Python 3.10+.
"""
from pathlib import Path
import csv, json, re

ROOT=Path(__file__).resolve().parent
D=ROOT/'data'
cell_count=0
def require(test,message):
    if not test:raise ValueError(message)

def read(name):
    with (D/(name+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))

def tables(name):
    s=(ROOT/(name+'.md')).read_text(encoding='utf-8-sig')
    require('Internal research draft — Not for submission' in s,name+' label')
    require(s.count('$$')%2==0 and s.count('$')%2==0,name+' formula delimiters')
    groups=[]
    for t in re.findall(r'(?m)(?:^\|.*\|\s*$\n?)+',s):
        items=[[x.strip() for x in r.split('|')[1:-1]] for r in t.splitlines() if r.strip()]
        require(len(items)>=3 and all(len(x)==len(items[0]) for x in items),name+' inconsistent table')
        groups.append(items[2:])
    return groups

def numerical_text(t):
    return t.replace('−','-').replace(',','').replace('°','').strip()
def compare(strings,numbers):
    global cell_count
    require(len(strings)==len(numbers),f'columns {strings}')
    for t,x in zip(strings,numbers):
        if x is None: continue
        v=numerical_text(t)
        places=len(v.split('.')[1]) if '.' in v else 0
        tolerance=.50001*10**(-places) if places else 1e-11
        require(abs(float(v)-float(x))<=tolerance,f'cell {t} vs {x}, row {strings}')
        cell_count+=1

def check_audit():
    evidence,historical,components,receivers,certificate,channel,shared=tables('Optical_model_and_loss_audit')
    v12={(t['board'],t['version']):float(t['mean_db']) for t in read('v1_v2_frozen')}
    compare([evidence[0][2][:8]],[v12['variable_radius','v1_replay']])
    v2=read('v2_pair')
    fields=['physical_events','pairs','shallow_n','lifts','length_m','propagation_db','planar_bend_db',
            'complete_lift_db','crossing_db','mean_db','p95_db','max_db']
    require(len(historical)==len(fields),'historical rows')
    for row,f in zip(historical,fields):compare(row[1:],[r[f] for r in v2])
    book={(r['board'],r['scope']):r for r in read('v3_boards')}
    for row in components:
        tag=row[0].split()[0]
        r=book['variable_radius' if tag=='VR' else tag,'fund']
        shape=sum(float(r[t+'_mean_db']) for t in ('skew_turn','through_ramp','long_ramp'))
        compare(row[1:],[r[k] for k in ('lifts','crossings','total_length_m','propagation_mean_db','planar_bend_mean_db',
                 'vertical_transition_mean_db')]+[shape,r['crossing_mean_db'],r['mean_db']])
    for row in receivers:
        tag='variable_radius' if row[0]=='VR' else row[0]
        r=book[tag,'fund']
        compare(row[1:],[r[k] for k in ('mean_db','median_db','p95_db','p99_db','max_db','mean_through_power','equivalent_db')]+
                     [book[tag,'guided']['mean_db']])
    cert={r['tag']:r for r in read('integer_certificates')}
    for row in certificate:
        r=cert[row[0]]
        compare(row[1:],[r['cap'] or None,r['admissible_columns'],r['proved_sum_lower_ndb'],
                    book[row[0],'fund']['mean_db'],book[row[0],'fund']['max_db']])
        require(r['selected_sum_ndb']==r['proved_sum_lower_ndb'] and r['gap_ndb']=='0','certificate')
    q={r['board']:r for r in read('peak_route_610')}
    for row in channel:
        r=q[row[0]]
        compare(row[1].split(','),json.loads(r['signed_steps_um']))
        compare(row[2:],[r[k] for k in ('length_mm','propagation_db','planar_db','vertical_db','total_db')])
    pairs={(r['left'],r['right']):r for r in read('v3_contrasts') if r['scope']=='fund'}
    for row in shared:
        a,b=row[0].replace('VR','variable_radius').split(' − ')
        r=pairs.get((a,b),pairs.get((a,'Z1778' if b=='O0' else '')))
        compare(row[1:],[r[t] for t in ('difference_db','shared_lo_db','shared_hi_db')])
    return 7

def check_mesh():
    grids,coverage,priority,heights,planar,history,nodes,fullwave,whole=tables('RSoft_mesh_convergence')
    grid={r['tier']:r for r in read('native_grid_settings') if r['group']=='frame'}
    for row in grids:
        r=grid.get(row[0])
        if r:compare(row[1:4],[r[k] for k in ('dx_um','dz_um','y_halfwidth_um')])
    grade={(r['set'],r['scope']):r for r in read('grid_counts')}
    for row,g in zip(coverage,['real','traditional','real_and_controls','priority','planar_anchors','vertical_frame_anchors']):
        r=grade[g,'fund']
        compare(row[1:],[r[k] for k in ('n','n_C','n_M','n_F','n_U','n_X','converged_tested_grids','candidate','unconverged')]+[grade[g,'guided']['converged_tested_grids']])
    details={(r['metric'],r['scope']):r for r in read('grid_differences') if r['set']=='priority'}
    for row,name in zip(priority,['MF_db','FU_db','UX_db','max_test_db','fft_difference_db']):
        for s,j in (('fund',1),('guided',3)):
            r=details[name,s]
            compare(row[j].split('/')+[row[j+1]],[r['within_005'],r['n'],r['max_abs_db']])
    values={(r['height_um'],r['scope']):r for r in read('vertical_R15')}
    spacing={r['identifier']:r['dx_um'] for r in read('native_endpoints') if r['group']=='vertical'}
    for row in heights:
        h=row[0]
        r=values[h,'fund']
        compare(row[1:5],[spacing['V'+h],r['v3_Cartesian_db'],values[h,'guided']['v3_Cartesian_db'],r['frame_db']])
        require(row[-1].lower()==r['status'],'height status')
    summary={r['family']:r for r in read('planar_by_family') if r['scope']=='fund'}
    for row,family in zip(planar,('R15','var_R','multi_arc')):
        r=summary[family]
        compare(row[1:],[r[k] for k in ('n','n_F','n_guarded','n_over_005','max_FM_db')])
    p0={int(r['angle_deg']):r for r in read('v2_fullwave_mesh') if r['scope']=='fund'}
    for row in history:
        r=p0[int(numerical_text(row[0]))]
        compare(row[1:],[r['grid_'+k+'_um_db'] for k in ('0.25','0.18','0.15','0.12','0.10')]+[r['abs_012_to_010_db']])
    angular={r['bucket']:r for r in read('crossing_grid') if r['scope']=='fund'}
    for row,key in zip(nodes,('5_to_10','10_to_20','20_to_40','40_to_90')):
        r=angular[key]
        compare(row[1:],[r[k] for k in ('n','n_U','n_held','max_abs_MF_db','max_abs_holdout_db','holdout_rmse_db')])
    grid={(int(float(r['angle_deg'])),float(r['grid_um'])):r for r in read('crossing_fullwave_file') if r['full_y']=='False'}
    for row in fullwave:
        a=int(numerical_text(row[0]))
        compare(row[1:],[grid[a,k]['FW_fund_pair_db'] for k in (.24,.18,.15,.12)]+[grid[a,.12]['BPM_F_db'],grid[a,.12]['FW_minus_BPM_db']])
    cases={(r['board'],r['route_id'],r['tier'][-1]):(r,i) for i,r in enumerate([x for x in read('whole_route_checks') if x['scope']=='fund'])}
    require(len(cases)==len(whole)==15,'whole-route sample size')
    for row in whole:
        r,i=cases[tuple(row[:3])]
        require(row[3]==('Primary' if i<11 else 'Later'),'whole-route group')
        compare(row[4:],[r[k] for k in ('whole_db','additive_db','difference_db')])
    return 9

def links():
    n=0
    for p in ROOT.glob('*.md'):
        for link in re.findall(r'\]\(([^)]+)\)',p.read_text(encoding='utf-8-sig')):
            if '://' in link:continue
            require((ROOT/link).exists(),'missing '+link)
            n+=1
    return n

def main():
    n=check_audit()+check_mesh()
    count=links()
    with (ROOT/'source_map.csv').open(encoding='utf-8-sig',newline='') as f:
        sources=list(csv.DictReader(f))
    require(len(sources)==len({r['evidence_id'] for r in sources})==71,'source ledger count')
    for r in sources:
        require((ROOT/r['audit_script']).is_file() and (ROOT/r['derived_record']).is_file(),'ledger targets')
        require(re.fullmatch('[a-f0-9]{64}',r['original_sha256']),'source digest format')
    for name in ('native','controls','components','legacy','domain','budgets','certificates','sensitivity'):
        payload=json.loads((D/(name+'_checks.json')).read_text(encoding='utf-8'))
        require(payload['result']=='PASS','saved check '+name)
    print(f'PASS | {n} tables | {cell_count} numerical entries | {count} local links | 71 evidence entries | 8 saved check results')

if __name__=='__main__':main()
