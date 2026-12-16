# 从原始端口空板布线的证据核对

**Internal research draft — Not for submission**

本次扫描尚未定位可识别为“从原始端口表直接布线”的完整 5 组主实验、5 组对照和独立先导记录。用户提供的 2,040 和 1,995 两个数值保留为待查线索。没有将它们纳入可复算的实验表、效应量或结论。此判断限于下述检索范围，不证明其他目录或未归档的实验不存在。

2026 年 12 月 16 日，作者确认暂时没有可补充的原始资料，按待核处理。后续只有找到独立输入、运行记录和终态几何后，才会变更此状态。

## 排除同数值误配

[历史命中逐行记录](intermediate_counts.csv) 由 [check_intermediate.py](check_intermediate.py) 生成。对每个命中，脚本核对日志的迭代号、终态文件哈希、来源板哈希及终态曲线升降数。

| 历史搜索 | 日志中的匹配值及迭代号 | 校验文件绑定的来源 | 终态升降次数 |
|---|---|---|---:|
| s1 | 第 66 轮为 2,040，第 105–108 轮为 1,995 | runs/epsilon/routes_spatial.json | 1,894 |
| s2 | 第 78 轮为 2,040 | runs/epsilon/routes_spatial.json | 1,877 |
| s3 | 第 240–241 轮为 1,995 | runs/b1/routes_spatial.json | 1,968 |

表中日志均在 experiments/optimize_1024/runs 下。八条命中只描述搜索过程。仅凭升降次数相同，无法识别为所需主实验或先导结果。

其他易混淆的材料包括下列三项。

- experiments/direct_8204/run.py 读取 Z8204 的 routes_l3d.json。代码清空内部占用并重新安排线路，但输入仍包含已有几何。其 A、B、C、B80 对照回答的是固定候选窗口与空间弯问题。
- 1217-report-materials/experiments/variable_bend_radius_1024 的 E3_structures_routing 包含“空板”结构族试验。G0 R15 记录为 415/1110 个可动主体，81 个交叉。该数据不代表 1,024 路完整零同层交叉布局。
- REAL512_TOPOLOGY_MIGRATION_20H_R15 采用另一组映射，出现五个种子也不足以认定与本次的 1,024 路数据一致。

## 搜索范围

以 OE_Paper/05_Research_Audit 的项目索引为起点，排除依赖和 Git 元数据后有 213,096 条文件路径可供词项匹配。检查中英文路径、常见文本与源文件，另查 ZIP 成员名、Word 正文、PowerPoint 幻灯片及备注、Excel 共享字符串。文本初筛限制单文件 3 MB，略过临时目录、冗余备份与大量 RSoft 输出。对重点实验目录和工作树另行搜索确切数字、升降字段和关键词。附加检查覆盖 7 个布线或损耗相关 ZIP 中共 4,531 项小型文本和程序。Word、演示或压缩包初筛中有 3 项无法按 ZIP 打开，其中一项是 Office 临时锁文件，另外两项位于 tmp。图片中不可搜索的文字、其他格式以及未归档实验没有得到穷尽核查。

另核对本地 1217-report-materials 的 Git 分支、提交主题和注册工作树。与本题直接相关的 sp3d、publish-zero-1024、publish-loss-aware-1024 没有额外的未跟踪或忽略条目。项目索引筛查脚本、路径列表、命中与解析错误记录保存在 OE_Paper/_work/geo 下的 discover.py、all.txt 和 discoveries.txt。检索词包括“空板”“原始端口”“先导实验”“五个种子”、blank board、empty board、from ports、ports only、from scratch、2040 和 1995。

## 后续可以闭合证据链的材料

若定位到独立归档，首先核对端口表哈希、启动参数及读取输入的程序段，确认初始条件是否仅含端口信息。随后逐次绑定种子、预算、成功或失败状态、几何文件、验证器结果、交叉数和升降次数。主实验与对照按原协议匹配，先导实验单列。历史候选库的 1,778 次最优性仍限于其已列出的整路选项。

## Reporting note

The five main trials, five controls and separate pilot described as starting from raw port data remain unverified in the inspected material. The numerical matches in the historical search logs are intermediate states tied to existing source boards. They cannot establish those independent results or an end-to-end run from ports to the certified library solution.

