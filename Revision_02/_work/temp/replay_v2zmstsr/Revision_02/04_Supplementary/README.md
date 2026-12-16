# 补充材料与数值复核

**Internal research draft — Not for submission**

[Supplement 1 可编辑版](Supplement_1.docx)和[阅读版](Supplement_1.pdf)共八节，每节一页，引用编号沿用英文主稿。以下内容可让读者复算已保存的决策和数据。没有重跑路径搜索或光场仿真。

## 快速复核

保留交付包中的 `01_Manuscript`、`02_Figures`、`04_Supplementary` 与 `05_Research_Audit`，从包根目录运行。Python 3.10 及以上，仅用标准库，保持断言开启。`verify.py` 只读随稿文件，不需下载数据或安装求解器。

```text
python -B 04_Supplementary/verify.py
```

末行应以 `PASS. Portable numerical exhibits agree.` 开头。实际记录见[复核日志](../05_Research_Audit/checks/portable_replay.log)。程序检查数据、算法输出及证书的相互一致性，也会从三个 Word 文件读取 13 张科研表，逐格核对 322 个数值或应留空的单元格。详见[表格逐格核验](../05_Research_Audit/表格逐格核验.csv)。它不能检验未提供的试验，也不能替代器件实测。

| 页 | 先看什么 | 可以核对的内容 |
|---|---|---|
| S1 | [初始分配](Data/initial_assignment.csv)和[构造汇总](Data/construction_runs.csv) | 八组返回线、容量、两次拼接、六处引线更改，四组冻结曲线的验收摘要。已布零违规与全通分开。 |
| S2 | [相同起点的配对](Geometry/ablation_pairs.csv) | 图 S1 与表 S3 只用 `group=primary` 的三对，图中的一条波导是第 10 路。递推给出高度搜索的决策，实际分支的代价会变化。 |
| S3 | [布局来源](Data/library_lineage.csv)、[真实替换](Data/patch_741.csv)、[空间转弯对照](Geometry/turn_controls.csv) | 五项组合见各自的 `output`。输入路径及 SHA-256 逐行列出。不能把它们按表序当作一次搜索。 |
| S4 | [端口界](Geometry/check_bounds.py)、[完整选择回查](Geometry/replay_selection.py) | 从端口顺序、角区和固定路径候选分别推导两个下界。检查 24 份输入的成员关系、去重、冲突集合和可行解。 |
| S5 | [计价清单](Data/route_recipes.csv.gz)、[器件响应](Data/component_prices.csv.gz)、[每路损耗](Data/route_optics.csv.gz) | 用器件键重建费用，按实际交点锐角重算参考板交叉项，比较基模与三导模两种接收。 |
| S6 | [网格分级](Optics/data/grid_counts.csv)、[整路核对](Optics/data/whole_route_checks.csv) | 15 个 BeamPROP 设置对应的整路偏差、接收方式、区间和重算记录。 |
| S7 | [同库选择](Data/library_costs.csv.gz)、[参数响应](Data/profile_costs.csv.gz)、[最差通道](Data/profile_worst_routes.csv)、[早期配对](Matched_v2/pairs.csv) | 峰值优先的整数证书、每个候选在 22 组设置下的费用、六对旧模型试验，三项分开读。 |
| S8 | [固定邻线](Geometry/level_exclusion.py)、[写入次序](Write_order/check_screen.py)、[串扰覆盖](Optics/data/xt_scope.csv) | 分别重算两种端部阈值规则，逐项检查双向和三角冲突证据。只有特定工艺假设下才推得顺序冲突。 |

## 对应关系

`route_id` 从 1 起，连接关系由 [F1_ports.csv](../02_Figures/data/F1_ports.csv)定义。几何坐标以 mm 储存，带 `_um` 的高度列为 µm。`index` 为候选库从 0 起的全局编号，`variant` 为同一路内从 0 起的编号。两者不可互换。`route_hash` 用于关联存档几何。同一通道的不同走法有不同指纹。`O0_selected` 和 `O2_selected` 各自挑出 1,024 条，直接表明哪条被选中。

[五套完整几何](../02_Figures/data)供 Fig. 1–4 和复算共用。文件名沿用 `F5_` 数据前缀，`Z1778` 与 `O0` 几何一致。`direct_pairs_V2.csv` 的 V2 是可变半径几何的早期名称，与 `Matched_v2` 的光学版本无关。光学 `fund` 是基模，`guided` 是三个导模的功率和。`profile_costs.csv.gz` 每项以十亿分之一 dB 为整数单位，尺度只用于优化的数值记账。

复核中，[几何重建](Geometry/curve_metrics.py)根据直线、圆弧和空间段重算端点、连接、长度、升降与同层交点。完整连续净距检验依赖研究项目内的原验收器。可查看[原冲突见证复核日志](../05_Research_Audit/checks/geometry_proof.log)和[再次核验的五份验收摘要](../05_Research_Audit/checks)。有限库证明检查器把已经过几何验证的互斥作为输入，不重新求解能力范围外的几何问题。原文中“拒绝不合法路径”和“候选库内最优”是两项不同的核验。

若保有研究原件，可运行[原始来源脚本](../05_Research_Audit/audit_sources.py)重建分析表。它需要第一版索引、项目树、SP3D 实验目录和原始文件，且会重写派生表，建议只在工作副本内运行。原材料位置与模型差异见[口径说明](../05_Research_Audit/模型版本与实验口径说明.md)。
