from roots import *
import math
D=S/'Data'
raw={a['ID']:a for a in rows(Q/'实验数据来源核对表.csv')}
out=[]
def add(place,measure,actual,basis,artifact,scope):
    r=[f'N{len(out)+1:02d}',place,measure,actual,basis,artifact,scope]
    ids=basis.split()
    for q in ids:assert q in raw,q
    for f in artifact.split():assert (P/f).is_file(),f
    out.append(r)
def ad(pl,metric,val,sources,files,note):
    a=[]
    for f in files.split():
        if f.startswith('Q/'):a.append('05_Research_Audit/'+f[2:])
        elif f.startswith('Y/'):a.append('02_Figures/data/'+f[2:])
        else:a.append('04_Supplementary/'+('Data/' if '/'not in f else '')+f)
    add(pl,metric,str(val),sources,' '.join(a),note)
def tab(file,headers,out,intro):
    with (Q/(file+'.csv')).open('w',encoding='utf-8-sig',newline='')as f:
        z=csv.writer(f,lineterminator='\n')
        z.writerow(headers);z.writerows(out)
    m=['# '+file,'','**Internal research draft — Not for submission**','',intro,'',
    '档案 ID 对应[原始文件与定位](实验数据来源核对表.csv)。表内文件可直接打开或用脚本读取。未压缩的 CSV 使用 UTF-8。','','| '+' | '.join(headers)+' |','|'+'---|'*len(headers)]
    for r in out:
        a=r[:]
        if file.startswith('数字'):
            a[5]='、'.join('['+Path(f).name+'](../'+f+')' for f in r[5].split())
        m.append('| '+' | '.join(x.replace('|','∣')for x in a)+' |')
    (Q/(file+'.md')).write_text('\n'.join(m)+'\n',encoding='utf8',newline='\n')
    print(file,len(out))
