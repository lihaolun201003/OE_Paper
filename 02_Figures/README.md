# 读图、改图与离线复现

**Internal research draft — Not for submission**  
2026 年 12 月 16 日。图中术语、坐标和单位为英文。审阅以 [PDF](PDF/) 为准，排版和文字调整可用 [SVG](SVG/)，[PNG](PNG/) 适合放入 Word 和演示文稿。每幅图宽 376 pt，约 132.64 mm。PNG 宽 3,133 像素，名义分辨率为 600 dpi。请保留图注中的示意、倍率、口径与辅助编程说明。

## 六张主图应怎样读

| 图和源程序 | 读者要解决的问题 | 可复算输入及边界 |
|---|---|---|
| [1 系统](PDF/Fig1_Architecture.pdf) · [程序](code/fig1_architecture.py) | 固定端口为何需要在有限厚度内错开 | [端口](data/F1_ports.csv)、[高度](data/F1_stack.json)、[O0 路径](data/F5_Z1778.json.gz)。a 中同边连线向内弯以显示配对。b 取 9 条真实路径，z 放大 32 倍。不能从 a 数同层交叉。 |
| [2 拓扑](PDF/Fig2_Topology.pdf) · [程序](code/fig2_topology.py) | 分配高度后，冲突图分数为何仍不能预测能否全部布通 | [完整族内冲突边](data/F2_conflict_edges.csv)、[分组](data/F2_groups.csv)、[高度筛选](data/F2_screening.csv)、[布局](data/F2_checkpoints.csv)。a、b 取实际的五条南北连接作图示。e 标出布通数，空心方块为未布通全部连接的解。 |
| [3 几何](PDF/Fig3_Geometry.pdf) · [程序](code/fig3_geometry.py) | 哪些局部结构有配对实验支持 | 通道 10 的 [关闭](data/F3_shortS_off.json) 和 [开启](data/F3_shortS_on.json) 结果、[通道 741](data/F3_F5_Z1778_r741.json)、[短 S 弯配对](data/F3_ablation.csv)、[半径对照](data/F3_radius.csv)。b、c 为解析构造，d 为真实空间弧，z 放大 84 倍。 |
| [4 光学](PDF/Fig4_Optical_components.pdf) · [程序](code/fig4_components.py) | 为什么相同数量的交叉或升降具有不同代价 | [FemSIM 采样](data/F4_mode.csv)、[75 个角节点](data/F4_angle.csv)、[FullWAVE](data/F4_fullwave_file.csv)、[双圆弧](data/F4_transition.csv)、[11 对同端位姿器件](data/F4_pairs.csv)。a 为纵向能流除以峰值，97 × 97 格点逐格绘出。c 的范围条对应发布版 v3，450 µm 未过边界检查，700 µm 仅诊断。 |
| [5 布局](PDF/Fig5_Routed_layouts.pdf) · [程序](code/fig5_layouts.py) | 同层交点归零时，每路走了怎样的空间路径 | [基线](data/F5_Base.json.gz)、[V](data/F5_V.json.gz)、[Z8204](data/F5_Z8204.json.gz)、[O0](data/F5_Z1778.json.gz)、[逐路预算](data/F5_F6_channels.csv.gz)。a–c 为同尺度俯视，橙线固定为 741。d 中各路按各自三维弧长取样。e 的最末组包含 6 至 26 次。 |
| [6 权衡](PDF/Fig6_Optical_tradeoffs.pdf) · [程序](code/fig6_optics.py) | 消掉交叉何时合算，优化均值能否保护最坏通道 | [逐路](data/F5_F6_channels.csv.gz)、[整板](data/F6_summary.csv)、[38 个预算](data/F6_frontier.csv)、[22 种设定](data/F6_scenarios.csv)。a 的升降项含完整空间件。b 的分布按通道计。d 是各情景分别取两板峰值再相减，横轴按差排序。 |

**读图练习**　先遮住图 6(a) 的总数，只看 V 和 Z8204。去掉紫色交叉项，是否足够补偿橙色升降项的增长？再看 O0。它与 Z8204 同为零同层交叉，深蓝色传播项也缩小了。这两步就是正文式 (7) 的来源。

## 六张补充图

