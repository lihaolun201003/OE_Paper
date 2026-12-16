"""Recover the six figures' data from local published snapshots. No search, solver or network traffic.
Run only when the archive is present. The plotting scripts need only ../data.
Python 3.10+, pandas, numpy. OE_SP3D may point directly at the v3 experiment directory.
"""
from pathlib import Path
import json, hashlib, os, re, gzip, math
from collections import Counter
import pandas as pd
import numpy as np
P=Path(__file__).resolve().parents[2]
R=P.parent
W=P/'_work'
D=P/'02_Figures/data'
S=P/'04_Supplementary/Data'
AUD=P/'05_Research_Audit'
for p in [D,S,AUD]: p.mkdir(parents=True,exist_ok=True)
V=Path(os.environ.get('OE_SP3D',Path.home()/'.codex/worktrees/sp3d/1217-report-materials/experiments/RSoft_SPATIAL_BEND_LOSS_AND_OPTIMAL_ROUTING_1024'))
C=R/'OpticalWaveguideRouter2D/experiments/COLD_START_20_HEIGHT_1024'
T=C/'04_initial_3d_and_e5_repair/nonc4_programme'
A=C.parent/'20H_G4_MULTI_ARC_ABLATION_FINAL_1024'
Z=R/'experiments/zero_crossing_1024'
H=R/'experiments/optimize_1024'
B=R/'1217-report-materials/experiments/variable_bend_radius_1024'
L=R/'LOSS_AWARE_NATIVE_3D_ROUTING_1024'
M=V/'11_loss_aware_milp'
U=R/'experiments/direct_8204'
ROUTER=C.parent.parent/'four_side_1024/fanout1024'
IN=C.parent.parent/'outputs/manual_c4_new_connectivity'
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''):h.update(b)
    return h.hexdigest()
registry={}
def ref(code,p,loc,note):
    assert p.is_file(),p
    rel='SP3D/'+p.relative_to(V).as_posix() if p.is_relative_to(V) else ('SP3D_EX/'+p.relative_to(V.parent).as_posix() if p.is_relative_to(V.parent) else p.relative_to(R).as_posix())
    v=dict(ID=code,source=rel,locator=loc,purpose=note,bytes=p.stat().st_size,sha256=sha(p))
    if code in registry:assert v==registry[code]
    registry[code]=v
    return p
def j(*args):
    p=ref(*args)
    return json.loads(p.read_text(encoding='utf-8-sig'))
def df(*args,**kw):
    return pd.read_csv(ref(*args),encoding='utf-8-sig',float_precision='round_trip',**kw)
def save(obj,name,out=D):
    frame=obj if isinstance(obj,pd.DataFrame) else pd.DataFrame(obj)
    frame.to_csv(out/name,index=False,encoding='utf-8-sig',lineterminator='\n',compression={'method':'gzip','mtime':0} if name.endswith('.gz') else None)
