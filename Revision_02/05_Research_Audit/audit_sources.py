"""Bind the revised manuscript to the archived records. No router, optimization, or electromagnetic simulation.
Run from Revision_02 with the original research folders available and recheck receipts present.
Standard library. To verify the included extracts alone, run ../04_Supplementary/verify.py.
"""
from pathlib import Path
import os,sys,json,csv,gzip,re,hashlib,collections
from collections import Counter
P=Path(__file__).resolve().parents[1]
U=P.parent
R=U.parent
W=P/'_work'
V=Path.home()/'.codex/worktrees/sp3d/1217-report-materials/experiments/RSoft_SPATIAL_BEND_LOSS_AND_OPTIMAL_ROUTING_1024'
C=R/'OpticalWaveguideRouter2D/experiments/COLD_START_20_HEIGHT_1024'
A=C.parent/'20H_G4_MULTI_ARC_ABLATION_FINAL_1024'
Z=R/'experiments/zero_crossing_1024'
H=R/'experiments/optimize_1024'
B=R/'1217-report-materials/experiments/variable_bend_radius_1024'
L=R/'LOSS_AWARE_NATIVE_3D_ROUTING_1024'
M=V/'11_loss_aware_milp'
def j(p):
    with open(p,encoding='utf-8-sig') as f:return json.load(f)
