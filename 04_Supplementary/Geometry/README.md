# 几何、布线算法与升降次数证据

**Internal research draft — Not for submission**

本目录供组内复核。补充材料按科学问题组织，实验代号只用于定位。脚本和说明由 AI 辅助整理，正式使用前仍需作者对照原始档案核验。

| 阅读目的 | 文件 | 能回答的问题 |
|---|---|---|
| 理解方法、对照与分支 | [S1 详细算法](Algorithm_details.md) | 哪些结果有共同起点，哪些改进伴随额外自由度或搜索预算变化 |
| 复核数学结论 | [S2 下界与证书](Transition_bound.md) | 为什么原直达约束下至少 143 个事件、须释放至少 41 条路线，为什么 1,618 与 1,778 的适用范围不同 |
| 追踪单个布局 | [板级表](layouts.csv)、[原始输入清单](source_manifest.csv)、[程序和日志](algorithm_sources.csv) | 布局代号、所属实验、原始几何路径、验证文件、SHA-256 |
| 查看未闭合的实验线索 | [空板证据排查记录](Blank_board_evidence.md) | 哪些相同数字来自历史搜索中间态，哪些原始记录仍需定位 |

## 核验结果与使用范围

[板级表](layouts.csv) 有 60 项，包含重复对照、独立支路以及 3 项未完成的分配结果。独立复算覆盖 61,434 条有几何数据的路径记录。它们来自同一端口网络上的不同版本，不可作为独立器件样本。O0 与 H1778 是同一个文件内容。E3 的 23 和 37 号种子以及 E2 的 11 号种子存在未布通路线，涉及这些板的总长和交叉数只覆盖成功路线。

- C4、E1、E3 是用同一端口映射分别构造的布局。E3 取四次尝试中合规且交叉数较少的 11 号种子。其 3,275 个事件涉及 2,774 对路线。拓扑代理值 2,273 只统计指定分组内的端点交错。
- 1,283 是组合搜索与多项几何自由度共同作用的结果。短 S 弯的独立证据来自共同起点 4,548 的三个主配对。关闭与开启时均值分别为 4,064.0 与 2,126.3，按均值之比下降 47.68%。同三枚种子的限时辅助对照分开统计。
- V2 保留 1,266 个事件，修复后为 1,214 对。对照总表的 crossing_pairs 仍是修复前字段。平面长度 148,929.276 mm 不含所有升降，路径总长是 155,054.228 mm。
- Z8204 的实际生成输入是 G4。V2 是比较基准。先在初始可行状态得到 9,446 次升降，后经两次排序优化到 8,230 和 8,204。原始轨迹在几何上属于重用投影的实验。
- A 组从 8,204 到 2,177 依次减少 6,004、12 和 11 次。最后 11 次才是冻结重排布局、保留全部对照改动后加入弯中升降的增益。允许两种弯中升降且以最少次数为目标，得到 2,170。
- 当前连接和模型下，通用下界为 1,618。历史候选库内的最优次数为 1,778。整个连续设计空间仍有 160 次的上下界间隔。第一个输入板本就有 1,778 次，证书的价值在于证明库内下界并核验选出的可行布局。

## 三层复算

以下命令在项目根目录运行。使用 Python 3.10 或更高版本，-B 禁止生成字节码缓存。脚本不启动新的布线搜索、MILP 求解或光学仿真。

### 1. 仅使用本目录的算术复算

~~~powershell
python -B OE_Paper/04_Supplementary/Geometry/test_geometry.py
python -B OE_Paper/04_Supplementary/Geometry/check_bounds.py
~~~

也可以复制整个 Geometry 目录后直接运行其中的两个脚本。仅需 Python 标准库。[七项小型测试](test_geometry.py) 包括对所有一至四对端点的 124 种配对逐一穷举，将最优值和最优集合数与区间动态规划比对。测试几何只用于校验程序。check_bounds.py 从 [端点表](endpoint_map.csv) 重建边界顺序，在两个接口分别求区间动态规划，核对 [V2 直达线路对](direct_pairs_V2.csv)、[Z8204 高度极值](Z8204_extrema.csv) 和 [精简证书](reduced_certificate.json)。精简证书只保留 77 个正价格团实际依赖的 1,708 个异路互斥关系。几何互斥在此作为输入条件。证书中的路径与选项索引从 0 开始，板级和逐路表的 route_id 从 1 开始。

### 2. 从原项目坐标复算

~~~powershell
python -B OE_Paper/04_Supplementary/Geometry/audit_geometry.py
python -B OE_Paper/04_Supplementary/Geometry/check_intermediate.py
~~~

第一条命令复算并比对 21 个结果文件，核对 329 项输入的哈希。默认仅读。传入 --write 可在本目录重新生成表格。第二条命令复核历史日志中同数值的中间状态，独立于第一条命令的结果文件。原项目目录变动时用 --project 指定项目根目录。光学工作树位置变动时用 --spatial-dir 指定包含 O0、O1、O2、O3 的 11_loss_aware_milp 目录。输入路径以项目根目录为基准，有两个别名。

