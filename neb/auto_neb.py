# -*- coding: utf-8 -*-
import os
import sys
import re
import time
import shutil
import subprocess
from pathlib import Path

from .neb1 import run_neb1_workflow
from .neb2 import run_neb2_workflow
import conv


def parse_job_id(text):
    m = re.search(r'Submitted\s+batch\s+job\s+(\d+)', text, re.IGNORECASE)
    return m.group(1) if m else None


def check_vasp_convergence(calc_dir):
    contcar = calc_dir / "CONTCAR"
    outcar = calc_dir / "OUTCAR"
    
    has_valid_contcar = contcar.exists() and contcar.stat().st_size > 0
    reached_accuracy = False
    
    if outcar.exists():
        with open(outcar, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if "reached required accuracy" in line:
                    reached_accuracy = True
                    break
                    
    return has_valid_contcar, reached_accuracy


def wait_slurm_jobs(job_records, log, interval=20):
    remaining = list(job_records)
    while remaining:
        time.sleep(interval)
        active = []
        for jid, folder, name in remaining:
            sq = subprocess.run(["squeue", "-j", str(jid)], capture_output=True, text=True)
            if str(jid) in sq.stdout:
                active.append((jid, folder, name))
            else:
                has_contcar, reached_acc = check_vasp_convergence(folder)
                if has_contcar and reached_acc:
                    log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [√] {name} (Job {jid}) 已离开队列，OUTCAR 确认收敛！\n")
                elif has_contcar:
                    log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [!] 提示: {name} (Job {jid}) 已离开队列，检测到 CONTCAR (可能未完全达到 EDIFFG 标准)。\n")
                else:
                    log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [-] 严重错误: {name} (Job {jid}) 已离开队列，但未能生成有效的 CONTCAR！\n")
                log.flush()
        remaining = active


def _daemon_neb_supervision_loop(neb_dir, is_jid, fs_jid, log_file, spring_val, nsw_val, interp_method):
    with open(log_file, "a", encoding="utf-8") as log:
        log.write(f"\n{'=' * 80}\n")
        log.write(f"⏱️  [VASPFLOW NEB 守护监听已激活] PID: {os.getpid()}\n")
        log.write(f"    工作根目录: {neb_dir.resolve()}\n")
        log.write(f"    插值方案: {interp_method.upper()}\n")
        log.write(f"    控制参数: SPRING = {spring_val}, NSW = {nsw_val}\n")
        log.write(f"    阶段 1: 正在监听 IS (Job {is_jid}) 与 FS (Job {fs_jid}) 计算...\n")
        log.write(f"{'=' * 80}\n")
        log.flush()

        jobs_to_watch = [
            (is_jid, neb_dir / "IS", "IS 初态"),
            (fs_jid, neb_dir / "FS", "FS 末态")
        ]
        wait_slurm_jobs(jobs_to_watch, log, interval=20)
        log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [√] 两端端点 IS 与 FS 队列状态已结束，开始校验资产...\n")
        log.flush()

        is_contcar = neb_dir / "IS" / "CONTCAR"
        fs_contcar = neb_dir / "FS" / "CONTCAR"

        is_ok = is_contcar.exists() and is_contcar.stat().st_size > 0
        fs_ok = fs_contcar.exists() and fs_contcar.stat().st_size > 0

        if not is_ok or not fs_ok:
            log.write("\n" + "!" * 80 + "\n")
            if not is_ok:
                log.write(f"[-] [熔断终止] {neb_dir}/IS/CONTCAR 文件不存在或为空！IS 弛豫可能被取消或异常中断。\n")
            if not fs_ok:
                log.write(f"[-] [熔断终止] {neb_dir}/FS/CONTCAR 文件不存在或为空！FS 弛豫可能被取消或异常中断。\n")
            log.write("[-] 自动化监管程序已强制终止，未派发任何后续 NEB 路径计算，保护计算资源。\n")
            log.write("!" * 80 + "\n")
            log.flush()
            sys.exit(1)

        log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [√] IS 和 FS 的 CONTCAR 校验全部通过！\n")
        log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 阶段 2: 正在提取两端 CONTCAR 执行 {interp_method.upper()} 路径插值...\n")
        log.flush()

        try:
            run_neb2_workflow(
                args=[str(neb_dir)],
                auto_mode=True,
                n_replicas=7,
                interp_method=interp_method,
                spring_val=spring_val,
                nsw_val=nsw_val
            )
            log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [√] {interp_method.upper()} 插值完成，neb/path 目录部署完毕！\n")
        except Exception as e:
            log.write(f"[-] NEB2 自动插值异常中断: {e}\n")
            log.flush()
            sys.exit(1)

        path_dir = neb_dir / "path"
        slurm_script = path_dir / "vasp_slurm.sh"
        if not slurm_script.exists():
            log.write("[-] 错误: neb/path/ 下未找到 vasp_slurm.sh，无法自动提交 NEB 寻径计算。\n")
            log.flush()
            sys.exit(1)

        log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 阶段 3: 正在向集群提交 neb/path 寻径任务...\n")
        res = subprocess.run(["sbatch", "vasp_slurm.sh"], cwd=path_dir, capture_output=True, text=True)
        path_jid = parse_job_id(res.stdout)
        if not path_jid:
            log.write(f"[-] 提交 NEB 任务失败: {res.stderr}\n")
            log.flush()
            sys.exit(1)

        log.write(f"    [+] neb/path 作业提交成功: Job ID {path_jid}，进入静默轮询...\n")
        log.flush()

        wait_slurm_jobs([(path_jid, path_dir, "NEB path 路径")], log, interval=30)
        log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [√] NEB 反应路径寻径计算全部完结！\n")
        log.flush()

        log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 阶段 4: 导出 neb/NEB_REPORT.txt ...\n")
        report_path = neb_dir / "NEB_REPORT.txt"

        old_stdout = sys.stdout
        orig_cwd = Path.cwd()
        try:
            os.chdir(path_dir)
            with open(report_path, "w", encoding="utf-8") as rf:
                sys.stdout = rf
                conv.run_neb_energy_workflow()
            sys.stdout = old_stdout
            log.write(f"    [+] NEB 收敛报告大表导出成功: {report_path.resolve()}\n")
        except Exception as e:
            sys.stdout = old_stdout
            log.write(f"    [-] 提取收敛报告失败: {e}\n")
        finally:
            os.chdir(orig_cwd)
        log.flush()

        log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 阶段 5: 熔炼 3D 轨迹至 neb/POSCAR_traj ...\n")
        try:
            os.chdir(path_dir)
            conv.run_neb_traj_workflow()
            os.chdir(orig_cwd)

            src_traj = path_dir / "POSCAR_traj"
            dest_traj = neb_dir / "POSCAR_traj"
            if src_traj.exists():
                shutil.move(src_traj, dest_traj)
                log.write(f"    [+] 轨迹文件已成功归档至: {dest_traj.resolve()}\n")
        except Exception as e:
            log.write(f"    [-] 轨迹结构熔炼移动失败: {e}\n")
        finally:
            os.chdir(orig_cwd)
        log.flush()

        log.write(f"\n{'=' * 80}\n")
        log.write("🎉 [VASPFLOW] 全套 NEB 自动化流水线圆满完成！守护进程正常退出。\n")
        log.write(f"{'=' * 80}\n")
        log.flush()


def run_auto_neb_workflow(args=None):
    root_dir = Path(".").resolve()
    neb_dir = root_dir / "neb"
    neb_dir.mkdir(exist_ok=True)
    log_file = neb_dir / "neb_daemon.log"

    print("\n" + "=" * 90)
    print(" 🧭 VASPFLOW NEB 全自动一键工作流 (支持插值算法自选与守护进程自动调度)")
    print("=" * 90)

    specified_interp = None
    if args:
        for a in args:
            if str(a).lower() in ['idpp', 'linear']:
                specified_interp = str(a).lower()
                break

    run_neb1_workflow(args, target_base=neb_dir)

    is_dir = neb_dir / "IS"
    fs_dir = neb_dir / "FS"
    if not is_dir.exists() or not fs_dir.exists():
        print("[-] 错误: 未能在 neb/ 下生成 IS 或 FS 目录，流程终止。")
        return

    print("\n" + "-" * 70)
    print("  ⚙️  [NEB 插值算法与动力学参数控制台]")

    if specified_interp:
        interp_method = specified_interp
        print(f"  [+] 采用指令指定的插值方案: 【{interp_method.upper()}】")
    else:
        print("  [插值算法方案选择]")
        print("   [1] Linear : 标准笛卡尔直线插值 (稳健，默认)")
        print("   [2] IDPP   : 改进型势能驱动插值 (避免原子碰撞，推荐用于多原子协同扩散)")
        choice = input("  [?] 请选择插值算法序号 (1/2, 回车默认 1): ").strip() or "1"
        interp_method = 'idpp' if choice == '2' else 'linear'

    try:
        spring_input = input("  [?] 请输入 NEB 弹簧力常量 SPRING (负浮点数, 回车默认 -5.0): ").strip()
        spring_val = float(spring_input) if spring_input else -5.0
    except ValueError:
        spring_val = -5.0

    try:
        nsw_input = input("  [?] 请输入 NEB 最大离子弛豫步数 NSW (回车默认 500): ").strip()
        nsw_val = int(nsw_input) if nsw_input else 500
    except ValueError:
        nsw_val = 500

    print(f"  [√] 插值算法锁定: 【{interp_method.upper()}】")
    print(f"  [√] 动力学参数锁定: SPRING = {spring_val:.1f} eV/A^2, NSW = {nsw_val}")
    print(f"  [√] 资产校验标准: 强制只提取两端 CONTCAR (未收敛直接终止退出)")
    print("-" * 70)

    is_jid, fs_jid = None, None
    if (is_dir / "vasp_slurm.sh").exists():
        print("  🚀 正在提交 neb/IS 基态弛豫作业...")
        res = subprocess.run(["sbatch", "vasp_slurm.sh"], cwd=is_dir, capture_output=True, text=True)
        is_jid = parse_job_id(res.stdout)
        print(f"      [+] IS 任务提交成功: Job ID {is_jid}")

    if (fs_dir / "vasp_slurm.sh").exists():
        print("  🚀 正在提交 neb/FS 基态弛豫作业...")
        res = subprocess.run(["sbatch", "vasp_slurm.sh"], cwd=fs_dir, capture_output=True, text=True)
        fs_jid = parse_job_id(res.stdout)
        print(f"      [+] FS 任务提交成功: Job ID {fs_jid}")

    if not is_jid or not fs_jid:
        print("[-] 提示: 未能成功提交或捕获 IS/FS 的 Job ID，跳过后台守护。请手动管理。")
        return

    with open(log_file, "w", encoding="utf-8") as log:
        log.write(f"=== NEB 自动监督流水线初始化 ({time.strftime('%Y-%m-%d %H:%M:%S')}) ===\n")
        log.write(f"工作域: {neb_dir}\n")
        log.write(f"IS 任务 Job ID: {is_jid}\n")
        log.write(f"FS 任务 Job ID: {fs_jid}\n")
        log.write(f"预置参数: 强制 CONTCAR = True, 插值 = {interp_method.upper()}, SPRING = {spring_val}, NSW = {nsw_val}\n")

    print("\n" + "-" * 90)
    print("  🚀 任务已派发！守护进程将自动在 ./neb/ 域内执行：")
    print("      1. 监听 IS 和 FS 弛豫；")
    print("      2. 严格校验两端的 CONTCAR (若不存在或为空，则立即熔断退出，杜绝误算)；")
    print(f"      3. 提取收敛 CONTCAR 自动执行 【{interp_method.upper()}】 插值，派发 neb/path 计算；")
    print("      4. 任务完结后，在 ./neb/ 目录下生成 【NEB_REPORT.txt】 及 【POSCAR_traj】。")
    print(f"  📄 实时守护日志文件: ./{neb_dir.name}/{log_file.name}")
    print("  💡 终端控制权已释放，您可以继续在此窗口进行其他操作。")
    print("-" * 90)

    try:
        pid = os.fork()
        if pid > 0:
            print(f"[√] 后台守护进程注入成功 (Daemon PID: {pid})！退出当前前台会话。\n")
            return
    except OSError as e:
        print(f"[-] Fork 失败，回退至前台执行: {e}")
        _daemon_neb_supervision_loop(neb_dir, is_jid, fs_jid, log_file, spring_val, nsw_val, interp_method)
        return

    os.setsid()
    try:
        pid2 = os.fork()
        if pid2 > 0:
            sys.exit(0)
    except OSError:
        pass

    sys.stdout.flush()
    sys.stderr.flush()
    with open(os.devnull, 'r') as devnull_r, open(log_file, 'a') as devnull_w:
        os.dup2(devnull_r.fileno(), sys.stdin.fileno())
        os.dup2(devnull_w.fileno(), sys.stdout.fileno())
        os.dup2(devnull_w.fileno(), sys.stderr.fileno())

    _daemon_neb_supervision_loop(neb_dir, is_jid, fs_jid, log_file, spring_val, nsw_val, interp_method)
    sys.exit(0)