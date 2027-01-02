# 本轮命令与审计入口

    python -B pkg/recount.py --out archive_check
    python -B stage.py
    python -B pkg/rerun_local.py --repos repos --out preflight --steps prepare
    python -B -u pkg/rerun_local.py --repos repos --out cold --steps cold
    python -B -u experiments/zero_crossing_1024/reproduce.py Znew --solve --full --zig build/zig.exe
    python -B verify_a.py g
    python -B verify_a.py z
    python -B -u pkg/rerun_local.py --repos repos --out radius_run --steps current v2
    python -B verify_a.py
    python -B archive_delta.py
    python -B report_a.py

首次启动见 first_attempt.ps1。历史临时路径缺少 Zig 库，保留 solve.err。项目中找到同一二进制，直接调用遇到 AccessDenied，保留 solve2.log、solve3.log 与 build/build.log。复制同散列编译器，设 ZIG_LIB_DIR 指向项目 tmp/oe_audit_1228/cc/ziglang/lib，ZIG_GLOBAL_CACHE_DIR 与 ZIG_LOCAL_CACHE_DIR 分别指向隔离目录 zig_cache 与 zig_local。成功轮次为 solve4.log。OPENBLAS_NUM_THREADS 与 OMP_NUM_THREADS 均为 1。WAVEGUIDE_ROUTER_ROOT 指向工作副本。复跑入口为 reproduce_all.py，按独立分支串行执行，本轮实测时任务 A 的冷启动与零交叉分支并行。

    zig c++ -O3 -std=c++17 -DNDEBUG weave.cpp -o weave.exe
    weave.exe paths.in first_zero.txt 760 23 .25 .23 0 .3 .26 .001 1.25
    weave.exe paths.in low_loss.txt 8 28 .25 .23 polish first_zero.txt 0
    weave.exe paths.in final.txt 9 12 .25 .23 polish low_loss.txt .005

原始阶段命令详见 pkg/rerun_local.py 和 experiments/zero_crossing_1024/reproduce.py。前两组驱动依次为 run_initial --stages ABCDEF --max-iters 3、run_validate、run_nonc4 screen --seed 11 --time-budget 60、run_nonc4 e3 --seed 11、run_nonc4 select。G4_ENABLE_MULTI_ARC=1。现版与两段版均只执行 V2_multi_radius_s1。运行配置保存在各分支目录。仓库从项目 work、根目录与本地指定提交读取。curve_metrics.py 来源为 OE_Paper/Revision_01/04_Supplementary/Geometry。
逐字节差异见 raw_file_fields.json 和各组 difference 文件。C4、E3 只有耗时和目录不同，V2 仅差 CRLF 与 LF 换行，Z8204 与本地原档完全相同。