| 图 | 程序与输入 | 使用限制 |
|---|---|---|
| [S1](PDF/FigS1_Corner.pdf) | [角区几何](code/supp1_bounds.py) 与 [端口坐标](data/F1_ports.csv) | 609–612 的端点次序与极限弧。图示配合 [证明](../04_Supplementary/Geometry/Transition_bound.md) 阅读。 |
| [S2](PDF/FigS2_Legacy.pdf) | [历史角响应](code/supp2_legacy.py) 与 [两板全部事件](data/F4_legacy_events.csv.gz) | v2 两侧求解器的分段响应。计物理事件一次，预算计两臂。 |
| [S3](PDF/FigS3_Numerical_checks.pdf) | [网格及整路](code/supp3_numerics.py)、[器件分级](../04_Supplementary/Optics/data/grid_components.csv)、[整路记录](../04_Supplementary/Optics/data/whole_route_checks.csv)、[O0](data/F3_F5_Z1778_r610.csv) 与 [O2](data/F3_F5_O2_r610.csv) | a 中各序列独立排序。c 中两种接收口径共用同一算例次序。d 给出后续检验对象，尚缺该对路径的整路传播对照。 |
| [S4](PDF/FigS4_Write_order.pdf) | [次序图](code/supp4_order.py)、[投影交点](../04_Supplementary/Write_order/O0_projected_crossings.csv)、[双向约束](../04_Supplementary/Data/order_witnesses.csv) | 限定从 +z 入射、整路连续写入且交点处先深后浅。尚未确定工艺是否强制这些约束。 |
| [S5](PDF/FigS5_Model_sensitivity.pdf) | [共享器件扰动](code/supp5_sensitivity.py)、[两板对照](../04_Supplementary/Optics/data/v3_contrasts.csv)、[配对覆盖表](../04_Supplementary/Data/partial_coverage_paired.csv)、历史事件和公共角表 | a、b 限已定价的几何。c、d 属事后诊断，1,011 对通道不能代替整板。区间没有置信水平。 |
| [S6](PDF/FigS6_Paired_channels.pdf) | [绘图程序](code/supp6_paired.py)、[逐路双侧比较](../04_Supplementary/Data/reversal_by_route.csv.gz)、[器件区间重算](../04_Supplementary/Data/paired_reversal.py)、[符号与计数](../04_Supplementary/Data/reversal_summary.csv) | a 每点是一对固定端口的两次比较，右下象限有 698 条通道。b 横轴为所要求的最小损耗差，纵轴为两边都超过该阈值的通道数。点线是共同价格变动下的计数下界。 |

## 如何重画

从 `OE_Paper` 目录执行。默认校验只需 Python 3.10 以上标准库。`--full` 在临时副本内重算附加分析和图形，不覆盖当前版本。测试依赖见 [requirements.txt](requirements.txt)。本机使用 Python 3.10.11 和 Arial，缺字体时依次尝试 Liberation Sans 和 DejaVu Sans，需重新检查字宽及图例。

```powershell
python -B 04_Supplementary/replay_bundle.py
python -B 04_Supplementary/replay_bundle.py --full
```

只改一张图时，运行对应脚本即可。下列命令会更新本目录的图或检查表。先将整套资料另存为工作副本，便于对比改动。

```powershell
python -B 02_Figures/code/fig6_optics.py
python -B 02_Figures/code/build_figures.py
python -B 02_Figures/code/check_figures.py
```

- [统一样式](code/style.py) 决定字号、宽度与色标。[曲线重建](code/curves.py) 从线、平面弧、竖向弧和弯中升降参数重建中心线。主图直接使用本目录的 `data`，补充图还需保留 `04_Supplementary` 相对位置。
- [原始摘录](code/prepare_data.py) 只在原项目、v3 工作树和 O2 导出均在位时使用。它会重建资料和来源索引。离线复现无需运行它。`.csv.gz` 使用 gzip 压缩，pandas 可自动识别。
- [图件检查表](figure_preflight.csv) 记录尺寸、字体、最小字号、白边和 SHA-256。每幅 SVG 保留文本对象，未嵌入栅格图。图 4(a) 的原始网格较多，编辑时建议先选图层。修改数据或字号后要看最终尺寸的彩色、灰度与 PDF 渲染，数值检查无法判断注释是否遮线。
- [PDF 矢量恢复](code/vector_pdf.py) 用原始矢量图替换当前工作稿 Word 打印输出中的压缩图框。仅适用于相同图序、单图页和图框尺寸，依次传入原始打印 PDF 和不同名的输出 PDF，补充材料另加 `--supplement`。交付 PDF 已完成该步骤。作者改图、增删页后应先确认图序，再复核整份 PDF。
- 绘图和核验代码有 AI 辅助。所有数值来自既有记录或列明的计算。未用生成式图像替代路由结果、物理场或实验曲线。详见 [使用记录](../05_Research_Audit/AI辅助使用记录.md)。
