from pathlib import Path
import sys
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'02_SourceCode'))
from wg import *
from experiment import check,CFG
cfg=check();D=BASE/'09_Origin_Data';reports=BASE/'10_Reports'
def load(n):return read(D/(n+'.json'))
def indexed(n):return {r['group']:r for r in load(n)}
def joined(fn):return '\n'.join(fn(g)for g in data)
data=indexed('Fig5b');modules=indexed('Module_Switches');stages=indexed('Stage_Times')
ts={(r['group'],r['reference']):r for r in load('Time_Checkpoints')};classes={(r['group'],r['structure']):r for r in load('Structure_Counts')};rel=load('Coverage_by_Relation')
gate=read(reports/'fairness.json');assert gate['pass_all']
real=[r for r in data.values()if r['board_pass']]
def when(x):return f'{x:,.3f}' if x!=None else '—'
def number(x):return f'{x:,}' if x!=None else '—'
def summary(g):
    v=data[g];m=modules[g]
    return f"|{g}|{m['layer_optimization']}|{m['geometric_optimization']}|{v['routed_channels']}|{v['unrouted']}|{v['routed_fraction']:.2%}|{v['native_pending_pairs']:,}|{v['terminal_all_crossings']:,}|{v['terminal_all_unique_pairs']:,}|{when(v['runtime_s'])}|"
def details(g):
    v=data[g];t=stages[g]
    return f"|{g}|{when(v['first_full_s'])}|{number(v['transitions'])}|{when(v['length_m'])}|{v['dp_calls']:,}|{v['candidate_evaluations']:,}|{t['height_reroutes']:,}|{t['stop_reason']}|"
def time_row(g):
    x=ts[g,'last_at_or_before_300s'];y=ts[g,'final'];h=ts[g,'first_sweep']
    return f"|{g}|{h['native_conflict_pairs']:,}|{x['elapsed_s']:.3f}|{x['iteration']}|{x['native_conflict_pairs']:,}|{y['elapsed_s']:.3f}|{y['iteration']}|{y['native_conflict_pairs']:,}|"
def validate(g):
    x=data[g];q=[z['pending']for z in rel if z['group']==g]
    return f"|{g}|{q[0]} / {q[1]} / {q[2]}|{x['terminal_all_violations']:,}|{x['terminal_all_unresolved']}|{x['geometry_violations']}|{x['unresolved']}|{x['min_3d_radius_mm']:.3f}|{x['min_3d_clearance_um']}|"
def count(g):return data[g]['routed_channels']
def inc(a,b):
    x=count(b)-count(a)
    return f'多 {x} 条' if x>0 else f'少 {abs(x)} 条' if x else '相同'
def retention(g):
    m=modules[g];return f"{m['retained']}/{m['retention_denominator']}（{m['retention_fraction']:.2%}）"
def classify(kind,title):
    a,b=[classes[g,kind] for g in ('B3','B4')]
    return f"|{title}|{a['generated_candidates']:,}|{a['distinct_evaluated_candidates']:,} / {b['distinct_evaluated_candidates']:,}|{a['selected_channels_1024']} / {b['selected_channels_1024']}|{a['adopted_channels']} / {b['adopted_channels']}|"
struct='\n'.join(classify(k,label)for k,label in [('basic','普通正交'),('short_s','短 S'),('variable_radius','可变半径'),('skew_turn','同步升降转弯')])
order=sorted(data,key=count,reverse=True)
a_time=next(r for r in load('Same_Iterations') if r['group']=='B4'and r['iteration']==462)
assert all(x['independent_geometry_pass']for x in data.values())
if real:
    finding='通过整板零交叉验收的组为 '+ '、'.join(r['group']for r in real)+'。'
else:
    finding='四组都未得到通过验收的完整零交叉板。'
cap=ts['B4','final'];point=ts['B4','last_at_or_before_300s']
if cap['elapsed_s']>300:
    budget=f"B4 在 {point['elapsed_s']:.3f} 秒的完整检查点尚有 {point['native_conflict_pairs']} 对占用冲突，到 {cap['elapsed_s']:.3f} 秒时有 {cap['native_conflict_pairs']} 对。"