ad('摘要、§2、图1','端口表来源与身份','64 个连接器 × 2 排 × 16 列，端口间距 250 µm。2,048 个端点仅使用一次，1,024 对','P01 P02 I01 I02 I31 I32 I33','Y/F1_ports.csv Q/端口版本比对.csv','比对 route_id、方向、两端编号和姿态。采用 P01。P04 仅 76 对无向匹配，P05 仅 513 路同号同向')
ad('§2、S1','关系类型','同边 368，邻边 400，对边 256。下排 512 路、上排 512 路','P01 P02 I02','Y/F1_ports.csv','按两侧边名与源高度统计，每对只计一次')
ad('§2、图1','物理空间','150 × 150 × 1 mm³，板厚坐标 −350 至 650 µm，20 个水平高度 −325 至 625 µm，间隔 50 µm。接口 25、525 µm','P02 P03 I08 I13','Y/F1_stack.json Y/F1_ports.csv','接口已经包含在 20 个高度内。最近水平中心至面的标称距离为 25 µm')
ad('§2、式1','单次升降','R ≥ 15 mm，单次高度差上限 450 µm。R = 15 mm、h = 0.05 mm 时水平跨度 %.9f mm'%math.sqrt(.05*(60-.05)),'P03 I13 I18 I34','Y/F5_Base.json.gz Geometry/curve_metrics.py','单调变高一次计一，跨多个高度不按层数累加。需要返回时另计一次')
ad('§2、S1','间距与交点','同高平面中心距 80 µm（设计宽度 50 + 间隙 30），其余三维中心距 50 µm。参考板采样筛选 62 µm','P03 I17 I18 I23 I38 I39','Q/checks/initial_receipt.json','允许交叉时同高孤立横交最小锐角 5°。零同层交叉规则取消例外。62 µm 是搜索缓冲，7 µm 是光学芯宽')
ad('§3.1、表S1','分组与配额','返回 368 路分为 64×4、16×2、40×2。其余 656 路按四路旋转组分配，对边 52×4+48，邻边 56×4+64×2+48','I03 I04 I05 I07 I08 I11 I12','initial_assignment.csv','查 manual_group、target_z_mm、c4_group_id。初始构造不继承整条三维路径')
ad('图1、图2(b)','构造的 741 路','E02:2:8 (150,16.375) → N08:2:2 (68.875,150) mm，接口 525 µm，主体 575 µm，初段 0.25 mm，转弯半径 15 mm','B01 P02 I12 I16','Y/F1_ports.csv Y/F5_Base.json.gz','沿东边内法向到 x = 148.01867 mm，切向向西。图 1 虚线只标端点配对')
ad('图2(b)','图示允许交点','741 路有 44 个同高交点，其中与 861 路在 (88.125,16.375) mm 处 90° 相交','B01 I15 RC0','Y/initial_741.csv Geometry/curve_metrics.py','曲线解析求交，复数交点按实际位置去重')
ad('§3.1、图S1、表S3','短 S 形的一例','10 路横移 8.75 mm，所需前向距离 %.5f mm。完整路径 199.93 → 152.34 mm'%math.sqrt(8.75*(60-8.75)),'T09 T11 T12 I37','Y/F3_shortS_off.json Y/F3_shortS_on.json Geometry/ablation_pairs.csv','第一对种子。开关针对整类组合圆弧，不能把整板降幅全归给这一个弯')
ab=[w for w in rows(S/'Geometry/ablation_pairs.csv')if w['group']=='primary']
assert len(ab)==3
a,b=[sum(int(w[t]) for w in ab)/3 for t in ('off','on')]
ad('图S1、表S3','组合圆弧配对','三次各始于 4,548 个同层交点。均值 %.1f → %.1f，降低 %.2f%%'%(a,b,100*(1-b/a)),'T09 I37','Geometry/ablation_pairs.csv','名义候选预算 24,000，按最后一批完结的实际次数列出。未直接检验损耗')
ad('§3.1、图2(a)、S1','重布','首次接通 1,021，未接通 219、220、221。六端引线 0.25 → 8 mm，落点 2.69745 → 10.44745 mm，预算 600 → 1,200','I06 I09 I10 I14 I16 B01','initial_repair.csv lead_repair.csv','顺序种子由 0 变 1。修复前后在同一构造中，不能拆成独立样本')
ad('表1、S1','仅端口起布','主 5、对照 5、先导 1 仅为待查分组。各项 NA，无成功率估计','I40 I41 I42 H31 I43 I44','Q/逐种子待核表.csv Geometry/intermediate_counts.csv Q/空板检索与更正.md','2,040 和 1,995 仅为线索。不得据此补齐论文表格')
for n,r in enumerate(rows(D/'construction_runs.csv')):
    seed=r['seed']
    spec='I14 I15 B01 RC0' if not n else f'T0{n+2} R{seed}B R{seed}F R{seed}A RC{seed} I19 I20 I21'
    desc='无预铺整路，给定分组' if not n else '冻结 368 路，种子 '+seed
    actual='{routed}/1024，已布违规 {violations_on_routed}，同层交点 {crossings_on_routed}，0 次 {direct} 路、2 次 {two} 路，共 {lifts_on_routed} 次，{run_s} s'.format(**r)
    ad('表1、表S2',desc,actual,spec,'construction_runs.csv construction_routes.csv.gz Q/checks/'+r['case']+'_receipt.json','缺失通道不计入分布。验收和全通分别核对。无同口径 v3 损耗')
ad('S1','弦交错代价','四次重新分配均估计 2,273 个弦冲突','T03 T04 T05 T06 G05','construction_runs.csv','仅用于初筛。实际曲线交点须重新计算')
ad('§3.2、式S1、S2','可达状态','20 个高度，每次沿直线跨 1 至 9 个间距，阻挡时可成组移出重排','H01 H02 H03 H04 H05 H06 H07 H08','Geometry/curve_metrics.py','旧走向和同高子集都是先验。公式为搜索决策的简写，权重随分支改变')
ad('S3、表S4','候选形成','两分支保留 215 或 208 条同高路径。后一分支从 2,193 次来源提取投影，输出 1,877 次。1,842 次后代进入核心组合','H03 H08 H25 H26 H27 H28 H31','library_lineage.csv','中间分支有自己的历史输入。不得串成端口起布性能曲线')
for g,nm,keys in [('master/core','核心','H22 H27'),('master/hybrid','混合','H23'),('master/newest','扩展','H24'),('master/slim','替换前','H10 H11 H12 H29 QA_slim_certificate'),('result','最终几何','G14 G15 H19 H20 H21 QA_geometry_proof')]:
    sub=[w for w in rows(D/'library_lineage.csv')if w['output']==g]
    ad('表S4',nm+'组合',f"{len(sub)} 份输入，{sub[0]['unique_routes']} 个候选。最低输入 {min(int(x['input_lifts'])for x in sub)} 次，输出 {sub[0]['output_lifts']} 次",keys,'library_lineage.csv','按 output 筛选 '+g+'。输入集合有重叠，各行独立核对')
