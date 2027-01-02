from pathlib import Path
import sys,math
from collections import Counter
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'02_SourceCode'))
from wg import *
from freeze import verify_frozen,C
cfg=verify_frozen()
data=BASE/'09_Origin_Data'
reports=BASE/'10_Reports'
fair=read(reports/'fairness.json')
assert fair['pass_all']
def load(key):return read(data/(key+'.json'))
def index(key):return {r['group']:r for r in load(key)}
ss=index('Fig5b');tt=index('Stage_Times');mm=index('Module_Switches');vv=index('Validation_Summary')
H=load('Convergence_History')
cc=rows(data/'Channel_Status.csv');dd=load('Structure_Counts')
assert len(cc)==4096 and len(set((r['group'],int(r['route_id']))for r in cc))==4096
assert len(ss)==4 and all(not r['board_pass'] and r['scope']=='subset' and r['transitions']==r['length_m']==r['first_full_s']==None and r['termination']=='wall' for r in ss.values())
assert all(not r['first_full_s'] and r['best_transitions'] is None and r['best_length_m'] is None and r['routed_zero']<1024 for r in H)
assert all(x['independent_geometry_pass'] and x['geometry_violations']==x['unresolved']==x['crossings']==x['unique_pairs']==0 for x in ss.values())
assert all(abs(v['min_3d_radius_mm']-15)<1e-8 and v['min_3d_clearance_um']==50 and v['max_step_um']<=450+1e-6 for v in vv.values())
assert all(v['levels_used']==20 for v in vv.values())
assert all(t['optimization_dp']==0 and t['committed']>0 and t['committed']+t['rollbacks']==t['joint_attempts'] for t in tt.values())
assert all(sum(x['dp_evaluations'] for x in dd if x['group']==g)==t['dp_calls']and sum(x['adopted_channels'] for x in dd if x['group']==g)==ss[g]['routed_channels'] for g,t in tt.items())
def n(g):return ss[g]['routed_channels']
def delta(a,b):return n(b)-n(a)
def sign(x):return f'{x:+,}'.replace('-', '−')
def word(x):return '多 '+str(x)+' 条' if x>0 else '少 '+str(-x)+' 条' if x<0 else '相同'
def pct(x):return f'{x:.2%}'
def label(g):return f"{mm[g]['retained']}/{n(g)}（{pct(mm[g]['retention_fraction'])}）"
def group_rows(g):return [r for r in cc if r['group']==g and r['routed']=='True']
pairs=[]
for a,b,module in [('B1','B2','layer'),('B3','B4','layer'),('B1','B3','geometry'),('B2','B4','geometry')]:
    a_set={int(r['route_id']) for r in group_rows(a)}
    b_set={int(r['route_id']) for r in group_rows(b)}
    assert len(a_set)==n(a) and len(b_set)==n(b)
    pairs.append(dict(module=module,off=a,on=b,routed_off=n(a),routed_on=n(b),change=delta(a,b),change_percentage_points=delta(a,b)*100/1024,both_routed=len(a_set&b_set),on_only=len(b_set-a_set),off_only=len(a_set-b_set),neither=1024-len(a_set|b_set),full_board_comparable=False))
table(data/'Pairwise_Differences.csv',pairs)
relations=[]
for g in ss:
    for typ in ['same','opposite','adjacent']:
        total=[r for r in cc if r['group']==g and r['relation']==typ]
        rr=[r for r in group_rows(g) if r['relation']==typ]
        assert len(total)==dict(same=368,opposite=256,adjacent=400)[typ]
        keep=sum(int(r['retained'])for r in rr) if mm[g]['preferred_labels'] else None
        relations.append(dict(group=g,relation=typ,total=len(total),routed=len(rr),unrouted=len(total)-len(rr),retained=keep,retention_fraction=keep/len(rr) if keep is not None else None))
table(data/'Coverage_by_Relation.csv',relations)
def adop(g,kind):
    return next(x for x in dd if x['group']==g and x['structure']==kind)
def row(g):
    x=ss[g];t=tt[g];m=mm[g]
    counts=' / '.join(str(r['routed'])for r in relations if r['group']==g)
    return f"|{g}|{m['layer_optimization']}|{m['geometric_optimization']}|{n(g)}|{1024-n(g)}|{pct(n(g)/1024)}|{counts}|{t['dp_calls']:,}|{t['solver_runtime_s']:.3f}|"
def dp(g):
    x=tt[g]
    return f"|{g}|{x['layer_s']:.3f}|{x['catalogue_s']:.3f}|{x['construct_s']:.3f}|{x['ejected']:,}|{x['joint_attempts']:,}|{x['committed']:,}|{x['rollbacks']:,}|"