else:budget=f"B4 在 {cap['elapsed_s']:.3f} 秒时已经停止，早于旧版 300 秒时限。"
if not data['B4']['board_pass']:budget+='本轮 B4 触发的是预先设定的迭代编号上限 760。'
else:budget+='本次与上一版的搜索策略和几何库同时变化，两次结果不能单独识别延时的效果。'
text=f"""# Fig. 5(b)　使用 Fig. 5(a) 全板高度搜索的单种子消融

**{finding}** 四组都从原始端口生成了 1,024 条高度序列。无待解冲突的线路数以 {order[0]} 最高，为 {count(order[0])} 条。{budget}

## 如何解释终点

旧的逐条驱逐程序会暂时把线路移出板面，当前 weave 在重排过程中保留所有线路，直到对整板进行冲突检查。这里列出两个独立的观察量。

- “未涉冲突”按冻结规则排除每对未解决占用冲突的双方，随后导出余下通道并独立验收。这个保守计数不代表可保留的最大值，也不能与前次驱逐程序的已安装数直接比较。待解数是受影响的通道数。
- “实际交叉”与“交叉路对”均在保留全部 1,024 条的原始终点几何上重新计算。占用冲突含潜在净距问题，不能直接当作同层交叉事件。每条线路可能涉及多个路对，同一对也可能多次相交。

|组别|分层|几何|未涉冲突|待解|未涉冲突占比|占用冲突路对|实际交叉|交叉路对|求解秒数|
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
{joined(summary)}

|组别|首次全通 (s)|合格整板升降|合格整板长度 (m)|星形 DP 调用|候选评估|累计线路重布|停止原因|
|---|---:|---:|---:|---:|---:|---:|---|
{joined(details)}

一个候选评估可在不同主体层上做多次星形 DP。重布次数包含冲突线路和随机选中的其他线路。round_limit 表示完成编号 0 至 760 的全板搜索。整板性能列只收录首次全通后通过独立验收的结果。空缺指标不以冲突板或局部板替代。

## 300 秒是否足够

|组别|首轮冲突路对|300 秒前末次记录 (s)|当时迭代编号|当时冲突路对|终点 (s)|终点编号|终点冲突路对|
|---|---:|---:|---:|---:|---:|---:|---:|
{joined(time_row)}

300 秒观察值取本轮正常日志中不晚于该时刻的最后一个完整检查点。若程序提前结束，则取实际终点。没有另跑限时组。搜索经历冲突反复，终点未必优于中间检查点。09_Origin_Data/Same_Iterations.csv 给出按相同迭代编号的记录，未发生的轮次留空。求解时间同样受系统负载影响。

## 同一套高度求解框架，为什么结果不同

**旧版的 868 条确实是在限时中断时记录的。** 原来的 kernel.cpp 在处理缺线队列时检查时间，旧 B4 的日志记录了迭代编号 7 的 timeout，随后在 299.945 秒结束。它已经安装了 868 条，有 156 条未布通。日志无法证明放宽限时后能否补齐。旧记录和本轮的计数方式不同，两数相减不能表示布线增益。

**本轮的直接停止条件是迭代编号上限。** 四组都设定 3,600 秒总时限，均到达编号 760，均未触发全通后的两阶段优化。B3 和 B4 在 300 秒之前就已结束。B1 和 B2 运行超过 300 秒，终点的冲突对数均高于接近 300 秒时的记录。保持现有迭代上限，单独延长 B4 的墙钟预算不会改变这条已记录的搜索轨迹。没有试验增加迭代次数的效果。

|迭代编号|A 原生冲突路对|B4 原生冲突路对|B4 未涉冲突通道|B4 全板独立验出的真实交叉|
|---|---:|---:|---:|---:|
|0|3,534|4,079|84|未导出|
|200|18|63|923|未导出|
|462|0|23|987|未导出|
|536|已清零|8|1,008|4|
|760|已清零|92|885|20|

**第 536 轮至终点发生了什么。** weave.cpp 第 429 至 489 行沿用 A 的重布线循环。DP 对当前拥挤和历史冲突计价，下一轮重算冲突线路以及随机抽取的其他线路。记录分数等于冲突单元对数加三倍冲突路对数，再加极小的升降项。刷新记录时保存 best.moves，后续搜索仍从当前状态继续，允许暂时变差。只有冲突清零才进入优化。本次按运行前规则用 final.moves 作为正式终点。

B4 在 174.166 秒、编号 536 时取得最好的原生分数。8 对占用冲突中有 4 对发生同层交叉，2 对只有净距问题，另 2 对仅被原生占用检查标记。终点 92 对相应分成 20、33 和 39 对。两个时刻的占用冲突路对没有重合。8 对全部被解除，其他位置出现了新冲突。1,008 只表示该时刻未涉原生冲突的通道数，独立检查的是当时全部 1,024 条。即使取该记录也无法通过整板验收。

**初始层和几何都不同。** 实验结束后按线路编号比对 A 的 paths.in 与 B4 的候选及首轮选择。初始层取求解输入中的 q.init。投影一致要求有向图元顺序、端点、弧心、半径、转角、长度对应相同，数值容差为 10⁻⁷。只比较平面投影和输入层标签，未把历史高度序列送入求解器。

|线路关系|线路数|初始层相同|B4 库中含 A 投影|B4 选中 A 投影|初始层和所选投影都相同|
|---|---:|---:|---:|---:|---:|
|同边|368|323|21|16|9|
|对边|256|38|32|32|10|
|邻边|400|238|400|178|105|
|合计|1,024|599|453|226|124|

A 直接使用 G4 同边回返，B4 根据端口重建臂长。对边的换道位置由不同随机序列生成。邻边的 400 个 A 投影都还在库中，首轮实际选择了其中 178 个。按现有图元定义，571 条线路的候选中没有与 A 对应投影完全相同的项。B4 无法按原样重现 A 的整套投影，其他投影是否存在零交叉解仍是开放问题。

B3 和 B4 共享同一候选库。打开分层后，B4 首轮有 999 条的初始主体层记录与输入标签相同，终点按水平总长度统计有 367 条仍保留该标签。两组首轮选定的投影有 293 条不同。分层影响了几何选择，后续搜索允许重新分配高度。四组结果可以比较模块开关在本次配置下的效果，无法单独分离 G4、随机种子和不同初始布局各自造成的差距。

所有对照均在本轮求解与独立验证结束后完成。原始证据见 09_Origin_Data 下的 Saved_States.csv、B4_Residual_Pairs.csv、A_B_Conflict_Trace.csv、A_B4_Input_Comparison.csv、B3_B4_Choices.csv 与 10_Reports/postcheck.json。旧版工程和历史 A 工程只供事后核对。

## 四项问题

1. **只用高度搜索与冲突重布线。** B1 未涉冲突 {count('B1')} 条，终点全板真实交叉 {data['B1']['terminal_all_crossings']:,} 次。{'本次实现完整零交叉。'if data['B1']['board_pass']else'本次没有实现完整零交叉。'}
2. **加入分层。** 特殊几何关闭时，B2 比 B1 的无冲突通道{inc('B1','B2')}。特殊几何开启时，B4 比 B3 {inc('B3','B4')}。按终点各高度水平长度之和最大的主层统计，B2 保留 {retention('B2')}，B4 保留 {retention('B4')}。分母只含独立验收的线路。两组在 1,024 条原始终点上的标签保留数为 {modules['B2']['all_plans_retained']} 和 {modules['B4']['all_plans_retained']}。
3. **加入特殊几何。** 分层关闭时，B3 比 B1 的无冲突通道{inc('B1','B3')}。分层开启时，B4 比 B2 {inc('B2','B4')}。三类特殊几何一并开启，不把差值归于单一构型。
4. **完整方法。** B4 的无冲突通道数在这四组中排第 {order.index('B4')+1}。{'各组均全通，可直接查整板指标。' if len(real)==4 else '它的终点全板交叉最少，结束也最早。四组均未全通，无法比较合格整板的升降、总长度或首次全通用时。'}

## 开关的实际调用

|结构|每个 ON 组生成|实际评估的不同候选 B3 / B4|1,024 条中选用通道 B3 / B4|验收通道中选用 B3 / B4|
|---|---:|---:|---:|---:|
{struct}

全部基础候选一致。未预布或锁定任何路线。方向层分配开启时将 60,000 步退火生成的初始主层直接输入首轮星形 DP。关闭时自由枚举可达主体层。几何候选只在首轮针对相同已布邻路进行选择，选定后沿用 A 的固定投影。后续高度重布可改变主体层。普通正交弧、平面双弧与垂向弧使用同一 R ≥ 15 mm 约束。空间转弯以刚性边纳入 DP，无额外斜切路径或损耗项。

## 独立验收

|组别|待解同边 / 对边 / 邻边|全板违规项|全板未决|验收范围违规|验收范围未决|验收范围最小半径 (mm)|验收范围最小净距 (μm)|
|---|---:|---:|---:|---:|---:|---:|---:|
{joined(validate)}

全板违规项包括连续净距检查发现的曲线段问题，以及出现交叉时记入的一项硬约束失败。交叉事件按交点另计。各组验收范围内的真实交叉事件和唯一交叉路对均为 0。只有 1,024 条同时满足要求时 board_pass 才为真。完整几何、实际交点、占用冲突路对和逐通道数据在各组目录与 08_Validation 中。

## 与历史 A 的关系

A 的旧结果从 G4 及 jitter5 开始，首轮主层来自 G4，搜索种子 23，在编号 462 达到首个零冲突。此处复用了 weave.cpp 的全板高度求解框架，没有输入 G4 和历史计划。四组按原始连接表重建 U 臂长及投影，使用种子 11，关闭历史弱方向偏好，以便分层 OFF 不收到隐含的方向偏好。增加可切换的投影选择和同步转弯边，去掉历史优化中的光学排序。不能把两次实验的差异单独归因于分层、几何、初始化或时间预算。

原版源码及本轮改动见 02_SourceCode/original_A/weave.cpp、weave.cpp 和 weave.diff。相邻判定、近邻建图、普通垂向过渡、普通 DP 转移、历史拥挤代价与冲突累计循环已核对。10_Reports/source_audit.json 与 fairness.json 记录实际证据。四组的配对检查通过。冻结配置散列为 {sha(CFG/'locked.json')}。所有结论仅限这一组种子和参数。
"""
text=text.replace('占用冲突路对','占用冲突路对')
for p in [reports/'中文实验总结.md',BASE/'中文实验总结.md']:p.write_text(text,encoding='utf8')
print(text[:880])

