# Fig. 5(a) 复现与 Fig. 5(b) 两版消融实验

2027 年 1 月 2 日的实验记录。**Fig. 5(a) 的 Z8204 通过了 1,024 通道整板零交叉验收。Fig. 5(b) 两版各四组均未通过整板验收。** 两版 B 均仅运行 seed 11。单次结果不能用于显著性推断。

| 实验 | 起点与求解器 | 结果与证据 |
|---|---|---|
| [A · 历史复现](Fig5a_Replication_20270102_201059/中文说明.md) | C4、E3 按历史流程重跑。V2 与 Z8204 分别从同一冻结 G4 起跑。Z8204 使用原始 weave.cpp、jitter5 和搜索种子 23 | [四行表](Fig5a_Replication_20270102_201059/Fig5a.csv) · [几何](Fig5a_Replication_20270102_201059/Geometry/) · [逐路和逐交点](Fig5a_Replication_20270102_201059/Results/) · [三阶段检查](Fig5a_Replication_20270102_201059/Z_stages.json) · [复跑脚本](Fig5a_Replication_20270102_201059/reproduce_all.py) |
| [B · 首版](Fig5b_Ablation_Seed11_20270102_202535/README.md) | 原始连接表，kernel.cpp，逐条安装、驱逐和联合重排，300 秒 | [结果说明](Fig5b_Ablation_Seed11_20270102_202535/中文实验总结.md) · [CSV](Fig5b_Ablation_Seed11_20270102_202535/09_Origin_Data/Fig5b.csv) · [Excel](Fig5b_Ablation_Seed11_20270102_202535/outputs/01a2d64d-f27e-7181-b428-20ade277d71b/Fig5b.xlsx) · [运行历史](Fig5b_Ablation_Seed11_20270102_202535/09_Origin_Data/Convergence_History.csv) · [复跑脚本](Fig5b_Ablation_Seed11_20270102_202535/02_SourceCode/rerun.py) |
| [B · 改用 A 框架](Fig5b_Ablation_Seed11_20270102_212311/README.md) | 原始连接表，从 A 的 weave.cpp 派生，首轮选择投影，随后全板高度重排，迭代编号 0 至 760，总时限 3,600 秒 | [结果和原因排查](Fig5b_Ablation_Seed11_20270102_212311/中文实验总结.md) · [CSV](Fig5b_Ablation_Seed11_20270102_212311/09_Origin_Data/Fig5b.csv) · [Excel](Fig5b_Ablation_Seed11_20270102_212311/outputs/01a2d64d-f27e-7181-b428-20ade277d71b/Fig5b.xlsx) · [独立验收](Fig5b_Ablation_Seed11_20270102_212311/09_Origin_Data/Validation_Summary.csv) · [复跑脚本](Fig5b_Ablation_Seed11_20270102_212311/02_SourceCode/rerun.py) |

## 四组实际运行结果

四组均开启高度序列动态规划和冲突重布线。首版统计结束时已安装的线路。新版保留全部 1,024 条，再将每对未解占用冲突涉及的两条线路都剔除，独立检查剩余子集。**两版通道数不能直接相减。**

| 组别 | 分层 | 特殊几何 | 首版已安装 | 新版通过检查的子集 | 新版全板真实同层交叉 | 新版用时 (s) |
|---|---|---|---:|---:|---:|---:|
| B1 | 关 | 关 | 641 | 257 | 496 | 1,126.640 |
| B2 | 开 | 关 | 619 | 226 | 529 | 886.651 |
| B3 | 关 | 开 | 805 | 793 | 44 | 288.212 |
| B4 | 开 | 开 | 868 | 885 | 20 | 247.271 |

新版主表的 `crossings` 按验收子集统计，`terminal_all_crossings` 按全板终点统计。合格整板升降次数和长度留空。四组几何、失败记录、逐通道状态、逐交点数据和原始进程日志保存在各自目录中。

## 为什么 B4 没有清零

- 首版 B4 [在限时中断时安装了 868 条](Fig5b_Ablation_Seed11_20270102_202535/07_B4_FullMethod/Convergence_History.csv)。新版 B4 在 247.271 秒达到迭代编号上限，未触发时间上限。
- [原生评分最佳状态和正式终点](Fig5b_Ablation_Seed11_20270102_212311/09_Origin_Data/Saved_States.csv) 分别在编号 536 和 760。独立检查当时的全部线路，分别有 4 处和 20 处真实同层交叉。[冲突路对明细](Fig5b_Ablation_Seed11_20270102_212311/09_Origin_Data/B4_Residual_Pairs.csv) 显示此间原来的 8 对占用冲突均已解除，终点出现了另外 92 对。
- A 的高度框架可复用，B 的冷启动约束仍要求从端口重新生成布局。A 与新版 B4 的初始主层和选定投影同时相同的线路共 124 条。详见[逐通道比对](Fig5b_Ablation_Seed11_20270102_212311/09_Origin_Data/A_B4_Input_Comparison.csv)和[逐轮对照](Fig5b_Ablation_Seed11_20270102_212311/09_Origin_Data/A_B_Conflict_Trace.csv)。比对仅在求解结束后进行。没有把历史解或其他实验组的解输入 B。
- [A 原始源码](Fig5a_Replication_20270102_201059/experiments/zero_crossing_1024/weave.cpp) · [首版 B 源码](Fig5b_Ablation_Seed11_20270102_202535/02_SourceCode/02_Router/kernel.cpp) · [新版 B 源码](Fig5b_Ablation_Seed11_20270102_212311/02_SourceCode/weave.cpp) · [源码差分](Fig5b_Ablation_Seed11_20270102_212311/02_SourceCode/weave.diff) · [冻结配置](Fig5b_Ablation_Seed11_20270102_212311/03_Configurations/locked.json) · [公平性检查](Fig5b_Ablation_Seed11_20270102_212311/10_Reports/fairness.json)

## 下载与检查

每个实验目录保留各自的输入、脚本、配置、日志和原始输出。B 的两版目录名包含独立的运行时间戳。需要复核跨版本比较时，保留三个目录的同级关系。原始运行日志中的路径指向实验机。Windows 下建议使用短路径。复跑 A 时使用 Zig 0.13.0，通过 `--zig` 指定本机编译器。

[文件清单](SHA256SUMS.txt) 覆盖本目录内除清单本身以外的全部归档文件。在本目录运行 `python -B verify_archive.py` 即可只读核验，无需求解。分目录的 `SHA256SUMS.txt` 对应发布内容。在剔除本机编译器、编译测试目标文件、链接器中间文件、调试符号或工作簿检查缓存的目录中，原始清单另存为 `SHA256SUMS.local.txt`。保留锁定配置引用的求解器程序及源代码。

