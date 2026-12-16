# Supplement 1 与可复核数据

**Internal research draft — Not for submission**

[十页英文补充 PDF](Supplement_1.pdf) 用于随主文阅读，[可编辑 Word](Supplement_1.docx) 保留 6 张图、7 张原生表和 10 条独立公式。正文文献编号在 Supplement 1 中沿用。本文档之外的程序、表和证明摘录供组内核对，不表示这些文件均适合公开或已经存储到公共仓库。

## 一　按问题阅读

| 关注点 | Supplement 1 | 进一步复核 |
|---|---|---|
| 高度分配、退火和实际完布率 | S1，页 1 | [算法与局部几何](Geometry/Algorithm_details.md)、[分配重放](Geometry/assignment_replay.json)、[各板记录](Geometry/layouts.csv) |
| 短 S 弯和弯中升降的真实增益 | S1，表 S1、S2 | [三对消融及限时对照](Geometry/ablation_pairs.csv)、[半径](Geometry/radius_controls.csv)、[四组重排](Geometry/turn_controls.csv)、[A 组 11 个窗口](Geometry/A_turn_windows.csv) |
| 下界 1,618 与库内最优 1,778 | S2–S3，页 2–3 | [几何下界与离散证书](Geometry/Transition_bound.md)、[端口](Geometry/endpoint_map.csv)、[24 个输入](Geometry/library_inputs.csv)、[精简整数证书](Geometry/reduced_certificate.json) |
| 交叉增多时为何可能减损 | S3，图 S2 | [v2 两板](Optics/data/v2_pair.csv)、[角度分组](Optics/data/v2_angle_bands.csv)、[旧输入事件](../02_Figures/data/F4_legacy_events.csv.gz) |
| 从原生场到器件表、网格筛查和整路残差 | S4–S5，页 4–5 | [网格收敛性分析](Optics/RSoft_mesh_convergence.md)、[原始输出复核](Optics/data/native_checks.json)、[网格分级](Optics/data/grid_components.csv)、[整路结果](Optics/data/whole_route_checks.csv) |
| 优化目标、峰值界和共同扰动 | S6，页 6 | [定价与证书推导](Optics/Optical_model_and_loss_audit.md)、[整数证书](Optics/data/integer_certificates.csv)、[610 号候选](Optics/data/route610.csv)、[逐对差值](Optics/data/v3_contrasts.csv) |
| 串扰、名义间距、写入次序 | S7，页 7 | [串扰覆盖](Optics/data/xt_scope.csv)、[几何裕量](Optics/data/offset_witnesses.csv)、[两路反例](Write_order/README.md)、[整板筛查](Data/order_screen.csv) |
| 结论对模型的依赖及缺失项 | S8，页 8 | [共享扰动](Data/v3_shared_stress.csv)、[R4 选择条件](Data/scenario_filter.csv)、[32 个情景](Data/scenario_R4.csv)、[V 与 LA 已覆盖配对](Data/partial_coverage_paired.csv) |
| 同次数下哪些通道发生了变化 | 正文第 4.5 节，后续验证计划 | [12 条候选对与 1 条相同几何对照](Data/paired_channel_plan.csv)、[三板的 39 份几何记录](Data/paired_channel_geometry.json.gz)、[排序分辨条件](Data/paired_channel_margins.csv) |
| 计数与损耗的匹配搜索 | S9，页 9，表 S6 | [六对历史 v2 搜索](Matched_v2/README.md)、[并列解下界](Matched_v2/tie_check.csv) |
| 整板均值反转是否发生在同一连接上 | S10，页 10，图 S6、表 S7 | [每路差值与区间](Data/reversal_by_route.csv.gz)、[交叉计数](Data/reversal_counts.csv)、[不同接收口径](Data/reversal_summary.csv) |
| 原端口空板实验 | 仅供审计 | [检索范围与误配排除](Geometry/Blank_board_evidence.md)。作者决定保留待核，未纳入正文。 |