ad('§3.3、图2(c,d)、S3','第一份 1,778','筛查 68 个窗口，44 个含转弯。18,059 个几何备选中仅接受一个。1,779 → 1,778，1,023 条完整路径不变','H10 H11 H12 H13 H14 H15 H16 H17 H18 QA_r741_merge','Geometry/Proof/parent_741.json.gz patch_741.csv','741 路两次下降 50、100 µm 合为 150 µm，末端升回 150 µm。倾斜弧 15.30 mm，61.65°')
ad('§4.1、图2','741 路改形后定价','候选 7066 → 7059，162.278032 → 162.240698 mm，1.046603 → 1.022290 dB','H11 H14 V14 O16 F17','patch_741.csv route_recipes.csv.gz','两下降约 0.099 dB 与水平转弯约 0.032 dB，以约 0.107 dB 整件替代。此为回算')
ad('S3、表S5','空间转弯独立对照','A 从 8,204 进入，重排至 2,200，2,687 个窗口。常规 2,188，目标 2,177，开放 2,170','I29 I30 G13 G20 B09 B10','Geometry/turn_controls.csv','目标解含三个倾斜转弯和八个穿弯升降。另列 B、C、B80。此处无全局最小声明')
ad('§5.2、图S2、式S3和S4','几何下界','两接口分别至多 134、82 路同高。四路角区至多保留 1 路，其余上接口最多 80。2 × (1,024 − 215) = 1,618 次','G16 G17 H07 H08 QA_geometry_proof','Geometry/bound_audit.json Geometry/check_bounds.py','限定本端口表、边界姿态、板内路径、最小半径与零同层交叉。角区 a=5.625 mm，R=15 mm')
ad('§5.2、式S5','有限库最少升降','24 × 1,024 次成员归属，9,427 条去重路径。忽略冲突为 1,723 次。62,871 对互斥，77 组使用 1,708 对给出下界 (18,570,000,000 − 790,000,000)/10⁷ = 1,778','G14 G15 O11 H20 QA_geometry_proof','Geometry/Proof/geometry_proof.json.gz Geometry/replay_selection.py','首份输入已达 1,778 次。成品改选 204 路，总长 126.07287 → 126.05664 m。与一般下界差 160，不能视为全局最优性证明')