def rows(p):
    with (gzip.open if str(p).endswith('gz') else open)(p,'rt',encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
F=C.parent.parent/'four_side_1024'/'fanout1024'
I=C/'03_fanout_and_xy/run_initial_20h'
N=C/'04_initial_3d_and_e5_repair/nonc4_programme'
D=R/'experiments/direct_8204'
Y=P/'02_Figures'
S=P/'04_Supplementary'
Q=P/'05_Research_Audit'

import math,shutil,io
V=Path(os.environ.get("OE_SP3D",str(V)))
M=V/'11_loss_aware_milp'
RAW=Path(os.environ.get('OE_RAW',str(Path.home()/'sp3d_1212')))
v1=U/'05_Research_Audit'
reg={}
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def tag(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def record(idx,f,pos,topic):
    f=f.resolve()
    if f.is_relative_to(V):k='SP3D/'+f.relative_to(V).as_posix()
    elif f.is_relative_to(V.parent):k='SP3D_EX/'+f.relative_to(V.parent).as_posix()
    elif f.is_relative_to(RAW):k='RAW/'+f.relative_to(RAW).as_posix()
    else:k=f.relative_to(R).as_posix()
    assert idx not in reg and f.is_file(),(idx,f)
    reg[idx]=dict(ID=idx,source=k,locator=pos,purpose=topic,bytes=f.stat().st_size,sha256=sha(f))
    return f
def dump(f,obj):
    f.parent.mkdir(parents=True,exist_ok=True)
    f.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf8',newline='\n')
def write(f,data):
    assert data
    f.parent.mkdir(exist_ok=True,parents=True)
    bio=io.StringIO(newline='')
    wr=csv.DictWriter(bio,fieldnames=list(data[0]),lineterminator='\n')
    wr.writeheader();wr.writerows(data)
    if f.name.endswith('.gz'):f.write_bytes(gzip.compress(bio.getvalue().encode(),mtime=0))
    else:f.write_text(bio.getvalue(),encoding='utf-8-sig',newline='')
def address(k):
    if k.startswith('SP3D/'):return V/k[5:]
    if k.startswith('SP3D_EX/'):return V.parent/k[8:]
    if k.startswith('RAW/'):return RAW/k[4:]
    return R/k
def tol(a,b,e=1e-8):assert abs(float(a)-float(b))<e,(a,b,e)
for z in rows(v1/'实验数据来源核对表.csv'):
    f=address(z['source'])
    assert f.exists() and sha(f)==z['sha256'] and int(z['bytes'])==f.stat().st_size,(f,z['ID'])
    if z['ID']=='F16':z['purpose']='FullWAVE 文件入射。图 S3(b) 取半域 0.12 µm 三个点，图 S4(b) 检查网格变化'
    if z['ID']=='T07':z['purpose']='回查分组和端点弦交错估计'
    reg[z['ID']]=z
print('Source records verified',len(reg))
def link(idx):return address(reg[idx]['source'])
def connect(row,key):
    return ':'.join(row[key+'_'+k] for k in ('connector','row','column'))
orig=link('P01').parents[1]
files=[
 ('I01',orig/'build_inputs_report.json','topology, checks, source_z1, source_z2','研究者给定的人工配对及旋转展开'),
 ('I02',orig/'inputs/input_validation.json','passed, relation_counts','四边连接表核验'),
 ('I03',orig/'phase2_2d_selected/routes_1024.json','routes[i].source_endpoint, target_endpoint','初始程序抽取身份的记录载体。不得沿用旧高度字段或继承路径'),
 ('I04',orig.parent/'FANOUT_FIRST_Z2_MANUAL_VERIFIED_1024/assignment_1024.csv','manual_group, target_layer','368 路同边返回的八组人工指定分配'),
 ('I05',F/'common.py','190–232, _build_route_records, routes','端点身份读取方式'),
 ('I06',F/'coldstart20/run_initial.py','49–73, main','启动与耗时统计'),
 ('I07',F/'reheight21/assign21.py','93–164, 198–303','人工分组与非返回路线分配'),
 ('I08',F/'coldstart20/model20.py','allocate_z2_other, Z1_OTHER_PLAN, Z2_OTHER_PLAN','20 高度模型，容量与旧分配记录作用'),
 ('I09',F/'reheight21/run21.py','stage_b, _assemble_all, _replan_leads, stage_e','初始空几何的装配与失败处理'),
 ('I10',F/'fanout.py','plan_fanout','引线的候选试探与约束'),
 ('I11',I/'assignment_audit.json','baseline, manual_counts, plane_counts','输入表哈希、保留分组和层配额'),
 ('I12',I/'assignment_1024.csv','all 1024, route 741','实际分配表'),
 ('I13',I/'layer_planes.json','planes, interfaces, glass, z1_other_plan, z2_other_plan','20 个真实高度及板厚'),
 ('I14',I/'run.log','224–227, 292–end','失败编号、重布、总计时，不计独立验收'),
 ('I15',I/'validation.json','counts, checks, validation_pass, routes_file_sha256','独立规则检验及交点'),
 ('I16',I/'fanout_selected.json','selected.741','初始端部几何记录。最终值按 B01 实体核对'),
 ('I17',F.parent/'fslw/validate_fslw.py','STRICT_SINE_MIN, audit_route_pairs','同高横向合法交点最小锐角 5°'),
 ('I18',F/'reheight21/validate21.py','validate, check_crossings','原有全板检验器'),
 ('I19',F/'nonc4/run_nc.py','stage_b, initial_routes_for, assemble_all','重新分配试验冻结 368 路曲线'),
 ('I20',F/'nonc4/validate_nc.py','validate_experiment, patch_validator, _extra_checks','解除旋转共层约束后的原验收配置'),
 ('I21',F/'coldstart20/run_nonc4.py','prepare_profile, _validate_dir','20 高度下重新分层的实验入口'),
 ('I22',B/'03_experiments/run_e2_variable_radius.py','variable radius arm','参考布局多半径搜索'),
 ('I23',B/'04_validation/validate_candidate.py','11 checks','参考板半径下限与净距检验'),
 ('I24',Z/'paths.py','simple, paths, prepare','保留同边投影，其余重建'),
 ('I25',Z/'reproduce.py','MODE, stages','归档投影和早期损耗代理参与次序'),
 ('I26',Z/'evidence/u3.log','iteration 462','首个零冲突处'),
 ('I27',Z/'evidence/p1.log','first polish','首次局部变更'),
 ('I28',Z/'evidence/p6.log','second polish','最后阶段终值'),
 ('I29',D/'run.py','main','固定初代输入的倾斜转弯比较'),
 ('I30',D/'board.py','shape, prepare','清空占用后仍可调用既有走向'),
 ('I31',orig/'inputs/source/manual_z1_c4_full_section2.csv','source table','下排原始手定连接'),
 ('I32',orig/'inputs/source/manual_z2_c4_full_section2.csv','source table','上排原始手定连接'),
 ('I33',orig/'build_inputs.py','topology builder','生成研究端口表的步骤'),
 ('I34',F/'assemble.py','assemble_route','端口到平台的逐路拼接'),
]
for info in files:record(*info)
assert j(link('I02'))['passed'] and j(link('I01'))['validation']['passed']
ports=rows(Y/'data/F1_ports.csv')
p1=rows(link('P01'))
p3=sorted(j(link('I03'))['routes'], key=lambda x:x['route_id'])
a1=sorted(rows(link('I12')),key=lambda x:int(x['route_id']))
aa=j(link('I11')); old=sorted(rows(link('I04')),key=lambda x:int(x['route_id']))
assert len(ports)==len(p1)==len(p3)==len(a1)==len(old)==1024
assert aa['baseline']['sha256']==sha(link('I04'))
assert sum(int(t['route_id']) for t in p1)==524800
assert len({v[k]for v in ports for k in ['src','dst']})==2048
for i,(a,b,c,o,h) in enumerate(zip(ports,p1,p3,a1,old),1):
    assert i==int(a['route_id'])==int(b['route_id'])==c['route_id']==int(o['route_id'])==int(h['route_id'])
    for key,x in [('source','src'),('target','dst')]:
        assert a[x]==connect(b,key)==c[key+'_endpoint']==o[key+'_endpoint']
    for f,g in [('x0_mm','source_x_mm'),('x1_mm','target_x_mm'),('y0_mm','source_y_mm'),('y1_mm','target_y_mm')]:tol(a[f],o[g])
    tol(a['z_um'],float(o['interface_z_mm'])*1e3)
    assert o['manual_group']==h['manual_group'] and bool(o['manual_group'])==(b['relation']=='same')
    if o['manual_group']:assert int(o['target_layer'])==int(h['target_layer'])
assert Counter(v['relation'] for v in p1)=={'same':368,'adjacent':400,'opposite':256}
assert Counter(a['manual_group'] for a in a1 if a['manual_group'])==aa['manual_counts']
planes=j(link('I13'))
assert sorted(round(a['z_mm']*1000) for a in planes['planes'])==list(range(-325,626,50))
assert sum(x['assigned']for x in planes['planes'])==1024
assert all(x['is_interface']==(round(x['z_mm']*1000) in [25,525]) for x in planes['planes'])
assert sorted(set(z['c4_group_id']for z in a1)) and len(set(z['c4_group_id']for z in a1))==256
cold=j(link('B01'));init=cold['routes']
h=cold['joint_repair_history'];log=link('I14').read_text(encoding='utf-8-sig')
assert [a['world_valid'] for a in h]==[1021,1024] and h[0]['failed_route_ids']==[219,220,221] and h[-1]['lead_repair']
assert '[219, 220, 221]' in log and 'repaired=3/3' in log and 'stages=ABCDEF' in log
time=float(re.search(r'20-height cold start done in (.+?)s',log)[1])
assert time==269.9 and j(link('I15'))['routes_file_sha256']==sha(link('B01'))
assert j(link('I15'))['validation_pass']
print('Map, cold source and manual assignments verified')

# Validate initiation records using their respective acceptance policies.
crows=[];controls=[]
for name,seed,src in [('initial',None,I)]+[(f'seed{x}',x,N/f'E3_family_pure_sa_seed{x}') for x in (11,23,37,51)]:
    v=(W/'recheck' if seed is None else W/'family')/name/'validation.json'
    if v.is_file():
        rule=j(v)
    else:
        rule=j(Q/'checks'/f'{name}_receipt.json')
        if seed:rule['nonc4']={'manual_geometry_mismatch_count':rule['manual_geometry_mismatches']}
    assert sha(src/'routes_l3d.json')==rule['routes_file_sha256']
    assert rule['geometry_pass'] and rule['contract_pass'] and rule['validator_consistency_passed']
    if seed is not None:
        for key,n in [('B','routes_l3d.json'),('F','manual_frozen_check.json'),('A','assignment_1024.csv')]:
            record(f'R{seed}{key}',src/n,'routes or assignment','旋转约束解除，对应种子的原始输入与输出')
        v0=j(N/f'E3_summary_seed{seed}.json')
        assert v0['routes']==rule['routed'] and v0['crossing']['crossings']==rule['counts']['same_plane_crossings']
        assert rule['nonc4']['manual_geometry_mismatch_count']==0 and j(src/'manual_frozen_check.json')['frozen']
        assert v0['plan_predicted_crossings']==2273
        run_time=v0['elapsed_s']
    else:
        run_time=time;assert rule['counts']['same_plane_crossings']==12338 and rule['counts']['transitions']==1848
    dst=Q/'checks'/f'{name}_receipt.json'
    rlog={k:rule[k] for k in ['validator','validated_at','routes_file_sha256','routed','failed','geometry_pass','contract_pass','validation_pass','validator_consistency_passed','counts','violation_count','violation_counts_by_check','runtime_seconds']}
    if seed:rlog['manual_geometry_mismatches']=rule['nonc4']['manual_geometry_mismatch_count']
    dump(dst,rlog)
    record('RC'+str(seed or 0),dst,'counts, routed, failed, violation_count','第二版离线复验。全连通须另查 routed=1024')
    hist=Counter()
    raw=sorted(j(src/'routes_l3d.json')['routes'],key=lambda t:t['route_id'])
    assert len(raw)==1024
    for m,t in enumerate(raw,1):
        assert t['route_id']==m
        if t.get('parts'):
            assert t['source_endpoint']==ports[m-1]['src'] and t['target_endpoint']==ports[m-1]['dst']
            if seed and a1[m-1]['manual_group']:assert t['parts']==init[m-1]['parts']
            hcnt=sum(1 for u in t['parts'] if u['kind']=='transition')
            hist[hcnt]+=1
            assert hcnt in (0,2)
            for u in t['parts']:
                if u['kind']=='transition':assert abs(u['z1']-u['z0'])<=.45000001
            crows.append(dict(case=name,route_id=m,valid_geometry=1,lifts=hcnt,manual_group=a1[m-1]['manual_group']))
        else:crows.append(dict(case=name,route_id=m,valid_geometry=0,lifts='',manual_group=a1[m-1]['manual_group']))
    co=rule['counts']
    assert rule['routed']==sum(hist.values()) and rule['violation_count']==0
    assert co['transitions']==hist[2]*2
    controls.append(dict(case=name,seed=seed if seed else '',fixed_groups=368,frozen_curves=368 if seed else 0,
                         complete=int(rule['routed']==1024),routed=rule['routed'],missing=rule['failed'],
                         violations_on_routed=rule['violation_count'],crossings_on_routed=co['same_plane_crossings'],
                         direct=hist[0],two=hist[2],lifts_on_routed=2*hist[2],length_mm_on_routed=co['total_length_mm'],
                         run_s=run_time,matched_v3_mean_db='',route_file_sha256=rule['routes_file_sha256']))
assert sum(a['complete'] for a in controls[1:])==2
write(S/'Data/construction_runs.csv',controls);write(S/'Data/construction_routes.csv.gz',crows)
write(S/'Data/initial_repair.csv',[{k:r[k] for k in ['iteration','budget','lead_repair','assembled','world_valid','violations','assembly_failures','failed_route_ids']} for r in h])
write(S/'Data/initial_assignment.csv',[{k:r[k] for k in ['route_id','source_endpoint','target_endpoint','manual_group','manual_pattern','target_layer','target_z_mm','interface_z_mm','c4_group_id']} for r in a1])
print('Construction receipts',[(q['case'],q['routed'],q['lifts_on_routed'])for q in controls])
# Trace the parent board of the first archived 1,778 and document dependencies.
for idx,p,note in [
 ('H01','rebuild.py','实际父板和投影数'),('H02','geometry.py','历史走向、端点与调整后的投影候选'),('H03','seed.cpp','擦除旧占用后安装 215 或 208 条锁定曲线'),
 ('H04','search.cpp','173–222。投影区间和高度状态转移'),('H05','chain.cpp','移走阻路项与回退'),('H06','pivot.cpp','成组重新布置'),('H07','proof/direct.py','同高构造及嵌套 U 形半径'),
 ('H08','proof/direct_validation.json','215 路子集，不当作整板'),('H09','master/solve.py','完整路线去重与互斥'),
 ('H10','master/slim/proof.json','14 份输入、7,011 条路径、1,779 次证书'),('H11','master/slim/routes_ramp.json','合并前的父板'),
 ('H12','master/slim/validation.json','父板几何验收'),('H13','merge/slim/patches.json','唯一改动在 741 号'),('H14','merge/slim/routes_ramp.json','保留首份 1,778 次的几何'),
 ('H15','merge/slim/validation.json','连续变高后的整板验收'),('H16','merge/slim/routes.csv','逐条对比'),
 ('H17','merge/merge.py','重放选中的替换窗口'),('H18','merge/bend.py','斜弧与直线接合'),('H19','result/routes.csv','首份输入与最终组合比较'),
 ('H20','master/check.py','独立证书复查'),('H21','master/fast.py','候选库联合求解入口'),('H22','master/core/proof.json','四板组合，涉及起点分支'),
 ('H23','master/hybrid/proof.json','六板组合，支撑后续多分支'),('H24','master/newest/proof.json','八板组合与父库来源'),
 ('H25','runs/s2/validation.json','有限种子分支，源板指纹与结果'),('H26','runs/epsilon/validation.json','s2 的来源'),('H27','runs/f2/validation.json','进入核心库的一条实际来源'),
 ('H28','runs/s1/validation.json','215 条固定路径的分支'),('H29','merge/newest/validation.json','1,780 次输入之一，直接进入父库'),
 ('H30','master/slim/routes.csv','父库来源项及逐路数值'),('H31','runs/s2/run.log','确认先锁定然后补回的实际记录')]:
    record(idx,H/p,p,note)
for idx,p,note in [
 ('O01','O2/solution.json','先最大后平均的名义目标和选项'),('O02','O2/validation.json','整板组合独立验证'),
 ('O03','O2/routes_ramp.json','峰值优先重选的完整几何'),('O04','O0/validation.json','紧凑板几何复查'),
 ('O05','basis.json','v3 冻结及联合选择时间顺序'),('O06','O2/verified_bound.json','整数目标及下界'),
 ('O07','README.md','整路成本与敏感性定义')]:
    record(idx,M/p,p,note)
for z in ['slim_certificate','r741_merge','geometry_proof','v3_acceptance','independent_levels','family_recheck']:
    record('QA_'+z,Q/'checks'/(z+'.log'),'final lines','第二版复算输出')
assert sha(link('B14'))==sha(link('O03'))
def readbd(f):return sorted(j(f)['routes'],key=lambda x:x['route_id'])
def verify_file(folder):
    v=j(folder/'validation.json')
    f=next(folder/x for x in ('routes_ramp.json','routes_spatial.json') if (folder/x).exists())
    assert sha(f)==v['board_sha256'],str(f)
    assert v['routes']==1024 and v['port_poses']==2048 and v['experimental_geometry_pass']
    assert v['same_plane_crossings']==v['clearance']['violations']==v['clearance']['unresolved']==0
    return v
for loc in ['master/slim','merge/slim','result','master/core','master/hybrid','master/newest','merge/newest','runs/s2','runs/epsilon','runs/f2','runs/s1']:
    verify_file(H/loc)
for loc in ['O0','O2']:verify_file(M/loc)
first=readbd(link('H14'));prior=readbd(link('H11'));compact=readbd(link('B12'))
assert sha(link('H11'))==j(link('H15'))['source_sha256']
assert sha(link('H13'))==j(link('H15'))['patches_sha256']
assert sha(link('H14'))==j(link('G14'))['inputs'][0]['board_sha256']
assert j(link('G14'))['inputs'][0]['lifts']==1778 and j(link('G14'))['inputs'][1]['lifts']==1779
assert sha(link('B11'))==sha(link('B12'))
assert [i+1 for i,(a,b) in enumerate(zip(first,prior))if tag(a)!=tag(b)]==[741]
assert sum(tag(a)!=tag(b)for a,b in zip(first,compact))==204
assert first[740]==compact[740]
assert j(link('H25'))['source_sha256']==j(link('H26'))['board_sha256']
assert j(link('H27'))['source_sha256']==j(link('H25'))['board_sha256']
assert j(link('H29'))['source_sha256']==j(H/'master/newest/validation.json')['board_sha256']
patches=j(link('H13'));changed=patches['changes'][0]
assert patches['counts']['selected']==1 and changed['route_id']==741
tol(changed['height_mm'],.15)
assert [x['kind']for x in first[740]['parts']]==['flat','through_ramp','flat','transition','flat']
arc=next(x for x in changed['pieces']if x['kind']=='tilted_arc')
assert arc in first[740]['parts'][1]['pieces'];tol(arc['radius_mm'],15.3,0.0001)
chain=[];variant={};catalog={}
for folder in ['master/core','master/hybrid','master/newest','master/slim','result']:
    v0=verify_file(H/folder)
    pf=j(H/folder/'proof.json')
    assert v0['lower_bound']==v0['upper_bound']==v0['lifts']
    for o,x in enumerate(pf['inputs']):
        f=(H/folder/x['directory']/x['file']).resolve()
        assert x['board_sha256']==sha(f),f
        inp=readbd(f);count=sum(t['kind']!='flat'for r in inp for t in r['parts'])
        assert count==x['lifts'],(f,count,x['lifts'])
        chain.append(dict(output=folder,input_index0=o,source=f.relative_to(H).as_posix(),input_lifts=count,
                          input_sha256=sha(f),unique_routes=v0['unique_variants'],output_lifts=v0['lifts'],output_sha256=v0['board_sha256']))
        if folder=='result':
            for u in inp:
                z=tag(u);variant[z]=(u['route_id'],count);catalog[z]=u 
assert len(variant)==9427 and sum(a['output']=='result' for a in chain)==24
write(S/'Data/library_lineage.csv',chain)
print('Lineage',len(chain),'verified inputs including',len(variant),'unique routes')


# Identity of the v3 models and the actual geometry of each input.
record('O08',RAW/'old.json','variable_radius, all 1024 parts','v3 实际调用的历史投影，去掉平台上的管理字段')
record('O09',V/'scripts/legacy.py','geometry reduction','旧路径输入规范')
record('O10',M/'O0/solution.json','selected_indices','纯几何基准')
record('I35',Z/'result/validation.json','validation_pass, geometry_sha256','初代的两种验收检验')
record('I36',F/'layer2d.py','paths','平面走向与冲突处理')
def normV(x):
    return [({k:u[k]for k in ('kind','z_mm','primitives')} if u['kind']=='flat' else u) for u in x['parts']]
def crlf(f):
    return hashlib.sha256(f.read_bytes().replace(b'\r\n',b'\n').replace(b'\n',b'\r\n')).hexdigest()
vv=next(a for a in j(link('G09'))['candidates'] if a['label']=='E2_V2_multi_radius_final')
assert crlf(link('B05'))==vv['routes_sha256']
assert vv['supplementary_pass'] and all(vv['checks'].values()) and vv['frozen_violation_counts_by_check']==dict(radius=589)
ez=j(link('I35'))
assert ez['validation_pass'] and ez['supplementary_11_pass'] and ez['zero_crossing_pass'] and j(link('G11'))['clearance_pass']
assert ez['geometry_sha256'] in [sha(link('B08')),crlf(link('B08'))]
bd={'Base':init,'V':readbd(link('B05')),'Z8204':readbd(link('B08')),'O0':compact,'O2':readbd(link('O03'))}
av=j(link('O08'))['variable_radius']
assert all(x['parts']==normV(y) for x,y in zip(av,bd['V']))
def drawtag(k):return {'O0':'Z1778'}.get(k,k)
for name,b in bd.items():
    with gzip.open(Y/f'data/F5_{drawtag(name)}.json.gz','rt') as inp: plots=json.load(inp)
    assert len(plots)==len(b)==1024
    for m,(a,r,q) in enumerate(zip(ports,b,plots),1):
        assert int(a['route_id'])==r['route_id']==q['route_id']==m
        assert a['src']==r['source_endpoint'] and a['dst']==r['target_endpoint']
        assert r['parts']==q['parts']
        for side in ['start','end']:tol(r[side+'_z_mm']*1000,a['z_um'])
dump(Y/'data/r741_parent.json',{k:prior[740][k]for k in ('route_id','parts')})
print('Figure inputs, poses and reference format verified')
# Reconcile the reconfigured path prices and the final selections for both receivers.
short={'variable_radius':'V','Z8204':'Z8204','O0':'O0','O2':'O2'}
sels={n:j(link(x))['selected_indices']for n,x in [('O0','O10'),('O2','O01')]}
candidates=rows(link('V14'));cost={r['route_hash']:r for r in candidates}
assert len(candidates)==len(cost)==9427 and set(cost)==set(variant)
for i,r in enumerate(candidates):
    r0=variant[r['route_hash']][0]
    assert int(r['index'])==i and int(r['route_id'])==r0 and int(r['unknown'])==0
    assert int(r['mean_cost_ndb'])==round(float(r['fund_db'])*1e9)
    for k,ids in sels.items():
        r[k+'_selected']=int(int(r['variant'])==ids[r0-1])
        if r[k+'_selected']:assert r['route_hash']==tag(bd[k][r0-1])
for k in sels:assert sum(r[k+'_selected'] for r in candidates)==1024
a0=cost[tag(prior[740])];a1c=cost[tag(first[740])]
assert [int(r['index'])for r in (a0,a1c)]==[7066,7059]
assert [int(r['lifts'])for r in (a0,a1c)]==[3,2]
assert a1c['O0_selected']
write(S/'Data/library_costs.csv.gz',candidates)
write(S/'Data/patch_741.csv',[a0,a1c])
peaks={}
for r in candidates:
    m=int(r['route_id']);peaks[m]=min(peaks.get(m,10**11),int(r['mean_cost_ndb']))
assert len(peaks)==1024 and max(peaks.values())==peaks[610]==1394420792
pf2=j(link('O06'))
assert pf2['cap']==1778 and pf2['peak_ndb_constraint']==peaks[610]
assert sum(int(r['mean_cost_ndb'])*r['O2_selected'] for r in candidates)==pf2['lower']==pf2['upper']==814614351730
assert sum(int(r['lifts'])*r['O2_selected']for r in candidates)==1778
assert sum(int(r['lifts'])*r['O0_selected']for r in candidates)==1778
print('Port-matched route library and optical selectors verified',a0['fund_db'],a1c['fund_db'])


parts=['propagation_db','planar_bend_db','vertical_transition_db','skew_turn_db','through_ramp_db','long_ramp_db','crossing_db']
lrows=[];nominal={};metrics=[]
def mean(seq):return math.fsum(seq)/1024
def pct95(arr):
    t=sorted(arr);n=(len(t)-1)*.95;a=int(n)
    return t[a]+(t[a+1]-t[a])*(n-a)
def val(a,k):return float(a[k])
allrows=rows(link('V01'))+rows(link('V02'))
for key,k in short.items():
    for scope in ['fund','guided']:
        sel=sorted([r for r in allrows if r['board']==key and r['scope']==scope],key=lambda x:int(x['route_id']))
        assert len(sel)==1024,(k,scope,len(sel))
        if scope=='fund':nominal[k]=sel
        for m,(a,u) in enumerate(zip(sel,bd[k]),1):
            assert int(a['route_id'])==m
            assert a['route_hash']==tag(av[m-1] if k=='V' else u),(k,m)
            assert int(a['lifts'])==sum(z['kind']!='flat' for z in u['parts'])
            assert int(a['unknown_terms'])==0
            tol(a['total_db'],sum(val(a,f)for f in parts))
            tol(a['propagation_db'],.005*val(a,'length_mm'))
            if k in sels:
                z=cost[a['route_hash']]
                assert z[k+'_selected']
                tol(a['total_db'],z[scope+'_db'])
            lrows.append({**a,'board':k})
        losses=[val(a,'total_db') for a in sel];ex=sum(int(a['crossing_events'])for a in sel)
        assert ex==int(k=='V')*2532
        hist=Counter(int(a['lifts'])for a in sel)
        metrics.append(dict(board=k,scope=scope,connected=len(sel),same_level_events=ex//2,
            changes=sum(i*w for i,w in hist.items()),histogram=json.dumps(dict(sorted(hist.items())),separators=(',',':')),
            total_length_m=math.fsum(val(a,'length_mm')for a in sel)/1000,
            mean_db=mean(losses),p95_db=pct95(losses),peak_db=max(losses),peak_id=losses.index(max(losses))+1,
            equal_input_transmission=mean(10**(-x/10)for x in losses),
            affected_unconverged=sum(int(a['n_unconverged'])>0 for a in sel),
            **{f:mean(val(a,f)for a in sel)for f in parts}))
assert len(lrows)==8192
write(S/'Data/route_optics.csv.gz',lrows);write(S/'Data/board_metrics.csv',metrics)
noms={v['board']:v for v in metrics if v['scope']=='fund'}
for k,t in zip(noms,[1.039970,1.320832,.804113,.795522]):tol(noms[k]['mean_db'],t,.5e-6)
assert [noms[k]['changes']for k in noms]==[1950,8204,1778,1778]
comparisons=[];switch=[];distro=[]
for i,(va,zb,co,op) in enumerate(zip(*nominal.values()),1):
    a,b,c,d=[val(x,'total_db')for x in (va,zb,co,op)]
    comparisons.append(dict(route_id=i,V_db=a,Z8204_db=b,O0_db=c,O2_db=d,Z8204_minus_V_db=b-a,V_minus_O0_db=a-c,O0_lt_V_lt_Z8204=int(c<a<b)))
    if co['route_hash']!=op['route_hash']:
        switch.append(dict(route_id=i,from_sha=co['route_hash'],to_sha=op['route_hash'],from_lifts=co['lifts'],to_lifts=op['lifts'],
            delta_lifts=int(op['lifts'])-int(co['lifts']),delta_length_mm=val(op,'length_mm')-val(co,'length_mm'),delta_db=d-c,
            **{'delta_'+f:val(op,f)-val(co,f)for f in parts}))
    if i in (610,741):
        for k,g in nominal.items():distro.append({**g[i-1],'board':k})
assert sum(a['O0_lt_V_lt_Z8204']for a in comparisons)==698 and len(switch)==452
assert Counter(a['delta_lifts']for a in switch)=={-1:11,0:430,1:11}
assert sum(a['delta_db'] < -1e-10 for a in switch)==336 and sum(a['delta_db']>1e-10 for a in switch)==109
write(S/'Data/channel_comparison.csv',comparisons)
write(S/'Data/library_switches.csv',switch)
write(S/'Data/channels_610_741.csv',distro)
contributions=[]
for original,alternative in [('V','Z8204'),('V','O0'),('O0','O2')]:
    f,g=[noms[m]for m in (original,alternative)]
    delta=f['mean_db']-g['mean_db']
    saved=f['propagation_db']-g['propagation_db'];cro=f['crossing_db']-g['crossing_db']
    bend=math.fsum(f[m]-g[m]for m in parts[1:-1])
    tol(delta,saved+cro+bend)
    contributions.append(dict(original=original,alternative=alternative,mean_reduction_db=delta,propagation_db=saved,
        crossing_db=cro,bends_and_height_changes_db=bend,propagation_share=saved/delta,crossing_share=cro/delta,
        bends_and_height_changes_share=bend/delta,equal_input_relative_increase=g['equal_input_transmission']/f['equal_input_transmission']-1))
write(S/'Data/differences.csv',contributions)
ev=[a for a in rows(link('V06'))if a['board']=='O2']
rk=rows(S/'Data/O2_scenario_rank.csv')
assert len(ev)==len(rk)==22 and len(set(a['profile']for a in ev))==22
for a in ev:
    b=next(t for t in rk if t['profile']==a['profile'])
    for k in ('lifts','mean_db','peak_db','delta_mean_db','delta_peak_db','worst_id'):tol(a[k],b[k])
    assert float(a['delta_mean_db'])<0
    if a['profile']=='v3':
        for field in ['mean_db','peak_db']:
            tol(a[field],noms['O2'][field]);tol(a['reference_'+field],noms['O0'][field])
assert sum(float(a['delta_peak_db'])>0 for a in ev)==11
for a in metrics[::2]:print(*(str(a[k])for k in ('board','mean_db','peak_db','peak_id','total_length_m','equal_input_transmission')))
print('Audited gains',contributions[1])
print('Board metrics verified.')


# Compare the original port-access choices to the assembled final curves, before/after the joint repair.
ass=j(link('I16'))['selected']
delta=[]
for t in init:
    i=t['route_id']
    if not t.get('n_transitions'):continue
    for side in ['source','target']:
        old_r=ass[str(i)][side];neww=t['lead_'+side+'_mm']
        oldw=old_r['lead_mm']
        if neww==oldw:continue
        start=old_r['end_xy'];q=t['parts'][1 if side=='source'else -2]
        fin=q['end'if side=='source'else 'start']
        tol(math.dist(start,fin),7.75);tol(oldw,.25);tol(neww,8.)
        delta.append(dict(route_id=i,side=side,endpoint_id=old_r['endpoint_id'],lead_before_mm=oldw,lead_after_mm=neww,
            x_before_mm=start[0],y_before_mm=start[1],x_after_mm=fin[0],y_after_mm=fin[1],z_um=round(1000*old_r['target_z_mm']),displacement_mm=round(math.dist(start,fin),12)))
assert Counter(v['route_id']for v in delta)=={219:2,220:2,221:2}
write(S/'Data/lead_repair.csv',delta)
record('I37',A/'PROTOCOL.md','sections 1–3','组合圆弧开关，仅其中一例是 10 号的短 S 弯')
for code,index in [('off','T11'),('on','T12')]:
    q0=readbd(link(index))[9]
    assert q0['route_id']==10 and q0['parts']==j(Y/f'data/F3_shortS_{code}.json')['parts']
for k,lifts,values in [('O0',3,[-300,100,200]),('O2',4,[-300,250,-50,100])]:
    a=bd[k][609]
    z=[round((w['z1']-w['z0'])*1000)for w in a['parts']if w['kind']=='transition']
    assert z==values and len(z)==lifts
    opt={int(x['height_um']):float(x['fund_db'])for x in rows(S/'Optics/data/height_counts.csv')}
    tol(sum(opt[abs(x)]for x in z),nominal[k][609]['vertical_transition_db'])
print('Six leads and matched route-610 component costs verified')


# Supply the evidence for an offline replay without re-running a search.
def putgz(f,b): 
    f.parent.mkdir(parents=True,exist_ok=True)
    f.write_bytes(gzip.compress(b,compresslevel=6,mtime=0))
def zipobj(f,o):putgz(f,json.dumps(o,separators=(',',':'),sort_keys=True,allow_nan=False).encode('utf8'))
for idx,f,at,description in [
    ('I38',I/'process_rules.json','spacing','80 与 50 µm 中心线规则，芯层尺寸另计'),
    ('I39',B/'02_engine/vbr/geometry.py','656–667','可变半径候选的 62 µm 采样筛选'),
    ('I40',B/'03_experiments/run_e3_structures.py','part_b','面内结构族试验，分母为主体数'),
    ('I41',B/'report.md','§6.2','空板的另一种含义，不计为整板完成'),
    ('I42',H/'runs/s1/run.log','66,105–108','相同数字的中间迭代，起点含历史路径'),
    ('I43',H/'runs/s3/run.log','240–241','历史搜索的另一组中间值'),
    ('I44',Q/'checks/second_pass.json','summary','第二次查找的范围及数字排查'),
    ('O11',M/'cliques.json.gz','all','候选的互斥团，回查完整 62,871 条冲突'),
    ('O12',M/'O2/bound.json.gz','tree, cg','峰值约束下最小平均损耗的整数证书'),
    ('O13',V/'scripts/opt_replay.py','verify, reduce','原工程整数检验逻辑'),
    ('O14',U/'04_Supplementary/Optics/data/v3_route_totals.csv','common boards','第一版按原始器件组成核对的整路数值'),
    ('O15',U/'04_Supplementary/Optics/data/v3_contrasts.csv','same three designs','共用器件价格变动的范围')]:
    record(idx,f,at,description)
for name,b in bd.items():zipobj(Y/f'data/F5_{drawtag(name)}.json.gz',b)
dest=S/'Geometry/Proof'
dest.mkdir(exist_ok=True,parents=True)
for code,name in [('O11','cliques.json.gz'),('O12','optical_bound.json.gz'),('O06','optical_receipt.json'),('O01','optical_solution.json')]:
    shutil.copyfile(link(code),dest/name)
putgz(dest/'geometry_proof.json.gz',link('G14').read_bytes())
zipobj(dest/'candidates.json.gz',[catalog[t['route_hash']]for t in candidates])
zipobj(dest/'parent_741.json.gz',prior[740])
write(S/'Optics/data/v3_route_totals.csv',[r for r in rows(link('O14')) if r['board']in ['variable_radius','Z1778','Z8204']])
write(S/'Optics/data/v3_contrasts.csv',[r for r in rows(link('O15')) if (r['left'],r['right'])in [('variable_radius','Z1778'),('Z8204','variable_radius')]])
# Preserve all discrete optical decisions, including the 22 existing stress tests.
record('O16',V/'01_geometry_extraction/route_recipes.csv.gz','LIB, variable_radius, Z8204, Z1778','光学元件清单，按路径指纹与器件键关联')
record('O17',S/'Optics/data/crossing_nodes.csv','F_db x angle_deg, both receivers','交叉角响应，供解析交点复算')
codes={'LIB':'LIB','variable_radius':'V','Z8204':'Z8204','Z1778':'O0'}
recipes=[];used=set()
for t in rows(link('O16')):
    if t['board'] not in codes:continue
    b=codes[t['board']]
    keys=json.loads(t['planar_ids'])+json.loads(t['vertical_ids'])+[a[1] for a in json.loads(t['special'])]
    used.update(keys)
    recipes.append(dict(board=b,index=t['index'],route_id=t['route_id'],route_hash=t['route_hash'],
                        length_mm=t['length_mm'],lifts=t['lifts'],component_ids=json.dumps(keys,separators=(',',':'))))
assert Counter(r['board'] for r in recipes)==dict(LIB=9427,V=1024,Z8204=1024,O0=1024)
data=[{k:t[k]for k in ['id','kind','geometry_sha256','height_um','fund_db','guided_db','fund_status','guided_status']}
        for t in rows(link('F17')) if t['id'] in used]
assert len(data)==len(used)
write(S/'Data/component_prices.csv.gz',data)
write(S/'Data/route_recipes.csv.gz',recipes)
profiles=rows(link('V19'))
assert len(profiles)==len(candidates)
for c1,c2 in zip(candidates,profiles):
    assert all(c1[k]==c2[k] for k in ['index','route_id','route_hash'])
    assert int(c1['mean_cost_ndb'])==int(c2['v3'])
write(S/'Data/profile_costs.csv.gz',profiles)
print('Archived',len(recipes),'recipes,',len(used),'component keys and',len(profiles),'x 22 costs')
# Independently regenerate the integer prices in V19 from the 19 archived
# field/response ledgers named in the original specification.
spec=j(record('O18',M/'ceilings/spec.json','profiles, sources, cost_unit','22 列来源与整数刻度'))
for n,nm in enumerate(['opt_ceiling','opt_compare','wave_collect','wave_stress','process_stress','sem','sem_forward','dynamic_paths'],19):
    record(f'O{n}',V/f'scripts/{nm}.py','configuration and scoring','整路近似模型、参数与列定义')
assert set(spec['profiles'])==set(profiles[0])-{'index','route_hash','route_id'}
assert len(spec['profiles'])==22 and len(spec['sources'])==19
seq=None
for z,(rel,digest) in enumerate(spec['sources'].items(),1):
    f=record(f'SP{z:02}',V/rel,'all candidate-specific values','敏感性压力测试整路响应，名义账本外')
    assert sha(f)==digest
    label=f.name.split('.')[0]
    if label=='coherent_paths':
        lookup={v['seq_key']:v for v in rows(f)}
        for i,item in enumerate(profiles):
            for tier in 'MFU':
                x=float(lookup[seq[i]][tier+'_fund_db'])+.005*float(candidates[i]['length_mm'])
                assert round(1.e9*x)==int(item['dynamic_'+tier])
    else:
        a=rows(f)
        assert len(a)==9427
        isbase=label.endswith('_LIB')
        if isbase:label=label[:-4]
        if seq is None:seq=[v['seq_key']for v in a]
        fac=.999 if label.endswith('scale_minus') else 1.
        for i,(r,item) in enumerate(zip(a,profiles)):
            assert r['route_hash']==item['route_hash'] and int(r['index'])==i and r['seq_key']==seq[i]
            assert r['id' if isbase else 'route_id']==item['route_id']
            tol(r['length_mm'],fac*float(candidates[i]['length_mm']),1.e-7)
            x=(float(r['fund_db'])+.005*float(candidates[i]['length_mm'])) if isbase else float(r['fund_total_db'])
            assert round(1.e9*x)==int(item[label])
frozen={tagname:{int(x['route_id']):profiles[int(x['index'])] for x in candidates if x[tagname+'_selected']} for tagname in sels}
detail=[]
for a in rk:
    prof=a['profile']
    by={k:{i:int(w[prof]) for i,w in obj.items()}for k,obj in frozen.items()}
    u,v=by['O0'],by['O2']
    ids=sorted({421,610,611,643,max(u,key=u.get),max(v,key=v.get)})
    for i in ids:
        detail.append(dict(rank=a['rank'],profile=prof,route_id=i,O0_index=frozen['O0'][i]['index'],O2_index=frozen['O2'][i]['index'],
                           O0_db=u[i]/1.e9,O2_db=v[i]/1.e9,route_delta_db=(v[i]-u[i])/1.e9,
                           O0_peak_id=max(u,key=u.get),O2_peak_id=max(v,key=v.get),board_delta_db=(max(v.values())-max(u.values()))/1.e9))
    if prof.endswith('width_plus'):
        assert max(u,key=u.get)==610 and max(v,key=v.get)==421 and v[610]<u[610]<v[421]
write(S/'Data/profile_worst_routes.csv',detail)
print('Reconstructed 207,394 integer prices across all 22 profiles, including 19 original response ledgers.')
write(Q/'实验数据来源核对表.csv',list(reg.values()))
print(len(reg),'source records matched. Optical and height certificates exported.')

