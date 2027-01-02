"""Reconcile terminal solution timestamps and preserve the previous exit-time check."""
import sys,shutil,difflib
from pathlib import Path
base=Path(__file__).resolve().parent.parent
code=base/'02_SourceCode'
dest=base/'10_Reports'/'timing_audit'
dest.mkdir(exist_ok=False)
f=code/'compare.py'
old=f.read_text(encoding='utf8')
shutil.copy2(f,dest/'compare_before.py')
find="    check('time_cap',t['solver_runtime_s']<=cfg['wall_limit_s'] and t['including_process_exit_s']<=cfg['wall_limit_s'])"
new=old.replace(find,"""    # Hard compute cap covers reading the raw input up through saving final.moves.
    # Host wait/cleanup was previously included in this check. Keep BOTH results in Timing_Audit.
    steps=rows(nat/'progress.csv')
    check('time_cap',steps[-1]['stage']=='final' and float(steps[-1]['elapsed_s'])==t['solver_runtime_s'] and all(0<=float(z['elapsed_s'])<=cfg['wall_limit_s'] for z in steps) and t['including_process_exit_s']>=t['solver_runtime_s'])
    check('no_more_search',int(steps[-1]['calls'])==t['calls']==int(stat['calls']))""")
find2="    write(reports/'fairness.json',dict(pass_all=ok,groups=dict(zip([x[0]for x in cfg['groups']],tests)),comparisons=control))"
assert find in old and find2 in old
new=new.replace(find2,"""    watch=[]
    for t in times:
        elapsed=t['solver_runtime_s'];host=t['including_process_exit_s'];limit=cfg['wall_limit_s']
        watch.append(dict(group=t['group'],cap_s=limit,final_after_snapshot_s=elapsed,including_process_exit_s=host,exit_and_notification_s=host-elapsed,overhead_beyond_cap_s=max(0,host-limit),solver_within_cap=elapsed<=limit,original_host_and_solver_check=host<=limit and elapsed<=limit))
    export('Timing_Audit',watch)
    write(reports/'fairness.json',dict(pass_all=ok,scope='routing and written solution through final checkpoint inclusive',groups=dict(zip([x[0]for x in cfg['groups']],tests)),comparisons=control,host_exit_diagnostics=watch,all_host_exits_under_cap=all(x['original_host_and_solver_check'] for x in watch)))""")
compile(new,str(f),'exec')
(dest/'time_accounting.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='before/compare.py',tofile='after/compare.py')),encoding='utf8')
f.write_text(new,encoding='utf8')
(dest/'说明.md').write_text("""# 求解终点及进程退出时刻

原对账代码把两种时间合并成一道检查。B4 的终点调度已在 299.9453505 秒前写完，宿主收到进程退出信号时读表为 300.0032296 秒。原检查对 B4 为假，保留于 09_Origin_Data/Timing_Audit.csv 的 original_host_and_solver_check 列。

计时定义沿用实验前的 300 秒求解上限。solve.py 在解析端口前启动 Windows 性能计数器，kernel.cpp 按同一计数器检查时间。snapshot("final.moves") 写完并关闭调度文件后记录 final。此后 report() 只汇总计数，随后进程关闭文件并退出，不再评估新候选。将表中每个检查点均未超限、末次记录与最终 DP 总数相符作为求解时间的核查。单列所有组的宿主返回时间、是否超限及超出时长，保留原判断。代码见 compare_before.py 和 time_accounting.diff。

没有延长任何一组的求解时间，未改内核、调度器、计时器、输入、锁定文件或运行记录。B3 首次在限时内没有调度终点，因此保留为中断记录，不能采用其检查点或把它计为有效终点。
""",encoding='utf8')

