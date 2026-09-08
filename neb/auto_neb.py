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


def wait_slurm_jobs(job_ids, log, interval=20):
    remaining = list(job_ids)
    while remaining:
        time.sleep(interval)
        active = []
        for jid in remaining:
            sq = subprocess.run(["squeue", "-j", str(jid)], capture_output=True, text=True)
            if str(jid) in sq.stdout:
                active.append(jid)
            else:
                log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [√] 作业 Job ID {jid} 已执行完毕。\n")
                log.flush()
        remaining = active


def _daemon_neb_supervision_loop(root_dir, is_jid, fs_jid, log_file):
    """后台独立守护进程：监听 IS/FS -> 自动触发 NEB2 -> 提交 path -> 轮询 -> 导出报告与 POSCAR_traj"""
    with open(log_file, "a", encoding="utf-8") as log:
        log.write(f"\n{'=' * 80}\n")
        log.write(f"⏱️  [VASPFLOW NEB 守护监听已激活] PID: {os.getpid()}\n")
        log.write(f"    阶段 1: 正在监听 IS (Job {is_jid}) 与 FS (Job {fs_jid}) 的基态弛豫...\n")
        log.write(f"{'=' * 80}\n")
        log.flush()

        # 1. 等待 IS 与 FS 收敛
        wait_slurm_jobs([is_jid, fs_jid], log, interval=20)
        log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [√] 两端端点 IS 与 FS 均已计算收敛！\n")
        log.flush()

        # 2. 原地无缝自动执行 NEB2 路径插值
        log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 阶段 2: 正在自动提取两端 CONTCAR 进行 IDPP 路径插值...\n")
        log.flush()

        orig_cwd = Path.cwd()
        try:
            os.chdir(root_dir)
            # 使用 auto_mode 自动使用收敛的 CONTCAR 完成 7 个副本的 IDPP 插值
            run_neb2_workflow(auto_mode=True, n_replicas=7, interp_method='idpp', spring_val=-5.0)
            log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [√] path 目录与各中间插值镜像部署就绪！\n")
        except Exception as e:
            log.write(f"[-] NEB2 自动插值异常中断: {e}\n")
            log.flush()
            return
        finally:
            os.chdir(orig_cwd)

        path_dir = root_dir / "path"
        slurm_script = path_dir / "vasp_slurm.sh"
        if not slurm_script.exists():
            log.write("[-] 错误: path/ 下未找到 vasp_slurm.sh，无法自动提交 NEB 寻径计算。\n")
            log.flush()
            return

        # 3. 提交 NEB 寻径任务
        log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 阶段 3: 正在自动向集群提交 path/ NEB 寻径任务...\n")
        res = subprocess.run(["sbatch", "vasp_slurm.sh"], cwd=path_dir, capture_output=True, text=True)
        path_jid = parse_job_id(res.stdout)
        if not path_jid:
            log.write(f"[-] 提交 NEB 任务失败: {res.stderr}\n")
            log.flush()
            return

        log.write(f"    [+] path NEB 作业提交成功: Job ID {path_jid}，进入静默轮询...\n")
        log.flush()

        # 4. 等待 path 任务完结
        wait_slurm_jobs([path_jid], log, interval=30)
        log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [√] NEB 反应路径寻径计算全部完结！\n")
        log.flush()

        # 5. 自动生成同级 NEB 收敛结构报告大表 (NEB_REPORT.txt)
        log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 阶段 4: 正在抓取多节点离散输出，导出同级 NEB_REPORT.txt ...\n")
        report_path = root_dir / "NEB_REPORT.txt"

        old_stdout = sys.stdout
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

        # 6. 调用 neb_traj 熔炼 3D 轨迹结构，并移动到 IS/FS 同级根目录
        log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 阶段 5: 正在熔炼 3D 优化轨迹，移动 POSCAR_traj ...\n")
        try:
            os.chdir(path_dir)
            conv.run_neb_traj_workflow()
            os.chdir(orig_cwd)

            src_traj = path_dir / "POSCAR_traj"
            dest_traj = root_dir / "POSCAR_traj"
            if src_traj.exists():
                shutil.move(src_traj, dest_traj)
                log.write(f"    [+] 轨迹文件已成功移动至根目录: {dest_traj.resolve()}\n")
        except Exception as e:
            log.write(f"    [-] 轨迹结构熔炼移动失败: {e}\n")
        finally:
            os.chdir(orig_cwd)
        log.flush()

        log.write(f"\n{'=' * 80}\n")
        log.write("🎉 [VASPFLOW] 全套 NEB 自动化寻径与归档流水线圆满完成！守护进程正常退出。\n")
        log.write(f"{'=' * 80}\n")
        log.flush()


