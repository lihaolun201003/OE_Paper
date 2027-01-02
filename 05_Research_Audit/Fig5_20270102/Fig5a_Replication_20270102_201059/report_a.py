from verify_a import *
M=read('Validation.json')
H=read('Z_stages.json')
D={k:read(f'difference_{k}.json') for k in rc.MAIN}
def fmt(k):
 tot=M[k]['totals']
 return f"| {k} | {tot[1]:,} | {tot[2]:,} | {tot[3]:,} | {tot[4]:.9f} | {D[k]['centerlines_at_1e_9']} |"
tab='\n'.join(fmt(k) for k in rc.MAIN)
assert all(v['levels_ok'] and v['both_agree'] for v in M.values())
assert all(M[k]['validated_hash'] for k in [*rc.MAIN,'V2_current'])
assert all(M[k]['native_pass'] for k in ['C4','E3','Z8204'])
assert all(M[k]['summary']['checks_passed']==11 and M[k]['summary']['violation_count']==0 for k in ['V2_current','V2','Z8204'])
assert M['Z8204']['continuous']['clearance_pass'] and M['E3']['e5_handoff_exact']
assert M['E3']['same_u_as_c4'] and M['E3']['u_count']==368
assert all(H[k]['schedule_match'] and H[k]['log_exact'] and H[k]['clearance']['clearance_pass'] for k in ['first_zero','low_loss','final'])
assert all(v['centerlines_at_1e_9']==1024 for v in D.values())
assert all(x['metrics_equal'] for x in read('Results/checks.json').values())
t=M['V2'];g=M['G4']['totals']
desc=f"""# Fig. 5(a) 四种代表性方案的本机复现

四组均布通 1,024 条连接并通过对应验收。下表来自本轮新几何的解析复算。末列为与历史归档逐段相符的通道数，坐标、半径及扫角容差为 10⁻⁹。

|方案|交叉事件|唯一路对|升降次数|长度 (m)|几何相符|
|---|---:|---:|---:|---:|---:|
{tab}

- **C4 与 E3 均从历史原输入重跑。** 1130 的 coldstart20 保留四重旋转对称和短 S。E3 沿用本轮 C4 的 368 条同边回返，其余 656 条解除旋转绑定，使用 family_pure 专层和族内退火，按 route_id 布线。种子 11 是历史选定的单次结果。E5 仅为同一布局交接。两组原生验证均无违规。运行时间及目录元数据会改变文件散列。
- **V2 从冻结 G4 起跑。** 现版把升降净距纳入平面候选筛选，直接复跑为 {M['V2_current']['totals'][1]:,} 次交叉。隔离副本恢复历史顺序，先以 90 / 16 / 1 的预算、候选池、轮数做 D56 搜索。平面候选 {M['V2_before_repair']['totals'][1]:,} 次，{t['repair']['violations_before']} 个主体段待修，不能作为合格板。随后原版 v2 修复器使用 80 / 14，最终 {t['totals'][1]:,} 次。现版和历史版均通过 R ≥ 15 mm 的 11 项验收，三维间距为采样检查。差分见 V2_protocol.diff。
- **Z8204 从同一 G4 独立搜索。** 以原始 weave.cpp 和 Zig 0.13.0 搜索 jitter5 投影的高度序列。迭代编号 462 首次零冲突，三阶段依次为 {H['first_zero']['totals'][3]:,}、{H['low_loss']['totals'][3]:,}、{H['final']['totals'][3]:,} 次升降。归档调度仅在各阶段求解后核对，三份输出与日志逐字节一致。终板与项目本地归档一致，原生和 11 项检查通过。三阶段连续异路间距均为零违规、零未决。历史优化包含损耗排序。
- **比较范围。** G4 复算为 {g[1]:,} 次交叉、{g[3]:,} 次升降，未重跑 E3 至 G4 的中间搜索。V2 和 Z8204 各自从 G4 分支。降幅分母为上一展示行的交叉数，仅用于比较代表方案。归档复算单列在 archive_check，pkg 中的旧回放未参与独立求解。

## 核查与复跑

同一连接表、2,048 个端口，板体 150 × 150 × 1 mm³。按坐标核实每板 20 个物理高度，−325 至 625 μm，步距 50 μm。按同高无序路对及交点去重，容差 0.0001 mm。重复穿越分别计数。两套解析程序逐通道、逐交点比对，详见 Validation.json 和 Z_stages.json。Results 保存明细，Geometry 保存本轮几何。sources_verified.json 记录 115 项固定版本文件，environment.json 记录运行环境，commands.md 记录命令与失败日志。

在本目录用 Python 3.10.11 执行 python -B reproduce_all.py --out C:\\Users\\lihao\\Fig5a_new，指定未使用的新目录。可用 --zig 指向带完整 lib 的 0.13.0 编译器。
"""
P('中文说明.md').write_text(desc,encoding='utf8')
print(tab)
with open('SHA256SUMS.txt','w',encoding='utf8') as f:
 for path in sorted(P('.').rglob('*')):
  if not path.is_file() or path.name=='SHA256SUMS.txt' or path.parts[0] in ['zig_cache','zig_local']:continue
  print(sha(path),path.as_posix(),file=f)