def join(f):return '\n'.join(map(f,ss))
def comparison(p):
    return f"|{'分层' if p['module']=='layer' else '特殊几何'}|{p['on']} − {p['off']}|{sign(p['change'])}|{p['change_percentage_points']:+.2f}|{p['on_only']}|{p['off_only']}|"
def structures(kind,cn):
    a=adop('B3',kind);b=adop('B4',kind)
    assert a['generated_candidates']==b['generated_candidates'] and a['candidate_channels']==b['candidate_channels']
    return f"|{cn}|{a['generated_candidates']:,}|{a['candidate_channels']}|{a['dp_evaluations']:,} / {b['dp_evaluations']:,}|{a['adopted_channels']} / {b['adopted_channels']}|{a['adopted_components']} / {b['adopted_components']}|"
st='\n'.join(structures(*a)for a in [('short_s','平面短 S'),('variable_radius','可变半径'),('skew_turn','同步升降转弯')])
comp='\n'.join(map(comparison,pairs))
best='、'.join(g for g in ss if n(g)==max(map(n,ss)))
interruptions=[read(f) for f in BASE.glob('12_Timeout_Attempt*/0?_B*/interruption.json')]
def interruption(x):
    a=x['checkpoint']
    return f"- {a['group']} 外部时钟到限时，原生进程尚未落盘终点。最后能导出的检查点在 {a['elapsed_s']:.3f} 秒，保留 {a['routed']} 条。重跑使用相同配置、相同候选和标签。中断前与重跑可逐行比对的前 {x['matching_complete_evaluation_prefix']:,} 条完整评估记录相同。"
