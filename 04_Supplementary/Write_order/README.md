# 单侧整路写入的顺序检查

**Internal research draft — Not for submission**

本节是对 O0 存档中心线的事后几何检查。它给出一个条件性反例，供讨论制造时检验。没有启动光学仿真，也没有改动路径。

## 需要先明确的工艺假设

[Charles 等，Appl. Opt. 51, 6489–6497 (2012)，第 6491 页](https://doi.org/10.1364/AO.51.006489) 讨论了其超快激光直写装置中，光束穿过已改性区域产生的像差及由此引出的写入先后问题。受此启发，考虑下列三个**额外条件**同时成立的情形。

1. 激光只从板的 +z 一侧入射，z 越小表示越深。
2. 每条波导作为一个整体写完，不能与另一条波导穿插施工。
3. 对每个严格投影交点，较深的波导必须先写。

这些条件未列入原几何验证器。实际设备是否需要第三条，取决于写入方向、焦点质量、已改性区域的光学影响与工艺能力。

## 两条路线给出的反例

| 点 | x (mm) | y (mm) | 9 号 z (μm) | 341 号 z (μm) | 相差 (μm) | 必须先写 |
|---|---:|---:|---:|---:|---:|---:|
| A | 144.375 | 77.875 | −75 | −25 | 50 | 9 号 |
| B | 144.375 | 142.125 | +25 | −25 | 50 | 341 号 |

两处均为等高直段内部的正交投影交点，各自的三维中心线高度相差 50 μm。距对应四个直段端点的最小平面距离在 A 为 0.973204 mm，在 B 为 0.248836 mm，排除了仅在段端接触的歧义。两个高度差均非零，因而与原记录的零同层交叉相容。

A 要求先写 9 号、再写 341 号。B 要求相反。两条优先关系构成有向二环，故在以上三项条件下没有覆盖这两条完整路线的写入顺序。从另一侧单面写入会同时反转两条关系，仍有二环。这个局部几何事实**不能判定 O0 不可加工**，也不能推出其他方案存在同样的交错。分段、双面或像差补偿均需另行评估，不能直接视为已验证的解法。

### English note for discussion

For the archived O0 design, two interior intersections of the projected straight segments of routes 9 and 341 have opposite depth order. Each has a vertical separation of 50 μm. If a single incident side, uninterrupted whole-route writing and a strict deeper-first rule at every projected intersection are all required, the resulting precedence graph contains a two-cycle. This conditional check concerns process scheduling. It does not predict writing defects, optical crosstalk or fabrication yield.

## 复核方法

- 原文件为 `experiments/optimize_1024/result/routes_ramp.json` 及同目录的 `validation.json`，见[原始文件 B11、G15 与摘要](../../05_Research_Audit/实验数据来源核对表.csv)。前者 SHA-256 为 `2085cb2507fa1202e3116ccbefea6fbcb6d74416edb3a10d66e3b21960f5d624`。
- [O0_segments.csv](O0_segments.csv) 保留四条直段的原始端点、记录号和高度。`part_index0` 与 `primitive_index0` 均从 0 开始，`route_id` 沿用原编号。高度取自 `parts[i].z_mm`，换算为 μm。
- [verify_order.py](verify_order.py) 用十进制精确比较坐标，直接取投影竖线的 x 和横线的 y，检查点在两线段开区间内，复核 [O0_projected_crossings.csv](O0_projected_crossings.csv) 的先后关系。这里只展示存在性见证，未将该个例外推为全板频次。
- 在本目录运行 `python verify_order.py` 交叉核对原文件、哈希及两个 CSV。仅携带本目录时，用 `python verify_order.py --standalone` 从提取的四条线段重算。选项 `--export` 可在原项目树中重建两个 CSV。只需 Python 3.10 或更新版本的标准库。
