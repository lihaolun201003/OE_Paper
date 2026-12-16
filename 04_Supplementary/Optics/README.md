# 光学模型与网格复核

**Internal research draft — Not for submission**

本目录供组内核对实验数据、讨论模型局限和撰写作者原创稿使用。两份英文补充材料和复核代码含 AI 辅助生成内容，须由作者逐项确认。原始实验均为数值研究。本次只读取已有记录，未启动 RSoft、重新寻优或新增硬件实验。

## 阅读顺序

1. [光学计价、对照和有限库证明](Optical_model_and_loss_audit.md)给出各代指标、单路与整板公式、两组反直觉对照、O1 和 O2 的目标差异、610 号通道实例以及敏感性检验。
2. [RSoft 网格与模型边界](RSoft_mesh_convergence.md)核对模式场、激励、接收口径、空间组合件、平面弯、垂直双圆弧、交叉角和整路算例，最后讨论制造间距及串扰证据。
3. [来源核对表](source_map.csv)的 A01 至 A40 对应光学预算与优化，N01 至 N31 对应仿真与数值检验。每项给出原文件、定位字段、SHA-256、复核程序及衍生表。作者人工核验状态保留为 `Pending`。

## 容易误读的结果

| 问题 | 可支持的表述 | 直接证据 |
|---|---|---|
| 为什么 1,296 次交叉反而更好 | 在早期 v2 混合模型中，20° 及以下的物理交叉从 73 次减到 40 次，交叉分量下降 15.41%，总均值下降 0.017749 dB | [两板明细](data/v2_pair.csv)和[角度分组](data/v2_angle_bands.csv) |
| 能否把早期 LA 的结果直接排入 v3 | LA 有 11 个不同平面弧组键缺价，影响 13 路，且缺少可复用的冻结交叉板环境。公共角表只能做单独诊断 | [覆盖度](data/vr_la_registry_coverage.csv)、[缺失键](data/la_missing_planar_keys.csv)和[角表诊断](data/angle_only_diagnostic.csv) |
| 为什么零同层交叉未必低损耗 | Z8204 消除了 VR 的 0.077967 dB 交叉分量，但普通升降分量增加约 0.346560 dB。最终总均值比 VR 高 0.280862 dB | [同口径整板表](data/v3_boards.csv) |
| O1 和 O2 各优化什么 | 均限制在 1,778 次升降，O1 最小化均值，O2 先压低峰值再最小化均值。峰值下界来自 610 号路的最便宜选项 | [候选表](data/route610.csv)、[整数证明](data/integer_certificates.csv)和[实际路线计价](data/peak_route_610.csv) |
| O2 是否每个指标都改善 | 相对 O0，均值、P95 和最大值下降，中位数与 P99 上升。22 个已选模型情景中均值均较低，有 11 个峰值较高 | [配对差值](data/v3_contrasts.csv)和[22 个情景](data/profiles_22.csv) |
| 网格检查能说明什么 | 49 个重点结构中，基模读数有 38 个满足已测网格和控制条件。全库仍有未收敛与代理计价项 | [分级数量](data/grid_counts.csv)、[逐件分级](data/grid_components.csv)和[未收敛项去向](data/unconverged_uses.csv) |
| 局部附加损耗能否替代整路仿真 | 11 个不同的板与通道组合共 15 个网格算例。整路减逐件相加的基模偏差有正有负，11 个结果位于局部压力范围以外 | [整路对照](data/whole_route_checks.csv) |
| 同层交叉归零后还有哪些限制 | 两层投影交点的名义间距仍可能恰为 50 μm。单边 0.25 μm 的相向扰动使其变为 49.5 μm。整板绝对串扰尚未解析 | [间距见证](data/offset_witnesses.csv)和[串扰覆盖](data/xt_scope.csv) |

`fund` 为基模接收。v3 的 `guided` 将同一基模入射下的三个标量空间模功率相加。早期 FullWAVE 的六矢量态相对量单列。`mean_db` 是 1,024 个 dB 值的算术平均，`mean_through_power` 是等输入功率下的平均透过比例，`equivalent_db` 才是该比例换算的 dB 值。`O0` 与 `Z1778` 是同一几何的两个标签。表格中的空缺表示所需证据不可用。压力区间只表示已指定的假设变化，不提供置信水平、器件误差上界或制造合格率。

## 本地复查

仅需 Python 3.10 或更高版本的标准库。以下命令在本目录运行，互为独立选项。默认选项只读，不依赖原项目目录。