def run_auto_neb_workflow(args=None):
    """🚀 VASPFLOW NEB 全流程一键串联 (NEB1 -> NEB2 -> 后台自动提交与报告归档)"""
    root_dir = Path(".").resolve()
    log_file = root_dir / "neb_daemon.log"

    print("\n" + "=" * 90)
    print(" 🧭 VASPFLOW NEB 全自动一键工作流 (NEB1 -> NEB2 -> 后台监督报告归档)")
    print("=" * 90)

    # 1. 前台交互式执行 NEB1
    print("\n[Step 1/2] 正在构建缺陷初态 (IS) 与末态 (FS)...")
    run_neb1_workflow(args)

    is_dir = root_dir / "IS"
    fs_dir = root_dir / "FS"
    if not is_dir.exists() or not fs_dir.exists():
        print("[-] 错误: NEB1 执行未生成 IS 或 FS 目录，流水线终止。")
        return

    # 自动提交 IS 与 FS 的弛豫作业
    is_jid, fs_jid = None, None
    if (is_dir / "vasp_slurm.sh").exists():
        print("  🚀 正在提交 IS 基态弛豫作业...")
        res = subprocess.run(["sbatch", "vasp_slurm.sh"], cwd=is_dir, capture_output=True, text=True)
        is_jid = parse_job_id(res.stdout)
        print(f"      [+] IS 任务提交成功: Job ID {is_jid}")

    if (fs_dir / "vasp_slurm.sh").exists():
        print("  🚀 正在提交 FS 基态弛豫作业...")
        res = subprocess.run(["sbatch", "vasp_slurm.sh"], cwd=fs_dir, capture_output=True, text=True)
        fs_jid = parse_job_id(res.stdout)
        print(f"      [+] FS 任务提交成功: Job ID {fs_jid}")

    if not is_jid or not fs_jid:
        print("[-] 提示: 未能成功提交或捕获 IS/FS 的 Job ID，跳过自动守护。请手动管理。")
        return

    # 写入初始日志
    with open(log_file, "w", encoding="utf-8") as log:
        log.write(f"=== NEB 自动监督流水线初始化 ({time.strftime('%Y-%m-%d %H:%M:%S')}) ===\n")
        log.write(f"IS 任务 Job ID: {is_jid}\n")
        log.write(f"FS 任务 Job ID: {fs_jid}\n")

    print("\n" + "-" * 90)
    print("  🚀 初末态任务已派发！守护进程将自动执行：")
    print("      1. 等待 IS 和 FS 收敛完毕；")
    print("      2. 自动提取两者 CONTCAR 执行 NEB2 (IDPP 插值) 并派发 path 寻径计算；")
    print("      3. 计算完结后，自动在同级生成完整收敛大表 【NEB_REPORT.txt】 及 【POSCAR_traj】。")
    print(f"  📄 实时守护日志已记录在: ./{log_file.name}")
    print("  💡 终端控制权即将释放，您可以自由进行其他工作。")
    print("-" * 90)

    # 2. 双重 fork 脱离终端，在后台静默循环完成全套操作
    try:
        pid = os.fork()
        if pid > 0:
            print(f"[√] 后台守护进程注入成功 (Daemon PID: {pid})！退出当前前台会话。\n")
            return
    except OSError as e:
        print(f"[-] Fork 守护进程失败，回退至前台执行: {e}")
        _daemon_neb_supervision_loop(root_dir, is_jid, fs_jid, log_file)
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

    _daemon_neb_supervision_loop(root_dir, is_jid, fs_jid, log_file)
    sys.exit(0)