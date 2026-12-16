from roots import *
import io, math
def emit(path,headers,table):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        wr=csv.writer(f,lineterminator='\n')
        wr.writerow(headers)
        for a in table:
            assert len(a)==len(headers),(a,len(headers))
            wr.writerow(a)
columns='试验组 记录序号 种子 目标连接数 曲线占用 分组或先验 验收结论 整板全通 已接通 缺失通道 已布违规 同层交点 零次升降 两次升降 其他次数 总升降 耗时_s 同口径基模均损_dB 证据与备注'.split()
hist=[]
for nm,n in [('端口起布主实验',5),('端口起布对照',5),('独立先导',1)]:
    for i in range(n):
        hist.append([nm,i+1,'待核',1024,'待核','待核','缺少可绑定的记录',*['NA']*11,'占位号不代表种子。组内成功数与完成率尚不能估计'])
runs=rows(S/'Data/construction_runs.csv')
routes=rows(S/'Data/construction_routes.csv.gz')
for count,r in enumerate(runs):
    initial=count==0
    missing=[k['route_id']for k in routes if k['case']==r['case'] and k['valid_geometry']=='0']
    key=r['seed']
    hist.append(['给定分组初始构造' if initial else '冻结返回线后重新分层',1 if initial else count,
                 '0 后 1，同一次修复' if initial else key,1024,'无预铺三维曲线' if initial else '368 条冻结曲线',
                 '368 路分组及高度，656 路按旋转组' if initial else '沿用返回线，解除其余旋转共层',
                 '全通且通过' if not missing else '仅已布曲线通过','否' if missing else '是',r['routed'],'、'.join(missing)or'无',
                 r['violations_on_routed'],r['crossings_on_routed'],r['direct'],r['two'],0,r['lifts_on_routed'],
                 r['run_s'],'NA','B01、I14、I15、RC0，含两次布置，不含独立验收' if initial else f'T0{count+2}、R{key}B、R{key}F、RC{key}，仅已布路径统计'])
emit(Q/'逐种子待核表.csv',columns,hist)
out=[]
for w in rows(W/'scan_matches.csv'):
    if w['criterion']!='value':continue
    f=w['item']
    state='相邻升降的间隔个数，两方案合并，排除'
    value=2040
    if f.endswith('.log'):
        state='既有路径优化的中间迭代'
        if f.endswith('s3/run.log'):value=1995
        if '.zip!' in f or f.startswith('SP3D_EX/'):state+='，重复归档'
    out.append([f,value,state])
emit(Q/'Dossier/数字检索命中分类.csv',['证据路径','首次匹配数字','判定'],out)
p=Q/'Dossier/摘要筛查统计.csv'
counts=Counter()
for w in rows(W/'scan_runs.csv'):
    b='SP3D_EX'if w['item'].startswith('SP3D_EX/')else'项目'
    counts[b,int(w['H'])]+=1
emit(p,['范围','整数字段取值','匹配记录数'],[[b,k,v]for (b,k),v in sorted(counts.items())])
print('Counts',len(hist),len(out),sum(counts.values()))