| 命令 | 所需资料 | 操作 |
|---|---|---|
| `python -B replay.py` | 本目录和 `data` | 检查两份英文材料中 16 张表的 481 个数值、文件链接、证据索引和已有复核状态 |
| `python -B replay.py --records` | 上述文件、原项目与实验工作树 | 使用随附端点摘录，重算模型、局部网格分级、覆盖范围、整板成本、证书与敏感性 |
| `python -B replay.py --raw` | 另需原始 FemSIM、BeamPROP 与 FullWAVE 文件 | 重新读取原生输出、检查求解器输入和参考文件，随后执行表级复核及来源表重建 |

后两项只更新本目录的复核结果。`--raw` 包含数 GB 原始监视文件的读取。`--records` 沿用本目录的原生端点及上次原始文件核验结果。单独运行任一脚本时请保留脚本所在目录与 `data` 的相对位置。

### 证据路径前缀

[路径定义](optical_sources.py)支持用环境变量重定位数据。核验时使用本机已有的项目和 Git 工作树。这里的本地哈希核对不涉及向远程仓库发送文件。

| 前缀 | 根目录或相对路径 |
|---|---|
| `PROJECT` | `OE_Paper` 的上级目录，可用 `OE_PROJECT` 指定 |
| `V1` | `PROJECT/experiments/RSoft_FINAL` |
| `OLD` | `PROJECT/LOSS_AWARE_NATIVE_3D_ROUTING_1024` |
| `EXP` | `1217-report-materials` 工作树的 `experiments` 目录，可用 `OE_EXPERIMENTS` 指定 |
| `V2` | `EXP/RSoft_CROSSING_ANGLE_CONVERGENCE` |
| `V3` | `EXP/RSoft_SPATIAL_BEND_LOSS_AND_OPTIMAL_ROUTING_1024` |
| `ZERO` | `EXP/ZERO_CROSSING_1024/result` |
| `RAW` | 原生作业存档，默认 `~/sp3d_1212`，可用 `SP3D` 指定 |
| `SELF` | 本目录，用于标记下面各步骤共用的端点和衍生数据 |

本次 v3 工作树提交为 `3c2d36fecb16256551153d5794ffccb49dfe456f`。交叉专项的最近变更及早期 LA 的模型快照均对应 `a1577233c8feed4131821c05c5550399ae3e0b95`。默认实验根目录为 `~/.codex/worktrees/sp3d/1217-report-materials/experiments`。原生作业、大型证明文件和原始几何按路径和摘要引用，未重复打包。

### 脚本和核验记录

| 独立步骤 | 执行程序 | 数值与残差 | 原文件摘要 |
|---|---|---|---|
| 历史几何和模型 | [verify_legacy.py](verify_legacy.py) | [记录](data/legacy_checks.json) | [来源](data/legacy_sources.csv) |
| 旧几何在 v3 中的覆盖 | [verify_domain.py](verify_domain.py) | [记录](data/domain_checks.json) | [来源](data/domain_sources.csv) |
| 本征场与 808 个原生配对 | [verify_native.py](verify_native.py) | [记录](data/native_checks.json) | [来源](data/native_sources.csv) |
| FullWAVE 时窗、整路与后续网格 | [verify_controls.py](verify_controls.py) | [记录](data/controls_checks.json) | [来源](data/controls_sources.csv) |
| 器件分级与 11 处倾斜转弯对照 | [verify_components.py](verify_components.py) | [记录](data/components_checks.json) | [来源](data/components_sources.csv) |
| 整板预算及共享价格变化 | [verify_budgets.py](verify_budgets.py) | [记录](data/budgets_checks.json) | [来源](data/budgets_sources.csv) |
| 有限候选库整数证明 | [verify_certificates.py](verify_certificates.py) | [记录](data/certificates_checks.json) | [来源](data/certificates_sources.csv) |
| 峰值、间距、32 情景选中解 | [verify_sensitivity.py](verify_sensitivity.py) | [记录](data/sensitivity_checks.json) | [来源](data/sensitivity_sources.csv) |

[版面内数字核对脚本](check_report.py)将两份英文补充的主要表格与复核输出比对。[来源索引程序](build_source_map.py)用于更新本目录的证据表。整数证明脚本独立重放 12 个以均值为目标或次级目标的证书，并确认 O0 的参考几何。R4 部分重算选中解的情景差值并校验证明档案哈希，未在本补充中重放 R4 的两棵完整证明树。原始冲突见证中的几何有效性由单独的几何审计负责。