ad('图3、§5.2、S8','固定邻线诊断','741 路 117.068035 mm 直段，375 µm。排除两端各 1 mm 后与 367 路相交，覆盖另 19 个高度。全板 537/1,024 条最长直段同样受限','B11 B12 QA_independent_levels','Geometry/longest_lines.csv Geometry/r741_intersections.csv Geometry/level_summary.csv Geometry/level_exclusion.py','正弦绝对值 > 0.01。端部排除改为 0、2、5 mm，结果依次为 551、522、469。局部诊断无全局必要性')
ad('图3(c)、S8','四个邻居','629 高 425 µm，558 与 534 高 325 µm，698 高 525 µm。对 741 的高度差 50、50、50、150 µm','B11 B12 QA_independent_levels','Geometry/r741_intersections.csv Y/F5_Z1778.json.gz','沿 741 长直段取坐标。起点后 44.280 和 44.893 mm 分别遇到 629、558 的投影')
ad('§4.1、式2、式S6','v3 光学参数','1310 nm，7 × 7 µm² 阶跃芯，芯层与包层折射率 1.5065 与 1.5000，传播系数设 0.05 dB/cm','F01 F02 F09 F10 F11 F14','Optics/data/native_checks.json Y/F4_mode.csv','入射为直波导基模。出射基模功率相对于相配直参考。传播项按全长另加，导模三模和单列')
ad('§4.1、图S3','交叉与器件','5° 至 90° 共 75 节点。基模 5°、20°、90° 约 0.5360、0.0800、0.0106 dB。V 的 1,266 个几何事件落到 2,532 个通道计次','F03 F04 F05 F06 F16 F17 F22 O16 O17','Optics/data/crossing_nodes.csv Y/F4_fullwave_file.csv Optics/data/vertical_R15.csv','局部切线锐角，dB 线性插值。700 µm 点只作光学诊断。11 对转弯中 8 降、3 升')
ad('S5、图S3、S6','数值判据','97×97 显示网格。13,414 平面弯曲组，257 个单弧缺细网格。共 276 条候选需上端估计，紧凑入选 0 路、峰值优先入选 41 路。251 个多弧中 95 个差异 >0.005 dB','F01 F02 F08 F09 F10 F14 F17 V14','library_costs.csv.gz Optics/data/components_checks.json Optics/data/native_checks.json','归一化纵向能流。代理与上端保护的定义见模型记录，不代表已收敛')
ad('§5.4、表S6、图S4','空间响应可信度','基模 184 项中 38 通过、131 缺完整检查、15 未过。优先 49 项中 M–F、F–U 和独立检验分别通过 49、41、22','F05 F08 F09 F14','Optics/data/grid_components.csv Optics/data/grid_counts.csv Optics/data/native_grid_settings.csv','173 实际空间器件 + 11 对照。0.005 dB 阈值只作数值分级。普通升降 450 µm 另有边界问题')
ad('S6、图S4(b)','FullWAVE 局部检查','40°、60°、90° 在 0.12 µm 下比 BeamPROP 多 0.00315、0.00353、0.00272 dB。40° 的 0.15→0.12 µm 差 0.00403 dB','F03 F16 F08','Y/F4_fullwave_file.csv Optics/data/crossing_nodes.csv','文件场入射的对应半域检查，保留网格敏感性。不得混作 v3 的角度定价')
boards=[x for x in rows(D/'board_metrics.csv')if x['scope']=='fund']
for t,desc,ids,tag,scope in zip(boards,['参考 V','初代 Z8204','紧凑 O0','峰值优先 O2'],['B05 B06 G04 G09 I22 I23 O08 V01','B08 I24 I25 I26 I27 I28 G11 I35 V01','B11 B12 G14 G15 O04 O10 V02','B14 O01 O02 O03 O06 O12 V02'],['V','Z8204','Z1778','O2'],['旧固定半径检查 589 项不等于违反半径下限。按多半径检查通过','首次零同层交叉为 9,446 次升降，后续优化才得到本行','按升降选择。与第一份同次数板有 204 路不同','按基模峰值、总量先后优化。相同 1,778 次上限']):
    measure=f"{t['connected']} 路，{t['same_level_events']} 个同层交点，{t['changes']} 次升降，{float(t['total_length_m']):.8f} m。均值 {float(t['mean_db']):.9f} dB，峰值 {float(t['peak_db']):.9f} dB（{t['peak_id']} 路），等输入功率比 {100*float(t['equal_input_transmission']):.6f}%"
    ad('§5.2–5.3、图3与图4'+('、表2'if tag!='O2'else'、表S7'),desc,measure,ids+' F17 O16','board_metrics.csv route_optics.csv.gz Y/F5_'+tag+'.json.gz',scope)
