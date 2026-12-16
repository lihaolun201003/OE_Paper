# 读图和复绘

**Internal research draft — Not for submission**

四张主图依次给出布线空间、同一通道的两个有记录的决策、完整布局如何绕开障碍、光学代价怎样影响选择。各图有 [PDF](PDF)、[SVG](SVG) 与 [PNG](PNG) 三种版本。前两者保留矢量图形与文字，PNG 为 600 dpi。图宽统一为 376 pt。Word 内嵌 PNG，交付的论文 PDF 以原图 PDF 替换相同图框。源数据分布在 [data](data) 与同级的 [04_Supplementary](../04_Supplementary)，请保留相对位置。

## 复绘

在交付包副本的根目录运行。程序会重写三个图件目录和检查表，在 `_work/figcheck` 产生放大及灰度检查图。无需 RSoft、联网或重新运行布线搜索。使用已经安装了 [requirements.txt](requirements.txt) 所列软件的 Python。

```text
python -B 02_Figures/code/build_figures.py
```

实际使用 Windows、Python 3.10.11 与 Arial。其他字体会改变字宽，重新排字后应复看图注和坐标。`style.py` 定义颜色、线型和输出。`curves.py` 解析水平直线、圆弧、相切双弧及空间弧。`check_figures.py` 检查尺寸、字体、矢量内容和导出哈希，见 [figure_preflight.csv](figure_preflight.csv)。单独重绘一图可直接运行对应脚本。

| 图 | 画面和证据 | 数据文件与脚本 |
|---|---|---|
| [1](PDF/Fig1_space.pdf) | 真实板边端口与物理高度。虚线只表示固定端点关系。(c) 为构造时第 741 路入板的实际升降。 | `F1_ports.csv`、`F1_stack.json`、`F5_Base.json.gz`。[脚本](code/fig1_space.py) |
| [2](PDF/Fig2_construction.pdf) | 上排为给定分组后自动构造。橙点来自 741 路的 44 个同高交点，放大与 861 路的交点。下排还原另一套历史布局中第 741 路的实际替换，虚线是替换前，实线是连续下降。 | `initial_741.csv`、`r741_parent.json`、`F5_Base.json.gz`、`F5_Z1778.json.gz`，补充数据 `initial_assignment.csv`、`initial_repair.csv`、`patch_741.csv`。[脚本](code/fig2_construction.py) |
| [3](PDF/Fig3_layouts.pdf) | 全部 1,024 条中心线与 741 路在三套完成布局的走向、弧长和高度。局部只取 629、558、534、698 四路。点图为 367 个相交处，沿直段量距离。 | `F5_V.json.gz`、`F5_Z8204.json.gz`、`F5_Z1778.json.gz`。`Geometry/longest_lines.csv`、`r741_intersections.csv` 与 `Data/channels_610_741.csv`。[脚本](code/fig3_layouts.py) |
| [4](PDF/Fig4_loss.pdf) | 平均分量、经验尾部计数、第 610 路两种选择和 22 组确定性重算。纵轴尾部用对数刻度，保留至少 1 路，阈值条件含等号。峰值优先减紧凑，末两个点由 421 路限制。 | `F5_Z1778.json.gz`、`F5_O2.json.gz`。`Data` 中 `board_metrics.csv`、`channel_comparison.csv`、`channels_610_741.csv`、`O2_scenario_rank.csv`，详见 `profile_worst_routes.csv`。[脚本](code/fig4_loss.py) |
| [S1](PDF/FigS1_short_S.pdf) | 第 10 路的实际中心线与三组配对实验。横轴为距北边距离，竖轴为板内 x。 | `F3_shortS_off.json`、`F3_shortS_on.json`、`Geometry/ablation_pairs.csv`。[脚本](code/supp1_shortS.py) |
| [S2](PDF/FigS2_corner.pdf) | 边界顺序弦与曲率约束下的极限弧。均为解析辅助图，不是布出的路径。 | `F1_ports.csv` 的 609–612 路与 S4 的几何关系。[脚本](code/supp2_bounds.py) |
| [S3](PDF/FigS3_components.pdf) | 归一化的 FemSIM 纵向能流，交叉角响应与 FullWAVE 检查，双弧及 11 组成对器件。空心符号表示有未通过数值检查的项。 | `F4_mode.csv`、`F4_angle.csv`、`F4_fullwave_file.csv`、`F4_transition.csv`、`F4_pairs.csv`。[脚本](code/supp3_components.py) |
| [S4](PDF/FigS4_numerics.pdf) | 网格比较各自排序。整路残差按同一次计算配对，118 路两个网格的残差异号。 | `Optics/data/grid_components.csv`、`whole_route_checks.csv`、`F4_fullwave_file.csv`。[脚本](code/supp4_numerics.py) |
| [S5](PDF/FigS5_write_order.pdf) | 9 与 341 路的真实投影和高度。为便于阅读交换了 x、y 方向，右图为两个位置类别。 | `F3_F5_Z1778_r9.csv`、`F3_F5_Z1778_r341.csv`、`Write_order/O0_projected_crossings.csv`、`Data/order_witnesses.csv`。[脚本](code/supp5_order.py) |

## 几何比例与图示范围

- 图 1(a) 的厚度在斜投影前放大 45 倍，(b) 竖向 1.5 倍，(c) 为 10 倍。图 3(c) 将相对 375 µm 的高度差放大 8 倍，再按观察方向投影。点间的虚线只标示高度差。设计宽度和光芯截面均不按叠加视图的笔画粗细表示。
- 图 2(c)、图 3(d,e)、图 4(c) 为独立标定的高度曲线。换算为同一毫米单位后，竖轴每毫米的显示长度与横轴之比分别为 57.8、143.9、46.1 和 211.7。图注按有效位数舍入。只有图 3(e) 使用所选直段的局部里程，其他纵剖面的横轴是各自从输入端起算的三维弧长。
- 图 2(c) 只画入端 36 mm。图 3(d) 与图 4(c) 的轨迹自然终止在各自端口，路径不做横向拉伸。图 4(a) 的空间项包含普通升降、穿弯升降、长坡及倾斜转弯，每个复合器件的附加损耗只计一次。
- 图 S3(a) 只对实存 97 × 97 数据按峰值归一化。保留光芯边界和色标。图 S3(c) 为避免重叠略移两个接收符号，横轴读数以离散高度和原表为准。700 µm 是器件诊断点，未放入 450 µm 限制内的实际路径。
- `F3_`、`F4_`、`F5_` 是沿用的数据来源前缀，实际图号见上表。`Base` 为给定分组初始板，`V` 为参考，`Z8204` 为初代，`Z1778` 对应紧凑 O0，`O2` 是峰值优先方案。初始板与后三种性能比较的来源见[实际数据流](../05_Research_Audit/系统实际数据流.md)。

[矢量嵌入脚本](code/vector_pdf.py)只用于匹配本版图框的原始 Word 打印 PDF，正文传入原始和另存路径，补充材料另加 `--supplement`。交付的论文 PDF 已处理。制图代码由 OpenAI Codex 辅助编写，详见[使用记录](../05_Research_Audit/AI辅助记录.md)。