err='\n'.join(interruption(x)for x in interruptions)
assert err
sets=rows(BASE/'08_Validation/Saved_Pack/Saved_Checkpoints.csv')
assert all(r['geometry_valid']=='True' and r['board_pass']=='False' for r in sets)
assert all(x['scope']=='subset' and x['geometry_valid'] and not x['board_pass'] for x in vv.values())
fair_n=sum(len(checks)for checks in fair['groups'].values())
frozen=sha(C/'locked.json')
score=[read(BASE/group[-1]/'layer/assignment.json')for group in cfg['groups']if group[2]]
assert all(x['initial_score']==3801 and x['final_score']==2273 for x in score)
text=f"""# Fig. 5(b) 单种子模块消融实验总结

**种子 11，每组总时限 300 秒。四组均未布通 1,024 条，均未获得整板零同层交叉解。** {best} 的终点布通数最高，共 {max(map(n,ss))} 条。已布线路均通过独立几何检查。由于缺少整板，不能比较整板升降、总长度或首次全通耗时。

## 终点结果

四组都启用沿程高度动态规划及联合重布线。分层指方向分族、专层分配和族内退火，特殊几何指三类新增构型。下表按统一时限结束时的状态统计，不取过程中布通数最大的检查点。

|组别|分层|特殊几何|已布|未布|布通率|同边 / 对边 / 邻边|DP 调用|总耗时 (s)|
|---|---|---|---:|---:|---:|---:|---:|---:|
{join(row)}

各组已布通部分均为 0 次同层交叉、0 对交叉线路。已布几何的最小三维弯曲半径为 15 mm，最小异路中心线间距为 50 μm，20 个物理高度均有使用。连续检查的违规和未决均为 0。独立验证器分别检查几何及整板完整性，四组的 geometry_valid 均为真，board_pass 均为假。没有首次全通解，全通后优化阶段均未触发。

## 四项判断

1. **仅使用第三个创新点。** B1 到时布通 {n('B1')} 条，还差 {1024-n('B1')} 条。本次没有实现 1,024 通道零同层交叉，无法由此断言该算法在其他条件下不可行。
2. **分层。** 固定特殊几何为 OFF 后，B2 比 B1 {word(delta('B1','B2'))}。固定为 ON 后，B4 比 B3 {word(delta('B3','B4'))}。分层在两种候选库下的变化方向相反。退火目标下降不能保证布通数增加。
3. **特殊几何。** 关闭分层时，B3 比 B1 {word(delta('B1','B3'))}。开启分层时，B4 比 B2 {word(delta('B2','B4'))}。两组对照的覆盖率均上升。三类结构一并启用，无法将增量分摊到各个结构。
4. **全方法。** B4 布通 {n('B4')} 条，仍缺 {1024-n('B4')} 条。只有布通覆盖率及过程计数可比，没有足够依据认定三模块同时开启能获得更好的整板综合性能。

|改变模块|开启组 − 关闭组|净增通道|布通率差（百分点）|仅开启组布通|仅关闭组布通|
|---|---|---:|---:|---:|---:|
{comp}

两组已布通的具体线路集合可能不同。末两列按原始 route_id 求集合差，二者相减等于净增通道数。所有差异仅描述单次运行，不做显著性推断。

## 模块参与情况

- 分层开启时采用从端口重建的 family_pure 方案。368 条同边回返只设置初始标签，四组均无预先装入或锁定的线路。B2 和 B4 的 60,000 步退火代理分数均从 3,801 降至 2,273，1,024 个初始标签一致。构造期对偏离标签的长度比例施加 0.12 的权重。联合事务不强制保层。按各高度水平总长度最大的层统计，B2 保留 {label('B2')}，B4 保留 {label('B4')}。分母为各组实际布通线路数。B1 与 B3 的标签全部为 −1，权重为 0，保留率不适用。
- 每组共用 30,660 个固定半径正交基础候选。特殊几何开启后，每组另生成 15,043 个候选。下表的评估次数可包含同一候选的重复调用，采用数只看终点。短 S 按连续反曲圆弧对计，可变半径按非 R15 的平面圆弧计，同步升降转弯按整段器件计。

|特殊结构|每组生成候选|涉及通道|DP 评估 B3 / B4|终点使用通道 B3 / B4|终点结构数 B3 / B4|
|---|---:|---:|---:|---:|---:|
{st}

|组别|准备标签 (s)|生成候选 (s)|构造含联合重布线 (s)|构造阻塞移除|联合尝试|联合提交|联合回滚|
|---|---:|---:|---:|---:|---:|---:|---:|
{join(dp)}

B3 和 B4 最终分别有 367 和 396 条通道采用特殊候选。两组在搜索中都曾装入 7 次同步升降转弯，终点分别保留 3 条和 0 条。B4 的覆盖率上升不能直接归因于这种转弯。\n\nDP 调用与候选评估逐条对应。各组实际调用次数不同，构造耗时包含未全通时的联合事务。总时限还包含读入、加载和收尾，独立验证另计。各组都触及总时限，没有成功求解的耗时样本，不能据此判断哪组实现全通更快。B3 两次到达 44,054 次 DP 调用时状态相同，分别耗时 109.923 和 170.070 秒，说明相同种子在墙钟时限下可能完成不同的搜索量。

## 公平性和异常记录

- 四组串行，使用同一台 i9-13900HX、同一单线程内核、同一连接表、同一 20 层物理条件、同一验收程序。主程序对每组启动新进程，禁止恢复已有布局。基础候选的逐条散列相同，同一几何设置下的完整候选库散列也相同。检查没有发现隐含的预布、紧凑斜切或损耗项。fairness.json 中 {fair_n} 项组内核对与 4 项配对核对均通过。
- 旧入口在全通后才调用多线路联合事务，未全通时，冲突处理依靠移除及排队补回。旧版 B1、B2 中联合尝试都为 0，已完整隔离至 11_PreCorrection。修正后统一在未全通的每一轮构造结束时也调用同一联合重布线函数。重新冻结版本，B1、B2 从头重跑，B3、B4 使用修正后的同一程序。没有按布通数择优。
{err}
- 中断尝试单列在 12_Timeout_Attempt1 中，既不续算也不计入表内求解时长。每组均采用相同的冻结设置，取首次成功写出终点记录的那次运行。保留的 {len(sets)} 份中间调度已独立还原核验，见 08_Validation/Saved_Pack。每份 pack.moves 只代表该进程最后一次写入的构造检查点。旧版两份终点验收在 11_PreCorrection/08_Validation。
- 终点计时包含最后写盘。B4 的求解记录为 299.9453505 秒，等待进程退出后的读数为 300.0032296 秒。原先将进程退出也算入的检查对 B4 为假。对账时分开列出两个时刻，保留原检查结果。其间没有新增 DP 调用。详见 09_Origin_Data/Timing_Audit.csv 与 10_Reports/timing_audit。\n- 物理输入及冻结设置见 01_Inputs、03_Configurations。连接表 SHA-256 为 {RAW_SHA}。正式配置 SHA-256 为 {frozen}。原代码散列、仓库版本及参考文档见 provenance.json。模块实现、终止条件、重跑命令及数据字典见 README.md。
- 每组 final 目录包含逐通道几何、交点表和一致性检查。09_Origin_Data 中的 Fig5b.csv 将缺失的整板指标留空。Validation_Summary.csv 以 subset 标明局部几何指标。Convergence_History.csv 逐检查点列出时间、调用、移除及覆盖率，未出现的首次全通和全通后最优值保持空白。
"""

for path in [BASE/'中文实验总结.md',reports/'中文实验总结.md']:
    path.write_text(text,encoding='utf8')
print(text)