ad('§5.3、图4(a)','初代多出的代价','初代减参考为 +0.280862 dB。去交点 −0.077967，传播、弯曲和升降合计 +0.358829 dB','B05 B08 V01 F17','differences.csv board_metrics.csv','反例属于完整布局差异。两者起点、搜索预算、允许操作不同')
ad('摘要、§5.3、图4(a)','紧凑方案的节省','参考减紧凑为 0.235856827 dB。少 28.31796 mm/路，传播 0.141589798，交叉 0.077966823，弯曲与升降净值 0.016300206 dB','B05 B11 V01 V02 F11','differences.csv board_metrics.csv','用未舍入值拆分为 60.03%、33.06%、6.91%。功率从 78.93% 到 83.24%，相对增幅约 5.47%')
ad('§5.3、图4(b)','同通道配对','基模 698/1,024 路满足紧凑 < 参考 < 初代。两侧差值都超过 0.05 dB 的有 600 路','P01 V01 V02 O14 O15','channel_comparison.csv reversal_summary.csv paired_reversal.py','按 route_id 和固定端点配对，名义差值容差 10⁻⁹ dB。图 4(b) 展示三个边际尾分布，配对计数另算')
for r in rows(D/'channels_610_741.csv'):
    i,k=r['route_id'],r['board']
    if i=='741' and k=='O2' or i=='610' and k not in ('O2','O0'):continue
    v=sum(float(r[t])for t in ('vertical_transition_db','through_ramp_db','long_ramp_db','skew_turn_db'))
    ad('图3、图4、§5.3'if i=='741'else'图4(c)、表S7',i+' 路 '+k,
       f"{float(r['length_mm']):.6f} mm，{r['crossing_events']} 个交点，{r['lifts']} 次升降。空间升降项 {v:.7f} dB，总损耗 {float(r['total_db']):.7f} dB",
       'V01 V02 V14 F17 O16','channels_610_741.csv route_optics.csv.gz','对比相同端口。V、初代、紧凑为独立几何。O0 对 O2 才控制候选库和约束')
ad('§4.2、图4(c)、式S7','峰值优先目标','610 路有 11 个选项，最低 1,394,420,792 个 10⁻⁹ dB 单位。固定峰值下总和 814,614,351,730 单位','O01 O05 O06 O11 O12 O13 V14 V16','Geometry/replay_selection.py Geometry/Proof/optical_bound.json.gz library_costs.csv.gz','证明只针对整数化的名义代价。23 个取整不等式、一个二叉分支。上限仍为 1,778 次')
ad('§5.3、表S7','610 路为何多升降一次','−300,+100,+200 → −300,+250,−50,+100 µm。0.05717+0.05934 < 0.13905 dB，升降节省 0.02254，缩短 2.049 mm 再省 0.01024 dB','F04 F05 F17 V14 O16','Optics/data/height_counts.csv library_switches.csv','按幅度组合解释损耗。两套完整路径的先后次序不同。整板有 11 路增一次、11 路减一次')
ad('图4、§5.3、S7','同库损耗驱动改选','452 路改变，336 改善、109 变差、7 容差内持平。长度 +0.10499 m。名义均值 −0.008591263 dB，峰值 −0.032785500 dB','B12 O03 V02 V05 V14','library_switches.csv differences.csv','O2 减 O0。differences.csv 采用节省正号，library_switches.csv 采用新减旧')
ad('图4(d)、S6–S7','固定选择、替换价格','22 组重算中均值全部降低 0.00522 至 0.01013 dB，最大值之差 −0.05826 至 +0.06326 dB，11 组最大值升高','V06 V19 O18 O19 O20 O21 O22 O23 O24 O25 O26','profile_costs.csv.gz O2_scenario_rank.csv profile_worst_routes.csv','含名义项，另有 SP01–SP19 对应响应文件。9,427 × 22 个整数价格逐项回查。无重新优化及随机概率含义')
ad('图4(d)、§5.3','最差通道改变','峰值优先布局 16 组由 610 限制，421、611、643 各 2 组。7.25 µm 芯宽时 610 仍改善，峰值转到 421，差 +0.05869 与 +0.06326 dB','V06 V19 O18 O22 O23 SP07 SP14 F17 O16 V14','profile_worst_routes.csv route_recipes.csv.gz component_prices.csv.gz','筛选 h24w_width_plus 与 h28w_width_plus。421 路选项 3435 在名义模型用过未收敛穿弯升降，不能将其等同于前向整路计算的结果或原因。未实测制造公差')
ad('§5.4、图S4(c,d)','整路偏差','15 项 BeamPROP 对应 11 个不同布局与通道组合。11 项在分量区间外。两端极值 −0.107687、+0.053623 dB 均来自 118 路','F20 F21','Optics/data/whole_route_checks.csv','整路减分量。610 仅紧凑路径有两项 BeamPROP，残差 +0.00548、+0.00615 dB。与 22 组价格压力测试分开')
ad('表S8','历史 v2 匹配对照','两种起点，各 3 个种子，各臂 768 提议。12 份可复核整板共 12,288 项通道损耗','L05 L11 L12 L13 L14 L15 L16','Matched_v2/pairs.csv Matched_v2/replay.py','在旧模型内解释。另一个工程终态因缺器件项而未列 v3 均值')
ad('图S5、表S9','写入顺序反例','9、341 两路投影在 (144.375,77.875)、(144.375,142.125) mm 相交。各相差 50 µm，深浅次序颠倒','B11 B12 O03','order_witnesses.csv order_screen.csv Write_order/verify_order.py','仅限单面入射、整线连续、交点处先深后浅。不是加工不可行的充分证据')
ad('S8','间距敏感性','两直段相距 50 µm，各向对方平移峰值 0.25 µm，窗口为 2 mm。中心剩余 49.5 µm','P03 B11 I38','Geometry/r741_intersections.csv','解析微扰示意，不估计偏差概率，不宣称全板失效')
ad('§5.4、S8','串扰覆盖','27 份记录，每份 1,024 × 1,023 = 1,047,552 个有向非对角通道对，端口到端口完全求得的项数为零','F13 V13','Optics/data/xt_scope.csv','未知项不能按零串扰处理。交叉直通损耗也不能代替端口串扰')
tab('数字与文件对应表',['编号','论文位置','对象','数值与单位','原始 ID','随稿证据','复核口径'],out,'依次核对端口、空板起点、路径生成、两个升降界、光学和制造范围。表内保留复算位数，物理精度以证据边界为准。另附[可筛选 CSV](数字与文件对应表.csv)。')