## 二　从交付数据复算

以下命令从 `OE_Paper` 根目录执行。使用 Python 3.10 或更高版本，不要启用 `-O`，以保留断言。默认命令只使用标准库、离线执行，不需要原项目、RSoft、Word 或求解器。

```powershell
python -B 04_Supplementary/replay_bundle.py
```

该命令检查 36 个图件文件的哈希，复算两种语言的三张主表、七张补表和通道分量，检查配对验证计划、39 份几何记录、简化证书、端点动态规划、投影见证、光学附录、书目及核心证据表的链接。整个包的数值复现测试可再执行下列命令。需安装 [绘图依赖](../02_Figures/requirements.txt)。

```powershell
python -B 04_Supplementary/replay_bundle.py --full
```

`--full` 在 `_work/replay` 的隔离副本内重算指定的事后分析并重绘 12 张图，运行后自动清理该副本。不同字体或软件版本可能改变图件哈希。便携复现验证的是给定数据、计算和绘图的一致性，不包含从头求解布线、重跑电磁仿真、核对全部互斥几何或重算完整整数证明树。

## 三　有原项目和工作树时的深入复核

- [几何说明](Geometry/README.md) 给出三层检查、文件位置、程序和字段。`route_id` 从 1 开始。精简证明中的连接与选项索引从 0 开始。
- [光学说明](Optics/README.md) 给出 `--records`、`--raw` 的差别和原生输出清单。附录中的 `A01–A40` 与 `N01–N31` 由 [独立证据表](Optics/source_map.csv) 解析。`fund` 与 `guided` 分开筛选。
- 原始文件哈希可用 `python -B 05_Research_Audit/check_archive.py` 在原始工作目录下核验。最新完整证明检查的运行输出见 [存档](../05_Research_Audit/checks/acceptance.log)。组内便携包没有复制原始工程、全部仿真或第三方全文。
- [总口径](../05_Research_Audit/模型版本与实验口径说明.md) 解释 V、VR、V2、Z1778、O0 等别名。几何表中 `V2` 是种子对应的布局标签，不能据此推断使用了历史 v2 光学模型。整板数据按 `board + scope + route_id` 连接，同名行不能跨口径相加。

## 四　事后分析的脚本边界

| 脚本 | 目的 | 限制 |
|---|---|---|
| [contrasts.py](Data/contrasts.py) | 复算分量、平均功率、交叉损耗持平条件以及主要板对差值 | 在已归档的器件价格和既定布局下重算 |
| [partial_coverage.py](Data/partial_coverage.py) | 重建 V、LA 的已知分量，保留缺价符号，V 全板作阳性对照 | 只报告 1,011 对覆盖子集和条件阈值，严格区分 v2 主对照 |
| [scenario_screen.py](Data/scenario_screen.py) | 从共同情景可用性和 O0 峰值上限逐层筛选 R4 候选 | 32 个设定没有样本概率 |
| [analyze_order.py](Data/analyze_order.py) | 提取异路直段交点及有向环，检查不共路见证 | 限定投影角与端点距离，未穷尽完整曲线 |
| [paired_reversal.py](Data/paired_reversal.py) | 以 V 为共同基准，核对 6,144 个通道值，逐路求两个方向同时成立的敏感性界 | 名义差值的相等容差为 10⁻⁹ dB。下界对已登记的器件代价范围有效。各路最坏条件不必同时发生。 |
| [paired_channels.py](Data/paired_channels.py) | 验证三板通道哈希、升降价，确定配对测试对象和比较的分辨条件 | 标注 NOT_RUN 的是将来要做的同条件整路验证。表内现有数值是局部加和预测。 |

主稿所有关键数字的入口为 [69 项核心证据](../05_Research_Audit/论文核心结论与证据对应表.csv)。作者复核后如更换模型或新增证据，请另存版本，保留原来的标识、口径和限制。
