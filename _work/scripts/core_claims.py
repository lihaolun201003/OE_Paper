"""Evidence register with validated IDs, local file links and precise claim limits."""
from pathlib import Path
import json,csv,re,hashlib
P=Path(__file__).resolve().parents[2]
AUD=P/'05_Research_Audit'
reg={'Y':'06_Review/Validation/','M':'04_Supplementary/Matched_v2/','G':'04_Supplementary/Geometry/','O':'04_Supplementary/Optics/data/','W':'04_Supplementary/Write_order/','D':'04_Supplementary/Data/','F':'02_Figures/data/','A':'05_Research_Audit/','R':'03_References/'}
def rows(p):
    with open(p,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def parse_ids(z):
    for s in z.split():
        if '-' not in s:yield s;continue
        st,last=s.split('-')
        for k in range(int(st[1:]),int(last)+1):yield f'{st[0]}{k:02d}'
r1=rows(AUD/'实验数据来源核对表.csv')
r2=rows(P/'04_Supplementary/Optics/source_map.csv')
col={r['ID'] for r in r1};aux={r['evidence_id'] for r in r2}
ledger=r"""
C01|摘要、2.1、图1|固定输入|150 × 150 × 1 mm³，2,048 个固定端口、1,024 对连接，每边 16 个连接器，双排各 16 个端口，排内间距 250 µm|P01-03 B01-15|F/F1_ports.csv F/F1_stack.json A/逐板端口与几何身份.csv|按 route_id 对齐首尾端点、法向与高度，15 份完整几何逐路核过|固定映射上的数值实例，端口行号不能混用
C02|输入版本|排除同名表|P04 无向相同 76 对，有向编号相同 1 项。P05 无向相同 1,024 对，有向编号仅相同 513 项|P01 P04-05|A/端口版本比对.csv|同时比较无序配对集和编号有向对|P02 只提供位姿字典，连接取 P01
C03|2.1、图1、式2|几何约束|20 个物理平台，−325 至 625 µm，间隔 50 µm。接口 25 与 525 µm 各 512 路。板面 −350 和 650 µm|P02-03 G03 G08 B01-15|F/F1_stack.json G/endpoint_map.csv|去重几何实际高度，按端口高度统计|接口已在 20 个平台内，旧标签不改变几何
C04|2.1–2.3、图3|中心线约束|R 至少 15 mm，同高非交点水平段间距 80 µm，其他异路段三维间距 50 µm，单次高度差至多 450 µm|P03 G03 G08 G11 G15|G/Algorithm_details.md G/layouts.csv|式2 的双弧投影以 mm 代入，h=0.05、R=15，对应 1.73133 mm|合法横向相交是允许同层交点方案的例外，50 µm 几何宽度与光芯边长不同
C05|2.2、4.1、图2、S1|冲突图|同边 368、对边 256、邻边 400。初期返回占 8 层，其余 656 条按 6 族，共 7,172 条族内潜在冲突边|P01 G01 G05 T07-08|F/F2_conflict_edges.csv F/F2_groups.csv G/topology.csv|按端点次序和严格相交条件重建边，族分配 2、3、2、2、1、2|图边不计入端、弯曲长度、跨族相遇和重复相交
C06|2.2、式1、图2、S1|退火|初温 1.2，系数 0.99985，每族最多 10 次重启、每次 40,000 次尝试、60 s 上限|G01 G05 T07-08|G/Algorithm_details.md G/algorithm_sources.csv F/F2_screening.csv|对移动节点按新旧分组的邻居数之差更新目标|筛选与最终分配的预算不同，单高度族无可换组
C07|4.1、图2|分配至实际几何|C4、按族、退火 11 号完整方案的交点依次 12,338、6,803、3,275。按族到退火的族内图分数 5,835 到 2,273|G01 T01-08 B01-03|F/F2_checkpoints.csv G/layouts.csv G/topology.csv|筛选 routed=1024，按实际坐标解析交点与图分数|备选方案之间的比较包含种子择优
C08|4.1、图2(e)、S1|未布通对照|11、23、37、51 同为 2,273 分，布通数 1,024、1,022、1,023、1,024。共享角区方案 746 分，1,021 路上 9,372 个交点|G01 T01-06|G/assignment_replay.json F/F2_checkpoints.csv|完整解交点 3,275 与 3,500，另两组保留实际完成数|未完成板不参加全通排名
C09|4.1|局部跨高避让|由 3,275 到 3,103，交点减少 172，60 路合计多 132 次升降|G21-22 B03|G/layouts.csv G/route_metrics.csv|对齐 E3_seed11 和 ABC，1,866 到 1,998|一个替换窗口可消除多个交点，不能据此推断净光学收益
C10|2.3、4.1、图2(d)|联合优化与多半径|G4 有 1,283 个交点和 1,221 对。V 有 1,266 个交点和 1,214 对|G02-04 G06-09 B04-05|G/layouts.csv G/event_crosscheck.csv|对同一对波导的不同物理交点分别计数|最终差 17 含继续搜索与三维修复
C11|2.3、4.1、图3(f)、S1|半径对照|搜索半径 15、17.5、20、22.5、25、30、40、50 mm，参考组修复后 1,280、1,278、1,278，多半径再省 7、12、12|G04 G09 T10 B05|G/radius_controls.csv F/F3_radius.csv|按 seed=0、1、2 配对，修复后列，评估数分别 38,892–38,900 和 30,395–30,736|仅选定 V 有该组完整解析几何，其余五臂用归档统计
C12|2.3、4.1、图3、表S1|相切组合弧|重构 213 条受影响路径后统一从 4,548 个交点出发，名义 24,000 次评估，批次结束时为 24,015–24,351|G06 T09 T11-12|G/Algorithm_details.md F/F3_ablation.csv F/F3_shortS_off.json F/F3_shortS_on.json|按 primary 与相同 seed 对齐，图3(a) 为 20261104 的第 10 路|开关范围是平面直接相切反向短 S 弯，保留普通转弯和升降
C13|4.1、图3(e)、表S1|配对效应|关闭与开启均值 4,064.0 和 2,126.3333，按均值比下降 47.678806%。配对差 1,957、1,975、1,881，平均长度 164.92 到 157.18 m|T09|G/ablation_pairs.csv G/ablation_summary.csv|按 1−mean(on)/mean(off)，约 900 s 辅助组另算 4,125.0 对 2,643.3，下降 35.92%|三对种子，同一网络，辅助协议复用种子，不能合并成六个独立样本
C14|3.3、4.2、表1|历史 v2|V 有 1,266 次交叉、1,950 次升降、1.040237 dB。LA 有 1,296 次交叉、1,976 次升降、1.022488 dB|B06-07 L01-09 A02-11|D/legacy_summary.csv O/v2_pair.csv F/F4_legacy_channels.csv.gz|逐路加总传播、历史平面弯、整件升降和交叉臂，均值差 −0.017749 dB|锁定工程版 LA，禁止凭相同交点数选另一板或将 v3 基准代入
C15|4.2、表1、补图S2|v2 机制|交叉项 0.131534 至 0.111262 dB，降 15.4120%。每臂 0.053196 至 0.043955 dB，降 17.37%，抵消交点增量需降 2.31%|L01-05 A09-11|D/mechanism_checks.csv O/v2_angle_bands.csv D/legacy_summary.csv|每臂均值为全部交叉臂代价之和除以两倍物理事件数。阈值为 1−1266/1296|角度和路径同时变化，分解只说明账面贡献
C16|4.2、补图S2|v2 低角度|不超过 20° 的事件从 73 减至 40，贡献交叉项降幅的 79.6426%。非交叉项抵消约 0.00252 dB|L01-05 A09-11|F/F4_legacy_events.csv.gz O/v2_angle_bands.csv D/legacy_summary.csv|按 angle_deg ≤20 合并双臂费用，除以整体交叉项减少量|历史曲线在 40° 处有 0.017796 dB 跳变
C17|4.2、S3|v2 单路例证|426 号 6 到 16 个交点，最小角 5.73197° 到 41.40962°，交叉项 1.184817 至 0.529364 dB|L01-04 A09-11|F/F4_legacy_events.csv.gz F/F4_legacy_channels.csv.gz|两臂任一为 426，按 board 分组汇总，再校对逐路 crossing_db|事后选例。补图 S5(d) 为独立 75 节点诊断，数值不同
C18|4.2、S3|v2 敏感性|切换点两侧半宽 0°、2°、5°，衰减 0.03、0.05、0.07 dB/cm，九种组合 LA 均低 0.016689–0.018408 dB|L05 L09 A12|O/v2_bridge.csv O/legacy_checks.json|同对布局，共用一条桥接函数与一个衰减系数|零宽保留原跳变，九种设定不代表概率分布
C19|4.2、S3、S8|单独交角诊断|统一 75 节点表，V 与 LA 的角度贡献 0.077967、0.058324，节点共同扰动差 −0.037872 到 +0.000198 dB|L03-04 F03 A13-16|O/angle_only_diagnostic.csv O/legacy_checks.json O/vr_la_registry_coverage.csv|按事件角线性插值，先相减节点使用权重再求范围|仅角度项。LA 尚缺 v3 整板交叉登记和 11 个平面键
C20|2.4、4.3、图5|早期零同层交点|G4 产生另一实验分支，首次存档可行 9,446 次升降，随后 8,230 和 Z8204。图中展示 Z8204|G10-12 G19 B08|G/layouts.csv G/Algorithm_details.md F/F5_Z8204.json.gz|比对来源板、路径及校验记录|不能将 V 作为直接输入，也不能把 8,204 写成第一份可行记录
C21|4.3、补图S1、式S1|V 的全程同高路径|43+49=92 路，端点交替强制交叉 66+77=143 对，最多可保留 25+26=51 路，至少 41 路须离开接口|P01 B05 G16-17|G/endpoint_map.csv G/direct_pairs_V2.csv G/bound_audit.json|按接口区间动态规划，可执行 check_bounds.py|对保留 V 的 92 条直达状态而言，几何可达性还需验证
C22|4.3、图3(c,d)、图5|741 号通道|Z8204 有 16 次升降、208.43 mm。O0 有 2 次、162.24 mm。图3竖向 150 µm|B05 B08 B11-12 F07|F/F3_F5_Z8204_r741.csv F/F3_F5_Z1778_r741.csv F/F3_F5_V_r741.csv G/route_metrics.csv|累计真实弧长 s_mm，z_mm 乘 1,000 得 µm，三维面板标注放大率|单路可读示例。俯视图中的投影交叉可来自不同高度
C23|4.3、S1|保留高度极值的条件下界|Z8204 合并同号连续升降后有 6,280 个单调段，其中 136 段超过 450 µm，至少 6,416 次|G10-11 B08|G/Z8204_extrema.csv G/bound_audit.json|对每段按高度差除 450 µm 向上取整再求和|只约束保留极值的重排。允许改变高度序列时不适用
C24|4.3、表S2|倾斜转弯几何对照|A 组 8,204 到 2,200 为先行重排。同窗口控制 2,188、指定目标 2,177、开放 2,170。指定目标只省 11 次|G13 G19-20 B08-10|G/turn_controls.csv G/A_turn_windows.csv G/schedule_replay.json|A、B、C、B80 目标差 11、2、4、0，开放差 18、17、22、20|A 的 3 个倾斜弧对与 8 个穿弯升降。B80 的 2,041 与空板线索无关
C25|4.3、图4(d)、表2|倾斜转弯光学对照|11 对共同最细网格，常规均值 0.1746 dB，空间均值 0.1101 dB，8 对降低、3 对升高。Z2177 减 Z2188 均值 −0.000738 dB|F06 B09-10 V01 N19 A27|F/F4_pairs.csv O/matched_turns.csv O/v3_contrasts.csv|scope=fund，局部 grid=observed，整板取冻结 v3|局部网格不同于冻结名义计价，局部平均差不可直接乘器件数外推
C26|摘要、2.4、4.3、式3、S2|连续下界|全体端点不交替上限 134 和 82，删去高层 609–612 后为 80，至多加回 1，于是上限 215，升降至少 1,618 次|P01-03 G16-17|G/Transition_bound.md G/endpoint_map.csv G/bound_audit.json|5.625 小于 15(√2−1) mm，端点法向和曲率排除两对例外，2×(1024−215)|固定配对、端姿、15 mm、连续有界曲率、零同层交点。未证下界可达
C27|摘要、2.4、4.3、式4、式S3|有限候选库|24 份布局供 24,576 条记录，逐连接去重为 9,427 条，62,871 个互斥对。价格证书与可行解均为 1,778|G14-18 B11-12 V08-10 A29-31|G/library_inputs.csv G/reduced_certificate.json G/bound_audit.json G/geometry_verification.log|77 个正价团需要 1,708 个跨连接排斥。整数差 18,570,000,000−790,000,000 除 10⁷|首个输入已达 1,778。库内升降最优不能推出连续空间或长度全局最优
C28|4.3、S3|1,778 的来源与差额|O0 替换 204 路，较首份布局从 126,072.872 降至 126,056.637 mm。0、2、3、4 次路径数分别为 209、675、132、8|G14-15 B11-12|G/library_inputs.csv G/bound_audit.json G/transition_histograms.csv|相对下界差 160=2(215−209)+132+2×8|分解描述该解，不能保证 160 全可消除

C29|摘要、3.1、图4(a)|器件与入射|1310 nm，7 × 7 µm² 阶跃芯区，1.5065 和 1.5000。FemSIM 原生纵向能流 97×97 共 9,409 点|F01-02 F09 F14 N01-03|F/F4_mode.csv O/native_checks.json|原始矩阵转置裁取局部窗口，仅除以该场峰值，不对光场拟合|数值截面，非实测模场。几何布线宽度参数不作芯区宽度
C30|3.1、3.2、式5、式S4|校准与接收|基模入射，归一化到同设置直波导。主口径投影至基模，附列基模和两个奇模的导模功率和|F09-11 F14 A17-20 N03-08|O/native_grid_settings.csv O/native_endpoints.csv O/native_checks.json|逐件先算出入功率比，再除直波导比值，取负 10 倍常用对数|三导模是标量接收，未对所有偏振求和
C31|3.1、图4(b)、表S3|v3 交叉|5°–90° 的 75 个直波导角节点，BeamPROP 宽角 ADI Padé(2,2)，0.20/0.25 µm。5°、20°、90° 为 0.5360、0.0800、0.0106 dB|F03 F09-11 N06 N16 N20|F/F4_angle.csv O/crossing_grid.csv O/native_grid_settings.csv|按局部切线小夹角，在已覆盖节点间对 dB 线性插值，每个事件计两臂|交叉几何用直线代理，不能代表各端口的散射矩阵
C32|3.1、图4(b)、补图S3(b)|FullWAVE 独立检查|类 TM 文件入射、基模对投影，半域 40°、60°、90° 在 0.12 µm 分别为 0.027768、0.017499、0.013299 dB|F16 N21-22|F/F4_fullwave_file.csv O/crossing_fullwave_file.csv O/fullwave_time_checks.csv|同入射下四种网格，90° 的另一个全域点单列|对照未替换 v3 名义曲线，不与 v2 的 0.18 µm 拟合拼接
C33|3.1、S5|曲线代理误差|一处 9.08639° 交点，108 路入射，差 0.066074、0.065079、0.028582 dB|F18-19 N17|D/crossing_shape_test.csv|tag 为 jG4_29a，比较局部真实弧和切线，横向步长、轴向步长及窗口一并保留|G4 的 29 与 V 的 508 为相同局部臂。差值随窗口变化，不能校正全板
C34|图4(c)、3.1、S4|普通双弧|R=15 mm，10 档高度含 700 µm 诊断，450 µm 边界检查未过。两板 O0、O2 各用 9 次 450 µm|F04-05 F15 F17 N05 N12 N26|F/F4_transition.csv O/vertical_R15.csv O/height_counts.csv|误差条取发布库 F17 的 fund_lo_db、fund_hi_db，原中间上下限保留在 cartesian 两列|离散点不单调，700 µm 超出搜索约束。数值范围不表示统计置信度
C35|3.1、S4、S5|空间件分级|173 个空间器件和 11 个常规对照，184 个中 38 通过已测网格、131 证据不全、15 未通过|F07-10 F17 N04 N08-11|O/grid_counts.csv O/grid_components.csv O/native_grid_settings.csv|标架等效折射率一阶修正系数 1.503。按同网格控制、分辨率和加密变化分级，筛选阈值 0.005 dB|通过表示本次数值筛选通过，不代表模型完备
C36|表S3、补图S3(a)|优先器件|49 个中，M 至 F 为 49 个、F 至 U 为 41 个、与独立标量 F 相比 22 个在 0.005 dB 以内|F08-09 N09-11|O/grid_differences.csv O/grid_components.csv|最大绝对差依次 0.000858、0.019062、0.038658 dB，按各序列单独排序|后两级可能同时改变窗口与步长。不能从此子集推全体
C37|3.1、4.5、S4|平面弯代理|13,414 个连续弧组。257 个缺 F 网格的非 15 mm 单弧按上端计价。251 个复合弧组中 95 个 F−M 绝对差超过 0.005 dB|F08 F10 F17 V14 N13-14|O/planar_by_family.csv O/planar_R15_anchors.csv|平面值来自独立标量分步法，另有 BeamPROP 抽核，tier=scalar_M_guarded|保守计价仍是工程规则，不能视为物理误差上界
C38|3.2、式5–6、表2–3|计算口径|假设 0.05 dB/cm。三维总长转 cm 后乘衰减并加各离散件损耗。dB 均值、平均透射率与其等效 dB 分列|F11-12 V01-03 A17-20 A26|D/power_definitions.csv F/F5_F6_channels.csv.gz O/v3_boards.csv|组合件内部不重复计价，跨路按 1,024 个等功率单输入平均，分位数采用线性插值|未包含端面和封装、异高附加代价或多输入相干干涉
C39|摘要、4.4、表2、图6(a,b)|v3 主对照|V、Z8204、O0 的事件为 1,266、0、0，升降为 1,950、8,204、1,778，总长 155.05、157.46、126.06 m，基模均值 1.039970、1.320832、0.804113 dB|B05 B08 B11-12 V01-04 A20 A26|D/v3_summary.csv O/v3_boards.csv F/F5_F6_channels.csv.gz|同库，同 scope=fund，各 1,024 路重算并与汇总表核对。O0 与 Z1778 只计一板|整板为器件模型预测，未进行整板联合全波或实物测试
C40|4.4、表2、式7|Z8204 对 V|平均交叉省 0.077967 dB，其他分量增 0.358829，普通升降增 0.346560，净增 0.280862 dB|B05 B08 V01 A20 A27|D/common_attenuation.csv D/v3_paired_differences.csv O/v3_contrasts.csv|新减旧分项求和，不含传播与交叉的差为 0.347094971884 dB。每路长差 +0.234674 cm|传播项与局部器件项分开，差值按未舍入数计算
C41|4.4、式7|交叉代价平衡点|V 每通道参与臂 2.47265625，名义每臂 0.031532 dB，Z8204 抵消非交叉额外代价需每臂 0.145119 dB|B05 B08 V01 A19-20|D/v3_break_even.csv D/common_attenuation.csv|每路臂数为 2×1266/1024，非交叉增量除以该数|该阈值仅对已给几何及固定其他项成立
C42|4.4、式7、结论|O0 对 V|缩短 28.9976 m 左右，传播项平均省 0.141590 dB，弯和升降净省 0.016300，另省交叉 0.077967，合计省 0.235857 dB|B05 B11-12 V01-03 A27|D/common_attenuation.csv D/v3_paired_differences.csv|每路短 2.831796 cm。883 路改善，138 路变差，3 路变化不超过十亿分之一 dB|固定弯与升降代价，共用非负传播和交叉代价单独变化不会逆转
C43|4.4、表3|功率与接收|V 到 O0，线性平均 0.789273 到 0.832430，相对增加 5.46799%。V、Z8204、O0 三模 dB 均值 0.978662、1.204077、0.742492|V01-03 A18-20|D/power_definitions.csv O/v3_boards.csv|先逐路转功率再平均，计算新均值除旧均值减 1，约增加 4.316 个百分点|相对增加与百分点、dB 平均损耗相对减少分开写
C44|3.3、4.5、表S4|有限库目标|O1 在 1,778 次上限下最小化均值。O2 同上限先最小化峰值再最小化均值。O3 撤销上限最小化均值|V04 V08-10 V14 V16-17 A22-35|O/integer_certificates.csv O/certificates_checks.json|1e−9 dB 单位整数化，O1、O2、O3 总和分别 814552422005、814614351730、812151009593|证书限定冻结路径、冲突与取整目标，保留位数不代表物理分辨率
C45|4.5、表2–3|O1、O2 对 O0|O1 均值 0.795461、峰值 1.422803 dB。O2 均值 0.795522、峰值 1.394421，比 O0 分别低 0.008591、0.032785 dB|B12-14 V02 V04 V11-12 A25-26|O/v3_boards.csv D/v3_paired_differences.csv|O2 换 452 路，336 变好、109 变差、7 路数值持平。中位数和 P99 上升，P95 下降|全部通道含 579 路数值持平。均值与峰值不能推断普遍改善
C46|4.5、表3、补图S3(d)|610 峰值机制|11 个备选中最低 1.394420792 dB，O2 达到。O0 升降 −300、+100、+200，O2 为 −300、+250、−50、+100 µm|F04 F17 V02 V14 A30 A36-37|O/route610.csv O/peak_route_610.csv O/lift_changes.csv|250 和 50 的合计比 200 低 0.022540 dB，另缩短约 2.049 mm。11 路各多一次、11 路各少一次|顺序亦变化，查表解释不能替代整路传播验证
C47|4.5、图6(c)|升降上限扫描|1,778–1,815 共 38 个整点，O3 多 37 次，名义均值 0.793116 dB，较 O1 低 0.002345 dB|V04 V07-10 B15 A34|F/F6_frontier.csv O/integer_certificates.csv|每个上限对应冻结代价下最小均值，gap 逐行核对|横轴是允许上限，不推断任意连续曲线的界
C48|4.5、S6、补图S5(b)|去除降级计价|O2 含 41 条用上端计价的路径，剔除全部 276 条相关候选后 E2 保持同峰值，均值 0.796841 dB|V14 V26 A30 A35|O/integer_certificates.csv O/v3_boards.csv|9,427−276=9,151，再排除超过峰值 11 条，剩 9,140|E2 指光学排除测试，不是早期几何 E2_seed11
C49|4.5、S6、补图S5|共用器件价格扰动|O2−O0 均值差区间 −0.015623 至 −0.002060 dB，O2−O1 的差 −0.000053 至 +0.000166，名义差 +0.000060|V05 A27-28|O/v3_contrasts.csv D/v3_shared_stress.csv|先按相同器件出现次数相减，再取各区间端点。O2 与 O1 仅 12 路几何不同|工程范围不含器件间所有物理关联
C50|4.5、图6(d)|22 种设定|O2 对 O0 的均值差在 −0.010126 到 −0.005223 dB，11 个峰值变高，最大增加 0.063263 dB|V06 A38|F/F6_scenarios.csv D/O2_scenario_rank.csv O/profiles_22.csv|按 peak_delta 或 delta_peak_db 排序，名义设定第 11。最大反转 h28w_width_plus，通道 421|确定性设定，不赋概率
C51|4.5、S8|32 种设定、R4|9,427 到 8,395 项完备，再去降级项剩 8,364，先约束 10 个局部峰值剩 8,332，再约束 22 个剩 8,318。R4 均值最少节省 0.002554 dB，32 个峰值均与 O0 持平|V10 V14 V18-25 V27-28 A39-40|D/scenario_filter.csv D/scenario_R4.csv O/robust_profiles_32.csv D/r4_route_budget.csv.gz|以每路局部 variant 转换为全局 index。最不利情景 contrast_minus。另用共享价格区间 −0.007796 至 +0.002349 dB|两种测试回答不同问题。R4 不能保证所有扰动下都占优
C52|4.6、S5、补图S3(c)|单路传播反证|11 组板与通道组合共 15 算例，整路减加和 −0.107687 至 +0.053623 dB，其中 11 个超出局部加和范围|F20-21 N23-25|O/whole_route_checks.csv O/whole_and_late_native.csv|两端极值都来自 O0 的 118 路，整路为 0.915575 和 1.076885，对照加和 1.023262|选取样本且含重复网格，不能外推整板误差分布或归为纯模式记忆
C53|4.6、S7|串扰覆盖|27 个记录中每板 1,047,552 个有向非对角通道对，按直接原生端口掩码完整可分辨数为 0|F13 V13 N31|O/xt_scope.csv|1,024×1,023，按 direct native 定义核查|未知的串扰不能填成零，也不能用直通损耗代替
C54|4.6、式S8|几何扰动构造|两路在 2 mm 内相向各偏 0.25 µm，50 µm 变 49.5 µm，局部半径约 405.285 mm。O0、O2 分别有 428、424 对互不共路例证|B12 B14 N28-30|O/registration_example.csv O/offset_witnesses.csv|在满足长度的相邻高度水平直段上施加光滑正弦四次方偏移|假设性压力例，不能推制造偏差统计或良率
C55|4.6、补图S4|条件性写入次序|9 与 341 在 x=144.375、y=77.875 与 142.125 mm 两处反转深浅次序，两处垂直间隔均 50 µm|B11-12 B14|W/O0_projected_crossings.csv W/O0_segments.csv D/order_witnesses.csv|实际中心线求交。假设只从 +z 入射、每路不中断、所有交点深层先写|事后新增几何检查，文献仅作工艺动机。假设须由实际设备验证
C56|S7、表S5|写入次序子图|O0、O2 各有 3 个二环。各找到 80、78 个顶点不重叠的有向三环|B11-12 B14|D/order_screen.csv D/order_witnesses.csv D/order_triangles.csv|仅异路水平直段，离端点大于 0.1 mm，交角至少 5°。50 位十进制复核见证|事后下界，不是最大打包数、全投影交点数或整体不可加工结论
C57|S8、补图S5(a)|主比较压力范围|Z8204−V 为 +0.161445 至 +0.337040 dB，O0−V 为 −0.349942 至 −0.185169 dB|V01 V05 A27-28|O/v3_contrasts.csv|固定传播系数，按同一器件共用价格，V 减 Z1778 的区间需倒序取负|交叉是板与通道登记项。共用价格不能覆盖未计的耦合与相位
C58|S8、补图S5(c,d)|事后配对诊断|保留原邻路与全部事件，仅取双方平面件全覆盖的 1,011 对。共同估值均值 1.039748 至 1.027073 dB，差 −0.012675，范围 −0.032291 至 +0.008603|B06-07 L03-04 F03 F17 F22 A13-16|D/partial_coverage.json D/partial_coverage_paired.csv O/la_missing_planar_keys.csv|重新按真实弧长、v3 离散件和 75 节点角度函数计价。V 的 1,024 路 4 分项阳性对照最大偏差 4.45×10⁻¹⁶ dB 以下|只取历史几何，未使用旧价格。13 条 LA 缺项保留空值。非正式 v3 整板预算
C59|核验记录|确证范围|原始 acceptance 完整重放核过 74 份证书、两棵 32 情景界树，非零间隙数 0|V08-10 V27|O/certificates_checks.json G/geometry_verification.log|原检查器重放与独立复算区分。独立目标和校验证书覆盖 12 个目标，详见光学附录|只支持数值与整数记录的一致性
C60|仅审计，不入正文|待核|空板 5 组主实验、5 组对照、主实验最佳 2,040 与独立先导 1,995 均缺少可识别的终态和输入链|G14 G18|G/Blank_board_evidence.md G/intermediate_counts.csv|档案命中是其他分支中间值。作者已于 2026-12-16 指定按待核处理|无主张。不得配对、排名或将 1,778 说成空板结果
C61|4.5、后续验证设计|局部代价转移|O0 或 O1 至 O2，614 号两次升降均从 50 µm 改为 300 µm。基模损耗升 0.146864 dB，其中普通升降项增加 0.140460 dB，在两个对照中均为最大增量|B12-14 V02 F17|D/paired_channel_plan.csv D/paired_channel_margins.csv D/paired_channel_geometry.json.gz D/paired_channels.py F/F4_transition.csv|核对 3,072 条注册路径的哈希。另存 12 条 O1 与 O2 改变路径及相同几何对照 643 在三板的记录，以 39 条路径的高度序列独立求和|按表加和的预测。配对整路验证计划未执行。不能据此断言因果或实测增量
C62|4.2、S9、表S6|按计数与按光学目标的配对选路|G4 有 62 个替代，A 为 1,269 个交点，B 为 1,291 个。V 有 79 个替代，A 为 1,260，B 为 1,278。全部六对的均值差 B−A 为 −7.355 至 −2.456 mdB|L05-08 L11-16 P01|M/pairs.csv M/matched_inputs.json.gz M/matched_sources.csv M/replay.py|同起点、同选项、5°、每臂 768 次提议，配对种子 17、41、83。按解析几何重新计价 12,288 个通道，最大逐路误差低于 10⁻¹² dB|v2 加性分数上的匹配对照，未把 6 对当作独立板。与后续 1,296 次的工程方案分开
C63|S9、式S9|并列选择的下界|G4 与 V 的零增量替代分别 17、45 项。计数最优时可得的平均损耗下界为 1.046474 与 1.037308 dB。B 中最接近该界的解仍分别低 5.306 与 1.505 mdB|L11-16|M/tie_check.csv M/pairs.csv M/replay.py|按计数增量分三类。允许所有不影响计数的项按损耗最有利组合。再按事件数做子集动态规划独立核算|适用于两个保存的二元加性代价表。未对新增几何或真实传播给出此界
C64|S9、额外筛选|配对范围和特例|共查 24 次结果。G6、G7 产生的 12 个均各含四次 700 µm 升降。保留的六对中只有 G4 的 A 臂使用通道 723 到 743 所在交点的 723 方向特例。统一角表使该板均值增加 0.000434 dB，未改变方向|L08 L11-18 P03|M/trial_scope.csv M/sensitivity.csv M/matched_sources.csv M/replay.py|排除超出 450 µm 限幅的结果。六对各按三种衰减与三种 40° 过渡范围重算，共 54 组固定布局差值均负|特殊交点使用直通损耗，不是端口间串扰。不能将旧模型的稳定符号外推到 v3
C65|4.4、S10、图S6|同一固定连接上比较两次变化|以 V 为共同参照，1,024 路中 698 路在 Z8204 增损且在 O0 减损，7 路反向。基模 698、三模 794，两种口径共有 690 路。V 中无交点的 377 路中有 220 路在基模下符合前述排序|V01-02 A18 F17 F22 B06 B08 B11-12|D/reversal_by_route.csv.gz D/reversal_summary.csv D/reversal_counts.csv D/paired_reversal.py F/F5_F6_channels.csv.gz|按端口基准的 route_id 分接收口径核对三份几何与 6,144 条预算，Z8204−V 为正且 O0−V 为负，绝对值在 10⁻⁹ dB 内作相等|只报告同一映射的描述性计数，通道不能视作独立的板。无同层交点也可因重新安排本路几何而改变损耗
C66|S10、式S10、表S7|每路双侧裕量|两侧名义差都超过 0.05 dB 为 600 路。在固定 0.05 dB/cm、共同器件价格全范围内，至少 531 路基模排序不变，传播项也在 0.04 至 0.06 dB/cm 变化时至少 492 路。两种接收口径同时满足的对应下界为 467 和 434 路|V01-02 A18 A23 F17 F22|D/reversal_inputs.json.gz D/reversal_by_route.csv.gz D/reversal_summary.csv D/paired_reversal.py O/v3_contrasts.csv O/budgets_sources.csv|对每个差先抵消共用器件，再逐项按净系数符号取端点。V 的交叉项取该路冻结总价区间。取 Z8204−V 的下端及 V−O0 的下端中较小值。与四组整板均值区间交叉检查|各路最坏取值不必能同时实现。计数为确定性下界，不能当作物理误差界或统计置信区间
C67|S10、图S6、图5|反例与同一连接示例|741 号 Z8204、O0 减 V 为 +0.7063、−0.3670 dB。426 号 V 中六次交点合计 1.1379 dB，Z8204 虽有八次升降仍省 0.7448 dB|V01-02 F22|D/reversal_by_route.csv.gz F/F5_F6_channels.csv.gz|scope=fund，固定 route_id 741 与 426，各板总数直接相减。O0 与 Z1778 路径哈希一致|426 号在正文表 1 一节的 1.184817 dB 是 v2 交叉分量，此处为 v3。两数不能换用
C68|后续验证、直段对照|仅依几何条件筛选实例|V、Z8204、O0 同时无同层交点 377 路。三版均仅含直段和普通升降 7 路。V 和 O0 升降均为两次且幅度有变化的只有 136 和 511。O0−V 基模名义差分别 +0.030871 与 −0.029412 dB，三模为 +0.003114 和 −0.033626 dB|V01-02 F17 B05 B08 B12|Y/control_screen.csv Y/check_plan.py F/F4_transition.csv F/F5_V.json.gz F/F5_Z8204.json.gz F/F5_Z1778.json.gz F/F5_F6_channels.csv.gz|独立重算 7 路在 3 板两种接收下的传播长度与升降表。每个普通升降长度为 2R arccos(1−h/2R)，h 为绝对高度差|归档数值的事后筛选，作为未来整路验证对象。未运行新的传播计算
C69|后续验证、输入准备|计划与真实结果分开|52 行布局及通道组合包含整路验证所需几何索引。V 中 426、741 各有 6、12 个交叉入射事件，合计 18 个|V01-02 A18-19 B05 B08 B12-14 P01|Y/validation_template.csv Y/V_incident_arms.csv Y/review_geometries.json.gz Y/check_plan.py D/paired_channel_geometry.json.gz O/budgets_sources.csv|用 B05 的规范化几何和 B08、B12 的全记录哈希比对，按通道核对两项交叉分量。O0、O1、O2 后续比较另用 39 项记录|表中保留 NOT_RUN。孤立整路传播只能对照去掉交叉项的预算，不能声称验证真实邻路
"""
dst=AUD/'论文核心结论与证据对应表.csv'
records=[]
for line in ledger.strip().splitlines():
    if not line.strip():continue
    i,loc,scope,claim,codes,ff,fn,limit=line.split('|')
    codes=list(parse_ids(codes))
    assert not (set(codes)-col-aux),(i,set(codes)-col-aux)
    paths=[reg[x[0]]+x[2:] for x in ff.split()]
    for p in paths:assert (P/p).is_file(),(i,p)
    assert i=='C%02d'%(len(records)+1)
    records.append([i,loc,scope,claim,' '.join(k for k in codes if k in col),' '.join(k for k in codes if k in aux),' | '.join(paths),fn,limit])
assert len(records)==69
with dst.open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['结论ID','稿件位置','口径或问题','核对后的数字与陈述','来源ID_实验数据来源核对表','光学ID_Optics_source_map','复算数据_相对OE_Paper','复算规则或筛选键','适用条件与禁用推论']);w.writerows(records)
print(dst.name,len(records),'claims. All source keys and relative paths resolve.')