claims=[]
def claim(where,sentence,lines,level,limit):
    record=[f'C{len(claims)+1:02d}',where,sentence,lines,' '.join(dict.fromkeys(w for k in lines.split() for w in out[int(k[1:])-1][4].split())),level,limit]
    assert all(x in {m[0] for m in out}for x in lines.split())
    claims.append(record)
claim('§1–2、图1','固定端口决定了必须接通哪些模块，增加一个可用高度仍需为进入和离开该高度留出长度。','N01 N02 N03 N04','输入记录与几何推导','仅限这张连接表。1.73 mm 是给定半径的相切双弧跨度，其他三维转弯须另验。')
claim('§2、§5.1','完整接通和已布曲线符合规则需要分别检查。','N05 N13 N15 N16','整板记录与复验','已布违规为零不保证 1,024 条全部接通。允许交叉也不等于取消间距。')
claim('摘要、图2(a)、表1','给定 368 条同边返回线的分组和目标高度，程序可从无预铺曲线的状态自动生成全板路径。','N06 N11 N13','一次可追溯的构造','交叉允许，不能外推为仅端口输入时的成功率、零同层交叉能力或低损耗结果。')
claim('§3.1、S1','六个引出段加长，重布后补齐原先未接通的三条路径。','N11 N13','一次真实修复','搜索预算和顺序同时改变。不能推断加长引线独自造成全部改善。')
claim('表1、表S2','四次冻结返回线后的重新分配中，两次全通。弦交错分数相同，实际布线结果不同。','N14 N15 N16 N17 N18','四份完成记录及逐板验收','这些运行已有完整曲线。种子、协议和分母不能并入所述两组五次实验。')
claim('§5.1、S1','现有资料无法估计只给端口和通用规则时的成功率。','N12','证据不足','两个数值命中的是中间状态或其他计数。未找到记录不能据此宣称没有做过实验。')
claim('§3.1、图S1','允许相切组合圆弧为实际端口提供较短走法，三个配对搜索的交点都减少。','N09 N10','等起点和种子的几何对照','干预覆盖一类形状，候选实测次数略异。不能单列短 S 弯的整板因果效应或光学降损。')
claim('§3.2、S2–S3','对候选平面走向安排高度，遇到阻挡可以重排邻线或换走向。','N19 N20 N24','实际代码与整板记录','部分走向和同高路径来自旧解。搜索策略不保证发现所有连续路径。')
claim('§3.3、图2(c,d)','最早可追溯的 1,778 次完整布局从一份 1,779 次布局只替换了第 741 路。','N24 N26 N27','两份完整布局逐路比对','两次下降合一次，仍要升回。损耗是在后续模型下回算，几何替换时未按该损耗决策。')
claim('S3、表S5','另一个以初代布局为输入的对照显示，转弯中变高可以合并部分升降。','N28 N34','相同检查窗口的独立对照','2,177 属于指定目标。开放运行达到更低值，11 对器件也有三对损耗上升。')
claim('§5.2、S4','一般几何下界为 1,618 次升降，有限库的精确最小值为 1,778 次。','N20 N25 N29 N30','解析证明与整数证书','两个界约束升降次数。库的首份输入已达到该值，不能用 1,778 证明连续空间全局最优或最低损耗。')
claim('图3、S8','固定其余走线时，537 条所考察长直段不能整段平移到任何其他可用高度而避免横交。','N31 N32','完成布局上的反事实几何检查','每路只取一条最长直段。未见阻挡也不能证明可行。该检查不能充作搜索中的决策日志。')
claim('图3、图4','第 741 路斜穿板内的走法更短，升降更少，预测损耗更低。','N31 N47 N48 N49','同端口不同搜索的路径比较','三份布局分别生成。不能把图 3 的三条曲线讲成连续改线过程。')
claim('§4.1、图S3','统一的 1310 nm 账本由全长传播、平面弯曲、空间器件和同高交点组成。','N33 N34 N35','逐路键值与价格重建','忽略器件间的相干记忆和邻线连续耦合。基模与三导模功率和分别统计。')
claim('§5.3、表2','同层交点归零后，额外传播与弯曲代价仍可能使平均基模损耗升高。','N38 N39 N42','支持反例的布局对照','不能断定消除交叉本身引起上升。不同输入与候选操作同时改变。')
claim('摘要、图4(a,b)','紧凑方案相对参考的名义均值降幅约 0.236 dB，其中约六成来自缩短路径。698 路具有紧凑、参考、初代依次递增的排序。','N38 N39 N40 N43 N44','同端口和同模型分解','特定布局和假定传播系数下的算术差额，不是某一操作的独立贡献。')
claim('§4.2、§5.3、S7','在相同候选、相同相容约束和 1,778 次上限下，基模损耗真实决定了完整路径的联合选择。','N40 N41 N45 N46 N50 N51 N52','同条件目标对照与证书','这是有限库内的名义峰值优先选择。证据不支持从端口到光学目标的一次闭环运行。')
claim('图4(d)、S6–S7','22 组中平均损耗差同号，名义峰值改善在 11 组中反转。','N53 N54','固定选路的数值敏感性','模型和参数设置具有相关性，无概率权重。峰值会换到不同通道。')
claim('§5.4、图S4','器件相加近似尚不能保证最差路径排序，特别是第 610 路的两种几何。','N35 N36 N37 N55','数值核对与缺口','15 项为选定整路检查，不能生成整板置信区间。尚无两种走法的同条件 BeamPROP 直接比较。')
claim('表S8','另一组允许交叉的历史实验确实用旧模型比较局部替代。','N56','旧模型内配对','只在 v2 内解释。不能将其收益并入 v3，比对时单位为 mdB。')
claim('§5.4、图S5','零同层交叉仍可能有投影交叉、零名义间距裕量和特定的写入冲突。','N32 N57 N58 N59','局部反例与条件性推论','不能声称零串扰、已可加工或不可加工。需要明确写入约束以及光学和工艺数据。')
tab('结论与证据对应表',['编号','位置','可支持的判断','数字编号','原始 ID','依据','推论边界'],claims,'通过[数字编号](数字与文件对应表.md)回到相应证据。按验证方式区分解析推导、完整记录、配对选择、事后诊断和待核事项。另附[可筛选 CSV](结论与证据对应表.csv)。')