| 别名 | 对应位置 |
|---|---|
| @here | 本 Geometry 目录 |
| @spatial | 用户主目录下 .codex/worktrees/sp3d/1217-report-materials/experiments/RSoft_SPATIAL_BEND_LOSS_AND_OPTIMAL_ROUTING_1024/11_loss_aware_milp，核查时工作树版本为 3c2d36fe |

连接表取自 OpticalWaveguideRouter2D/outputs/manual_c4_new_connectivity/NEW_MANUAL_CSV_1024_FULL_CAMPAIGN/inputs/connectivity_1024.csv，SHA-256 以 a4c93337 开头。程序逐一核查 1,024 个 route_id 和 2,048 个端口标签、所在边。对于已布路线，坐标与切向按板级几何核对。端点坐标取自 20H 的 10_best_valid/assignment_1024.csv。V2 的交付几何与损耗审计输入文件字节相同，SHA-256 以 1cc5ba38 开头。历史验证摘要采用 CRLF 换行，恢复 CRLF 后摘要以 047e45a6 开头且完全匹配。其余来源默认按原始字节核验，换行、代码或版本变化都可能触发差异，须先查明原因再覆盖结果。

### 3. 原始验证器重放

下列程序另需项目的几何检查环境。本次完整证书重放使用 NumPy 2.2.6 和 Shapely 2.1.2。E1 和 E3 的专项核验也使用原工程的 Python 依赖。为避免原始验证器写入源档案，verify_assignment.py 只对 OE_Paper/_work/geo/replay 下的副本调用检查器。

~~~powershell
python -B OE_Paper/04_Supplementary/Geometry/verify_assignment.py
python -B OE_Paper/04_Supplementary/Geometry/replay_schedules.py
python -B experiments/optimize_1024/verify.py
python -B experiments/direct_8204/run.py --verify --out experiments/direct_8204/study/A
python -B experiments/direct_8204/run.py --verify --out experiments/direct_8204/study/B
python -B experiments/direct_8204/run.py --verify --out experiments/direct_8204/study/C
python -B experiments/direct_8204/run.py --verify --out experiments/direct_8204/study/B80
~~~

[分配核验记录](assignment_verification.log)、[三次高度调度核验](schedule_verification.log)、[整路库与几何证书核验](geometry_verification.log)、[四组弯中升降核验](turns_verification.log) 保留本次重放的输出。日志中 @project 代替本机项目根目录。完整证书校验从原始几何核对 62,871 项冲突证据，另查最终整板净距。精简证书只复算整数算术。两者承担不同的核查工作。

## 数据字段和入口

| 文件 | 字段与用途 |
|---|---|
| [逐路指标](route_metrics.csv) | layout 和 route_id 为联合键。length_mm 含升降实际弧长，travel_mm 是竖向绝对位移之和，crossing_incidence 是该路参与的事件数。只列有几何的路径。 |
| [逐高度事件](per_height_events.csv) | 每个布局 20 行，z_um 为实际平台高度。零值表示该平台没有检测到同层事件。 |
| [升降次数分布](transition_histograms.csv) | 只列有路线的次数类别。按 transitions 乘 routes 求和得到板级次数。 |
| [逐事件核对](event_crosscheck.csv) | G4、V2 和 L1296 的无序路线对、平台高度、位置及锐角与归档事件文件逐项比较。 |
| [六组拓扑分配](topology.csv) | layer_id_and_load 记录层编号与路线条数，层编号不是物理高度。每一行对应一个方向族。 |
| [独立消融](ablation_pairs.csv)、[均值](ablation_summary.csv) | off_minus_on 为关闭减去开启。decrease_pct_ratio_of_means 取均值之比，mean_pair_decrease_pct 取各配对百分比的平均。 |
| [半径对照](radius_controls.csv) | 重建修复前后事件数和路线对数。has_complete_geometry_in_audit 标明是否复算整板几何。 |
| [直达保留](direct_retention.csv) | 相对于 V2，以相同 route_id 核对是否仍全程在界面高度。不要求平面形状不变。 |
| [弯中升降对照](turn_controls.csv)、[边界](turn_frontier.csv)、[11 个窗口](A_turn_windows.csv) | 记录重排后、常规、目标及开放两种空间弯的结果。前沿只针对保存的离散候选。 |
| [库输入](library_inputs.csv)、[下界结果](bound_audit.json) | source_from_result 以 experiments/optimize_1024/result 解析。选项按单条路线完整 JSON 的规范化哈希去重。 |
| [精简整数证书](reduced_certificate.json) | costs 为逐连接选项成本，selected 为中选索引。priced_cliques 为团成员及整数价格，witnesses 依次为两组连接与选项索引以及原始分段见证索引。 |

所有长度采用 mm，标注 um 时采用 µm，角度采用度。最小交叉角空白表示没有相应事件。板级 opposite_arc_regions 统计含相反扫角相邻圆弧的连续弧段区域，planar_opposite_arc_joins 统计其中相邻反向圆弧的连接点。多个连接点可能属于同一区域。它们不等于受影响的独立路线条数。