def js(obj,name,out=D):
    (out/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
def checked(x,y,tol=1e-9):
    assert np.allclose(x,y,rtol=0,atol=tol,equal_nan=False),(x,y)
def connector(row,side):return f"{row[side+'_connector']}:{row[side+'_row']}:{row[side+'_column']}"
def key(r):return connector(r,'source'), connector(r,'target')
def rkey(r):return r['source_endpoint'],r['target_endpoint']
# Net identity and interface pose must be reconciled before matching any per-channel result.
conn=df('P01',IN/'NEW_MANUAL_CSV_1024_FULL_CAMPAIGN/inputs/connectivity_1024.csv','route_id + connector/row/column, both ends','论文使用的有向连接关系。以 endpoint 名称和编号共同校验')
poses=j('P02',L/'00_baseline_audit/port_inputs/resolved_ports.json','endpoint_id, routing_xy, z_mm, inward','接口实际坐标、高度、方向。仅用此文件的位置字典')
rules=j('P03',Z/'result/process_rules.json','plane_heights_mm, glass_z_range_mm, min_*','20 个可用高度与两档中心线间距。50 µm 几何宽度参数不等同于 7 µm 光学芯宽')
canonical={r['route_id']:key(r) for r in conn.to_dict('records')}
assert set(canonical)==set(range(1,1025)) and len(set(z for a in canonical.values() for z in a))==2048
assert set(poses)=={z for a in canonical.values() for z in a}
full=[]
for i,(a,b) in canonical.items():
    pa,pb=poses[a],poses[b]
    assert pa['z_mm']==pb['z_mm']
    full.append((i,a,b,pa['side'],pb['side'],*pa['routing_xy'],*pb['routing_xy'],round(1000*pa['z_mm'])))
ports=pd.DataFrame(full,columns='route_id src dst side0 side1 x0_mm y0_mm x1_mm y1_mm z_um'.split()).sort_values('route_id')
assert ports.z_um.value_counts().to_dict()=={25:512,525:512}
save(ports,'F1_ports.csv')
js({k:rules[k] for k in ['glass_z_range_mm','plane_heights_mm','min_3d_clearance_mm','same_layer_2d_clearance_mm','min_bend_radius_mm','min_layer_pitch_mm']},'F1_stack.json')
targets=set(map(frozenset,canonical.values()));versions=[]
for code,file in [('P01',None),('P04',L/'00_baseline_audit/port_inputs/connectivity_1024.csv'),('P05',IN/'NEW_MANUAL_CSV_1024_FULL_CAMPAIGN_Z2REV/inputs/connectivity_1024.csv')]:
    cc=conn if file is None else df(code,file,'route_id + connector/row/column','同名异版，排除出连接输入和实验匹配')
    ccs={r['route_id']:key(r) for r in cc.to_dict('records')}
    versions.append([code,len(ccs),len(targets & set(map(frozenset,ccs.values()))),sum(can==ccs.get(i) for i,can in canonical.items()),registry[code]['sha256']])
save(pd.DataFrame(versions,columns='input_ID lines matched_unordered_pairs same_ID_and_orientation sha256'.split()),'端口版本比对.csv',AUD)
assert [v[2] for v in versions]==[1024,76,1024]
# Read-only evidence used in statements on geometry.
cold=j('G01',C/'02_annealing/stage02_annealing_summary.json','cold_assignment, experiments[], accepted','基础、按族、允许共享、四个退火种子的实际交点与布通数')
c1=j('G02',C/'10_best_valid/BEST_VALID.json','crossings, crossing_pairs, routes_sha256','20 高度固定 R15 的联合优化终态')
va=j('G03',C/'10_best_valid/validation/validation.json','routes_file_sha256, validator, manual_policy','终态校验与实际几何绑定')
assert c1['routes_sha256']==va['routes_file_sha256']==sha(C/'10_best_valid/routes_l3d.json')
choice=j('G04',B/'final_scheme.json','arm, crossings, policy.radius_candidates_mm','V2 种子 1 修复后。length_mm 字段为平面主体长度，整板改用实际弧长')
ref('G05',ROUTER/'nonc4/assign_opt.py','chords_cross; partition_min_intra; optimise_allocation','四个方向测试严格异号，族内同组边、温度和分配逻辑')
ref('G06',ROUTER/'layer2d.py','short S, multi_arc flags','相切反向短 S 形弧对与开关覆盖范围')
ref('G07',C/'00_audit/pipeline_map.md','module map and data flow','算法历史调用路径。运行途中记录只作导航')
ref('G08',C/'10_best_valid/physical_layer_stack.json','body_planes + interface_planes','20 高度真值，校正遗留 layer_model 注释')
ref('G09',B/'validation.json','geometry validation','多半径验收，换行符差异说明见 Geometry')
ref('G10',Z/'weave.cpp','height schedules, spacing constraints','早期无同高交点分支')
ref('G11',Z/'result/clearance.json','violations, unresolved','8204 板连续间距验收')
ref('G12',Z/'evidence/first_zero_optics.json','events, lift_count','9446 为首次可行零交点记录，仅取几何统计')
ref('G13',U/'results.csv','run A/B/C/B80, planar, control, target, open','指定目标、无弯中升降控制、开放搜索的区别')
ref('G14',H/'result/proof.json','inputs[], dual, conflict witnesses','24 份源板，首份已有 1778。仅证冻结候选库')
ref('G15',H/'result/validation.json','input_boards, unique_variants, witnessed_conflicts, lower_bound, upper_bound, g3_compatible','候选路径联合选择证书、扩展几何合规范围')
ref('G16',H/'proof/certificate.json','interface capacities, corner test','固定连接关系的连续几何下界')
ref('G17',H/'proof/corner.py','interval DP and curvature exclusion','端点交替与角区曲率排斥条件')
ref('G18',H/'METHOD.md','construction and selection stages','候选生成与选择的实际流程')
ref('G19',Z/'README.md','search, validation, first feasible and saved result','早期零交点分支与控制板数据链')
ref('G20',U/'README.md','fixed-layout control and target','指定 2177 次和固定重排控制')
top=[['Base',None,None,cold['cold_assignment']['crossings'],1024,'G01']]
for rid,(short,fn) in enumerate([('Family','E1_summary'),('Shared','E2_summary_seed11')]+[(f'SA{seed}',f'E3_summary_seed{seed}') for seed in (11,23,37,51)],start=1):
    cid=f'T{rid:02}';a=j(cid,T/(fn+'.json'),'allocation, plan_predicted_crossings, crossing, routes','按族分配与冲突图代理，未全通解保留但不排名')
    top.append([short,a.get('seed'),a.get('plan_predicted_crossings'),a['crossing']['crossings'],a['routes'],cid])
top.extend([['Joint',None,None,c1['crossings'],c1['routed'],'G02'],['V',1,None,choice['crossings'],1024,'G04']])
save(pd.DataFrame(top,columns='layout seed chord_proxy crossings connected ID'.split()),'F2_checkpoints.csv')
sa=df('T07',T/'E3_family_pure_sa_seed11/assignment_1024.csv','route_id, target_z_mm, source_xy, target_xy','绘制真实冲突图，分组及重新计数组内冲突')
curve=j('T08',T/'screening_cost_curves.json','curves.*.curve[].intra','同一族使用不同高度数时的代理目标值')
save([dict(family=k,planes=v['groups'],retained=v['intra'],edges=c['edges'],n_routes=c['route_count']) for k,c in curve['curves'].items() for v in c['curve']],'F2_screening.csv')
sa=sa.sort_values('route_id').reset_index(drop=True)
sa['family']=[''.join(sorted([a,b])) for a,b in zip(sa.source_side,sa.target_side)]
sub=sa.loc[sa.source_side!=sa.target_side].copy()
sub['z_um']=(1000*sub.target_z_mm).round().astype(int)
save(sub[['route_id','family','z_um','source_x_mm','source_y_mm','target_x_mm','target_y_mm']],'F2_groups.csv')
def orient(p,q,t):
    return (q[0]-p[0])*(t[1]-p[1])-(q[1]-p[1])*(t[0]-p[0])
edges=[]
for fam,grp in sub.groupby('family'):
    data=grp.to_dict('records')
    for k,x in enumerate(data):
        p,q=(x['source_x_mm'],x['source_y_mm']),(x['target_x_mm'],x['target_y_mm'])
        for y in data[k+1:]:
            r,t=(y['source_x_mm'],y['source_y_mm']),(y['target_x_mm'],y['target_y_mm'])
            if orient(p,q,r)*orient(p,q,t)<0 and orient(r,t,p)*orient(r,t,q)<0:
                edges.append((fam,x['route_id'],y['route_id'],int(x['z_um']==y['z_um'])))
edges=pd.DataFrame(edges,columns=['family','a','b','same_height'])
assert len(sub)==656 and len(edges)==7172 and int(edges.same_height.sum())==2273
save(edges,'F2_conflict_edges.csv')
ab=df('T09',A/'tables/runs.csv','kind=primary, arm, seed, start_crossings, final_crossings, d56_candidate_evals','短 S 开关配对实验，另保留辅助臂')
assert ab.all_gates_pass.all()
save(ab[['kind','seed','arm','start_crossings','final_crossings','d56_candidate_evals','route_3d_checks','total_length_mm','routes_sha256']],'F3_ablation.csv')
vb=df('T10',B/'comparison.csv','V0_fixed_R15, V2_multi_radius; crossings_3d_repaired','固定半径续搜与多半径配对')
vb=vb.loc[vb.arm.isin(['V0_fixed_R15','V2_multi_radius'])]
save(vb[['arm','seed','crossings','crossings_3d_repaired','d56_evaluations','min_radius_mm','mean_radius_mm']],'F3_radius.csv')


# Recheck the actual endpoint pairs/coordinates/unit tangents for every named design.
from curves import trace,tangent
def pos(r,k):
    p=r['parts'][-1 if k else 0]
    q=p['primitives'][-1 if k else 0]
    return np.array(q['p1' if k else 'p0']+[p['z_mm']]),tangent(q,k)*(-1 if k else 1)
def check_board(g):
    assert len(g)==1024 and len(set(q['route_id'] for q in g))==1024
    err=0.;terra=0.
    for r in g:
        assert rkey(r)==canonical[r['route_id']],(rkey(r),canonical[r['route_id']])
        for k,e in enumerate(rkey(r)):
            port=poses[e];xyz,t=pos(r,k)
            err=max(err,math.dist(xyz,port['routing_xy']+[port['z_mm']]))
            terra=max(terra,math.dist(t,port['inward']))
    assert err<1e-6 and terra<1e-6,(err,terra)
    return err,terra
board_data={};identity=[]
for index,(tag,f) in enumerate([
    ('Base',C/'03_fanout_and_xy/run_initial_20h/routes_l3d.json'),
    ('Family',T/'E1_family_pure/routes_l3d.json'),
    ('SA11',T/'E3_family_pure_sa_seed11/routes_l3d.json'),
    ('G4',C/'10_best_valid/routes_l3d.json'),('V',B/'routes_l3d.json'),
    ('V_legacy',L/'00_baseline_audit/variable_radius/routes_l3d.json'),
    ('LA',L/'08_best_solutions/routes_l3d.json'),
    ('Z8204',Z/'result/routes_l3d.json'),('Z2188',U/'study/A/result/control/routes_ramp.json'),
    ('Z2177',U/'study/A/target/routes_ramp.json'),('Z1778',H/'result/routes_ramp.json'),
    ('O0',M/'O0/routes_ramp.json'),('O1',M/'O1/routes_ramp.json'),('O2',W/'O2/routes_ramp.json'),
    ('O3',M/'O3/routes_ramp.json')],start=1):
    code=f'B{index:02}';g=j(code,f,'routes[].route_id, *_endpoint, parts[], primitives[], pieces[]',tag+' 解析中心线与端口复核')
    g=sorted(g['routes'],key=lambda r:r['route_id'])
    err,t_err=check_board(g)
    counts=Counter(p['kind'] for r in g for p in r['parts'] if p['kind']!='flat')
    heights={round(p['z_mm']*1000,6) for r in g for p in r['parts'] if p['kind']=='flat'}
    assert heights.issubset({round(z*1000,6) for z in rules['plane_heights_mm'].values()})
    identity.append(dict(design=tag,evidence=code,ordered_pairs=1024,ports_checked=2048,max_xyz_error_mm=err,max_inward_vector_error=t_err,n_occupied_flat_levels=len(heights),logical_transitions=sum(counts.values()),sha256=sha(f)))
    if tag in ['Base','V','Z8204','Z1778','O2','Z2188','Z2177','LA']:
        board_data[tag]=g
        if tag in ['Base','V','Z8204','Z1778','O2']:
            # Portable exact primitives only, in route_id order.
            with gzip.GzipFile(filename=str(D/('F5_'+tag+'.json.gz')),mode='wb',mtime=0) as z:
                z.write(json.dumps([{'route_id':r['route_id'],'parts':r['parts']} for r in g],separators=(',',':')).encode())
save(identity,'逐板端口与几何身份.csv',AUD)
for i,k in [(10,11)]:
    assert identity[i]['sha256']==identity[k]['sha256']
# Analytic trace annotations for selected routes. Breaks store exact arc/line boundaries.
for tag,i in [('Z1778',9),('Z1778',341),('Z1778',741),('Z8204',741),('V',741),('Z2188',637),('Z2177',637),('Z1778',610),('O2',610)]:
    r=board_data[tag][i-1]
    t=trace(r,.15);assert r['route_id']==i
    save(pd.DataFrame(t,columns=['x_mm','y_mm','z_mm','s_mm','part_index']),f'F3_F5_{tag}_r{i}.csv')
    if i in [741,637]:
        js(dict(route_id=i,parts=r['parts']),f'F3_F5_{tag}_r{i}.json')
for arm in ['off','on']:
    z=A/f'runs/{arm}/c1_{arm}_20261104'
    h=ab[ab.tag==f'c1_{arm}_20261104'].iloc[0]['routes_sha256']
    gpath=next(f for f in (z/'best_valid/routes_l3d.json',z/'routes_l3d.json') if f.is_file() and sha(f)==h)
    g=j('T11' if arm=='off' else 'T12',gpath,'routes[].route_id=10, seed=20261104','同种子 C1 几何样例')
    r=next(v for v in g['routes'] if v['route_id']==10)
    assert rkey(r)==canonical[10]
    js(dict(route_id=10,parts=r['parts']),f'F3_shortS_{arm}.json')
# Independent v2 experiment. Directed event contributions sum to route-level costs.
legacy=[];events=[]
for label,folder,code in [('V',L/'00_baseline_audit/variable_radius','L01'),('LA',L/'08_best_solutions','L02')]:
    zz='.gz' if label=='V' else ''
    x=df(code,folder/('per_route_loss.csv'+zz),'route_id, propagation_db, planar_bend_db, complete_lift_db, crossing_db, total_db','旧 v2 混合基模口径 '+label)
    e=df('L03' if label=='V' else 'L04',folder/'crossing_events.csv','event_id, angle_deg, loss_a_db, loss_b_db','旧模型实际事件与两路贡献 '+label)
    assert len(x)==x.route_id.nunique()==1024 and e.event_id.nunique()==len(e)
    checked(x.total_db,x[['propagation_db','planar_bend_db','complete_lift_db','crossing_db']].sum(axis=1))
    checked(x.total_db.apply(lambda v:10**(-v/10)),x.transmission)
    assert x.crossings.sum()==2*len(e)
    directed=sum(e.groupby('route_'+m)['loss_'+m+'_db'].sum().reindex(range(1,1025),fill_value=0).to_numpy() for m in ['a','b'])
    checked(directed,x.sort_values('route_id').crossing_db)
    e['sum_directions_db']=e.loss_a_db+e.loss_b_db;e['board']=label;x['board']=label
    events.append(e);legacy.append(x)
legacy=pd.concat(legacy);events=pd.concat(events)
save(legacy,'F4_legacy_channels.csv.gz')
save(events,'F4_legacy_events.csv.gz')
out=[]
for label,g in legacy.groupby('board',sort=False):
    e=events[events.board==label];low=e[e.angle_deg<=20]
    v=g.total_db
    out.append(dict(board=label,events=len(e),pairs=len(e[['route_a','route_b']].drop_duplicates()),events_le20=len(low),
                    angle_le20_mean_db=low.sum_directions_db.sum()/1024,per_incidence_db=e.sum_directions_db.mean()/2,
                    mean_db=v.mean(),p95_db=v.quantile(.95),maximum_db=v.max(),eta=np.mean(10**(-v/10)),
                    **{s:g[s].mean() for s in ['propagation_db','planar_bend_db','complete_lift_db','crossing_db']}))
save(out,'legacy_summary.csv',S)
ref('L05',L/'01_optical_model/MODEL.md','v2_candidate_hybrid, 40° switch','旧口径分段函数，不与 v3 拼接')
ref('L06',L/'10_reports/METHODS.md','candidate generator, acceptance and safeguards','工程择优、代理与真实重建')
ref('L07',L/'08_best_solutions/validation.json','geometry checks','旧模型 LA 终态几何校验')
ref('L08',L/'study.py','weighted proposals, engineering rerouting','旧代理、整板计价及择优流程')
ref('L09',V.parent/'RSoft_CROSSING_ANGLE_CONVERGENCE/FINAL_REPORT.md','v2 candidate crossing model','历史 BeamPROP/FullWAVE 混合表、网格和接收口径')
ref('L10',R/'experiments/RSoft_FINAL/FINAL_RESULTS_TABLE.md','v1 five-board summary','早期 RSoft 最终归档，仅用于核对，禁止当作 v3')
# Optical component tables and mode image. Keep original units and axes.
field=df('F01',R/'experiments/RSoft_FINAL/figures/data/fundamental_mode_field.csv','x_um, y_um, sz_native','FemSIM 基模纵向能流，图件仅做全图峰值归一化')
assert len(field)==97**2 and not field[['x_um','y_um']].duplicated().any()
save(field,'F4_mode.csv')
ref('F02',R/'仿真/RSoft_OPTICAL_VALIDATION_1024/01_mode_analysis/g0.25_p24/c97c680e237423a7/attempt-1796043080820355800/out_sz.m00','transpose x-major and crop [48:145,48:145]','原生能流矩阵，见 Optics 复核')
angles=df('F03',V/'03_real_geometry_simulations/planar_crossing/file_mode/node_validation.csv','angle_deg, through_db, scope','v3 直波导交叉 BeamPROP 标称直通值。FW_010_db 等旧列另作压力记录，不作本图的独立文件入射结果')
angles=angles[angles.scope=='fund'].sort_values('angle_deg')
assert len(angles)==75 and (angles.angle_deg.min(),angles.angle_deg.max())==(5,90)
save(angles[['angle_deg','through_db','M_db','F_db','U_db','scope']],'F4_angle.csv')
fullw=df('F16',V/'03_real_geometry_simulations/planar_crossing/fullwave_file/fullwave_through.csv','mode=tm, observable=fund_pair, full_y=False, grid_um=0.12','FullWAVE 文件场入射核查，图 4b 只取半域 0.12 µm 三个检查点。全域及其他网格另保留')
fullw=fullw[(fullw['mode']=='tm') & (fullw.observable=='fund_pair')]
assert len(fullw)==13 and set(fullw.loc[(fullw.grid_um==.12)&(~fullw.full_y),'angle_deg'])=={40,60,90}
save(fullw,'F4_fullwave_file.csv')
vert=df('F04',V/'03_real_geometry_simulations/vertical_laboratory.csv','height_um, fund_db, guided_db','普通双弧真实离散点，R15')
vrec=df('F05',V/'05_numerical_convergence/vertical_reconciliation.csv','id, scope=fund, lab_db, status','垂直普通双弧网格与窗口验证状态')
vert=vert[['id','height_um','fund_db','guided_db']].merge(vrec[vrec.scope=='fund'][['id','lab_db','lower_db','upper_db','status']],on='id').sort_values('height_um')
checked(vert.fund_db,vert.lab_db)
assert len(vert)==10
# Use the released v3 interval, which also accounts for historical comparisons.
lib=df('F17',V/'08_optical_database_v3/RSoft_7um_1310nm_OpticalDB_v3.0/library.csv','kind=transition, fund_lo_db, fund_hi_db, fund_status','v3 最终升降附加损耗区间，含跨版本核验。保留 F05 中间区间供审计',low_memory=False)
lv=lib[lib.kind=='transition'].set_index('id').loc[vert.id].reset_index()
checked(lv.height_um.to_numpy(),vert.height_um.to_numpy())
checked(lv.fund_db.to_numpy(),vert.fund_db.to_numpy())
checked(lv.guided_db.to_numpy(),vert.guided_db.to_numpy())
assert (lv.fund_status.to_numpy()==vert.status.to_numpy()).all()
vert=vert.rename(columns={'lower_db':'cartesian_lower_db','upper_db':'cartesian_upper_db'})
vert['lower_db']=lv.fund_lo_db.to_numpy()
vert['upper_db']=lv.fund_hi_db.to_numpy()
assert ((vert.lower_db<=vert.cartesian_lower_db)&(vert.upper_db>=vert.cartesian_upper_db)).all()
assert set(vert.loc[(vert.lower_db!=vert.cartesian_lower_db)|(vert.upper_db!=vert.cartesian_upper_db),'height_um'])=={50,100,150,350}
save(vert,'F4_transition.csv')
curvature=df('F18',V/'03_real_geometry_simulations/planar_crossing/curvature_panel/native/response.csv','jG4_29a, 108 incident, fund_arc_db vs fund_tangent_db','真实局部弯曲波导与切线代理的有向对照，0.25 × 0.35 µm')
cc=curvature[curvature.tag=='jG4_29a']
assert len(cc)==3 and np.allclose(sorted(cc.fund_delta_db),[.028581913,.065078994,.066073924],atol=1e-8)
save(curvature,'crossing_shape_test.csv',S)
ref('F19',V/'03_real_geometry_simulations/planar_crossing/README.md','geometry identity and scope of local check jG4_29a','G4 交点 29 和 V 交点 508 的两臂局部几何一致')
pairs=df('F06',V/'14_tables/local_pairs.csv','scope=fund/guided, grid=observed, route_id','11 对同位姿空间转弯及常规件，在每对共同最细网格比较')
pairs=pairs[pairs.grid=='observed'].sort_values(['scope','route_id'])
assert len(pairs)==22
save(pairs,'F4_pairs.csv')
dev=df('F07',V/'14_tables/real_devices.csv','board=Z1778, scope=fund, route_id=741','空间组合件整件与单弧高度差')
save(dev[(dev.scope=='fund') & (dev.board=='Z1778')],'F3_F4_O0_devices.csv')
ref('F08',V/'05_numerical_convergence/README.md','mesh tiers and numerical evidence','原生数值证据、单因素与组合网格区分')
ref('F09',V/'02_native_rsoft_models/README.md','wavelength, index, core, launch and axes','RSoft 入射与标架、光学横截面')
ref('F10',V/'08_optical_database_v3/README.md','status, guard rules, validity','空间件与平面弧组的代理、计价上端及数值限制')
ref('F11',V/'09_board_evaluation/README.md','length, excess loss and receiver','整路 v3 规则、三导模与基模接收')
ref('F12',V/'11_loss_aware_milp/README.md','integer scaling; O0 to O3','光学优化口径、保守计价和整数化')
ref('F13',V/'10_crosstalk_validation/README.md','coverage, validity masks','未作完整端口级串扰认证')
ref('F14',V/'08_optical_database_v3/RSoft_7um_1310nm_OpticalDB_v3.0/release.json','release_id and sources','冻结光学数据库')
ref('F15',V/'14_tables/vertical_frequencies.csv','board, scope, height_um, count, per_channel_db','按普通升降高度拆分损耗')


# One receiver and a single optical database in each comparison.
hist=df('V01',V/'per_route_loss.csv','board, route_id, scope, seven *_db components, total_db','v3 历史板逐路表，12 板、两种接收、24576 行')
select=df('V02',M/'per_route_loss.csv','board, route_id, scope, route_hash, *_db','v3 O0–O7 逐路表')
reported=df('V03',V/'board_comparison.csv','board, scope, mean_db, p95_db, max_db, mean_through_power','历史整板汇总复核')
cert=df('V04',V/'milp_comparison.csv','objective, lifts, mean_db, p95_db, max_db, guarded_routes, board_sha256, gap','O 系列冻结几何指纹、目标、最优间隙')
shared=df('V05',M/'shared_pressure.csv','left, right, scope=fund, with_alpha_lo_db, with_alpha_hi_db','同一部件误差共同变化的压力区间，非置信区间')
ev=df('V06',M/'ceilings/evaluation.csv','board, profile, delta_mean_db, delta_peak_db','22 种确定性情景，含名义情景')
pareto=df('V07',V/'pareto_front.csv','lifts, mean_db, max_db, integer_upper/lower','按升降上限最小化均值，38 个解')
ref('V08',V/'optimality_certificate.json','groups, release, verified_baseline_sha256','冻结 v3 定价的 74 份解的证书索引')
ref('V09',V/'scripts/acceptance.py','scope, budgets, numeric, geometry, proof; --full without --record','离线重放脚本，无新仿真或布线求解')
ref('V10',W/'logs/acceptance.log','passed scope / budgets / numeric / geometry / proof','本次完整重放日志')
ref('V11',W/'O2/summary.json','geometry_sha256, per_route_sha256, finite_objective','O2 经归档导出工具重建的摘要')
ref('V12',V/'scripts/export_design.py','O2 / --check','按候选库路径编号和摘要无搜索重建')
ref('V13',V/'crosstalk_coverage.csv','direct_native_resolved, direct_native_worst_db','端口串扰缺失不可写成零')
ref('V14',M/'candidate_costs.csv','index, route_hash, guarded_blocks','候选库成本与缺细网格保护项')
ref('V15',V/'FINAL_REPORT.md','freeze and validity notes','锚定数值验证全貌，逐路统计以实际 CSV 为准')
ref('V16',V/'scripts/opt_problem.py','scipy.optimize and finite candidate sets','联合选择变量与约束')
ref('V17',V/'scripts/opt_lp.py','LP solver, costs and prices','浮点松弛与证书的边界')
assert len(hist)==24576 and len(select)==8*2048
ch=pd.concat([hist,select],ignore_index=True)
assert not ch.duplicated(['board','scope','route_id']).any()
cols='propagation_db planar_bend_db vertical_transition_db skew_turn_db through_ramp_db long_ramp_db crossing_db'.split()
checked(ch.total_db,ch[cols].sum(axis=1))
checked(ch.length_mm*.005,ch.propagation_db)
assert (ch.unknown_terms==0).all()
ch['spatial_db']=ch[['skew_turn_db','through_ramp_db','long_ramp_db']].sum(axis=1)
ch['power_ratio']=10**(-ch.total_db/10)
def pick(n,sc='fund'):
    return ch.loc[(ch.board==n)&(ch.scope==sc)].sort_values('route_id').set_index('route_id')
for sc in ['fund','guided']:
    a,b=pick('Z1778',sc),pick('O0',sc)
    assert (a.route_hash==b.route_hash).all()
    checked(a[cols],b[cols])
for name,r in cert[cert.board.isin(['O0','O1','O2','O3'])].set_index('board').iterrows():
    assert next(t['sha256'] for t in identity if t['design']==name)==r.board_sha256
    assert r.gap==0
assert (pareto.integer_lower==pareto.integer_upper).all() and len(pareto)==38
report=[]
for (name,sc),g in ch.groupby(['board','scope'],sort=False):
    assert set(g.route_id)==set(range(1,1025))
    x=g.total_db
    assert g.crossing_events.sum()%2==0
    z=dict(board=name,scope=sc,N=len(x),crossings=int(g.crossing_events.sum()/2),lifts=g.lifts.sum(),total_m=g.length_mm.sum()/1000,
           mean_db=x.mean(),median_db=x.median(),p95_db=x.quantile(.95,interpolation='linear'),max_db=x.max(),
           worst_id=g.loc[x.idxmax(),'route_id'],eta=g.power_ratio.mean(),equiv_db=-10*np.log10(g.power_ratio.mean()),
           routes_with_unconverged=(g.n_unconverged>0).sum(),routes_using_proxy=(g.n_proxy>0).sum(),
           **{s:g[s].mean() for s in cols+['spatial_db']})
    summary=reported[(reported.board==name)&(reported.scope==sc)]
    if not summary.empty:
        h=summary.iloc[0]
        checked([z['mean_db'],z['p95_db'],z['max_db'],z['eta'],z['crossings'],z['lifts']],[h.mean_db,h.p95_db,h.max_db,h.mean_through_power,h.crossings,h.lifts])
    else:
        h=cert[cert.board==name].iloc[0];prefix='' if sc=='fund' else 'guided_'
        for key0 in ['mean_db','p95_db','max_db']: checked(z[key0],h[prefix+key0])
    report.append(z)
summary=pd.DataFrame(report)
save(summary,'v3_summary.csv',S)
save(summary[summary.scope=='fund'],'F6_summary.csv')
save(ch[['board','scope','route_id','route_hash','length_mm','lifts','crossing_events']+cols+['spatial_db','total_db','power_ratio','n_unconverged','n_proxy']],'F5_F6_channels.csv.gz')
save(ev,'F6_scenarios.csv')
save(pareto[['lifts','board','mean_db','p95_db','max_db','gap']],'F6_frontier.csv')
save(shared,'v3_shared_stress.csv',S)
diffs=[]
for baseline,alternative in [('G4','variable_radius'),('variable_radius','Z8204'),('variable_radius','Z1778'),('Z8204','Z1778'),('Z2188','Z2177'),('O0','O1'),('O0','O2'),('O1','O2'),('O0','O3')]:
    for sc in ['fund','guided']:
        a=pick(baseline,sc);b=pick(alternative,sc);dd=b.total_db-a.total_db
        delta={k:float((b[k]-a[k]).mean()) for k in cols+['spatial_db']}
        checked(dd.mean(),sum(delta[k] for k in cols))
        diffs.append(dict(baseline=baseline,alternative=alternative,scope=sc,changed_hash=(a.route_hash!=b.route_hash).sum(),improved=(dd<-1e-9).sum(),tied=(abs(dd)<=1e-9).sum(),worsened=(dd>1e-9).sum(),
                  min_delta_db=dd.min(),max_delta_db=dd.max(),mean_delta_db=dd.mean(),peak_delta_db=b.total_db.max()-a.total_db.max(),relative_power_percent=100*(b.power_ratio.mean()/a.power_ratio.mean()-1),
                  **delta))
save(diffs,'v3_paired_differences.csv',S)
# Fixed-layout budget identity. The critical cost is per incident direction for the baseline,
# when the alternative has no crossing. This algebra does not change any simulated observation.
front=[]
for base,alt in [('variable_radius','Z8204'),('variable_radius','Z1778'),('variable_radius','O2')]:
    x=pick(base);y=pick(alt)
    assert y.crossing_events.sum()==0
    inc=x.crossing_events.mean()
    extra=(y.total_db-y.crossing_db).mean()-(x.total_db-x.crossing_db).mean()
    cost=x.crossing_db.mean()/inc
    checked(extra-cost*inc,y.total_db.mean()-x.total_db.mean())
    front.append(dict(reference=base,alternative=alt,incidences_per_channel=inc,delta_non_crossing_db=extra,mean_crossing_saved_db=x.crossing_db.mean(),actual_mean_per_incidence_db=cost,break_even_db_per_incidence=extra/inc,delta_total_db=extra-cost*inc))
save(front,'v3_break_even.csv',S)
# Fixed-component multiplier diagnostic and transmission definitions, no new propagation.
comb=[]
for model,df0 in [('legacy',legacy),('v3',ch[ch.scope=='fund'])]:
    for name,g in df0.groupby('board',sort=False):
        v=g.total_db
        comb.append(dict(model=model,board=name,receiver='fund',n=len(v),mean_db=np.mean(v),power_mean=np.mean(10**(-v/10)),equiv_db=-10*np.log10(np.mean(10**(-v/10))),naive_transform_of_mean=10**(-np.mean(v)/10)))
save(comb,'power_definitions.csv',S)
ref('G21',C/'05_native3d_abc/run_native3d_phase1/summary.json','history[0], 3275 to 3103','局部升降避让的直接代价，60 路合计多 132 次升降')
ref('G22',C/'05_native3d_abc/run_native3d_phase1/routes_l3d.json','routes, transitions','ABC 阶段实际几何')
for ident,item,loc,purpose in [
('F20','03_real_geometry_simulations/supplement/whole_routes.csv','selected routes','整路验证设置'),
('F21','06_physical_mechanism/whole/native_whole.csv','whole vs additive, 118','整路传播与器件加和差值'),
('F22','08_optical_database_v3/RSoft_7um_1310nm_OpticalDB_v3.0/frozen_crossings.csv','board, route_id, route_hash, events','v3 交叉登记表的覆盖边界，不包含 LA'),
('V18','11_loss_aware_milp/ceilings/process_costs.csv.gz','index, ten local prices','工艺敏感性记录，存在缺项'),
('V19','11_loss_aware_milp/ceilings/profile_costs.csv.gz','index, 22 profile prices','情景敏感性记录'),
('V20','11_loss_aware_milp/ceilings/process_filter.json','scenarios, maxima_ndb','十个局部过程的峰值限制'),
('V21','11_loss_aware_milp/ceilings/spec.json','groups.R3.ceilings_ndb','R3 和 R4 共用的其余 22 项峰值上限'),
('V22','11_loss_aware_milp/robust32/R4/solution.json','selected_indices, max_delta_ndb','R4 的最坏平均差目标'),
('V23','11_loss_aware_milp/robust32/R4/routes_ramp.json','routes','R4 实际选择的几何'),
('V24','11_loss_aware_milp/robust32/shared.csv','R4 vs O0','32 情景以外的共用部件扰动核对'),
('V25','11_loss_aware_milp/O0/solution.json','selected_indices','基准设计逐路选择索引'),
('V26','11_loss_aware_milp/E2/solution.json','selected_indices','排除缺细网格候选后的峰值优先解'),
('V27','11_loss_aware_milp/robust32/R4/verified_minimax.json','minimax','归档用整数界检查 minimax 和峰值限制')]:
    ref(ident,V/item,loc,purpose)
r4=df('V28',M/'robust32/R4/per_route_loss.csv','board=R4, scope=fund, route_id, component costs','R4 逐路分量与功率口径表，核算正文两张 v3 表')
assert len(r4)==2048 and not r4.duplicated(['scope','route_id']).any()
save(r4[['board','scope','route_id','route_hash','length_mm','lifts','crossing_events']+cols+['total_db']],'r4_route_budget.csv.gz',S)
ref('L11',L/'comparison.csv','stage=matched, mode=A or B, start, seed, geometry, validation','工程重布前的匹配搜索归档，区分 24 条记录与 12 条纳入记录')
ref('L12',L/'10_reports/search_budget.csv','seed=17/41/83, theta=5, A and B, steps and option_count','两臂相同条件下的非先导提议预算')
ref('L13',L/'experiment.py','issues, basis, score, gain, execute, run','核对两臂目标、种子、温度标定与互斥筛查')
ref('L14',L/'experiment_config.json','shared_geometry_proposals_per_arm, seeds','实验设定，使用旧预算，不能与 v3 混排')
for code,tag in [('L15','G4'),('L16','variable_radius'),('L17','G6'),('L18','G7')]:
    ref(code,L/('04_joint_geometry_optimization/'+tag+'_bank.json'),'moves: id, route, changes, old_angles, new_angles','匹配搜索替代项和邻路代价，G6/G7 不满足本文 450 µm 限制')
save(list(registry.values()),'实验数据来源核对表.csv',AUD)
print(len(registry),'evidence records |',len(ch),'verified channel × board × receiver rows |',len(edges),'within-family edges')
print(pd.DataFrame(front).round(7).to_string(index=False))
print('O2',ev[ev.board=='O2'][['delta_mean_db','delta_peak_db']].agg(['min','max']))

