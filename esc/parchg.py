# -*- coding: utf-8 -*-
import os
import sys
import re
import time
import shutil
import subprocess
from pathlib import Path
from core import get_fft_grid_from_outcar, smart_modify_incar

def get_inherited_algo():
    """继承当前工作目录下 INCAR 中的 ALGO 设置"""
    algo_val = "Normal"
    incar_path = Path("INCAR")
    if incar_path.exists():
        try:
            with open(incar_path, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    line_clean = line.split('#')[0].split('!')[0].strip()
                    if '=' in line_clean:
                        k, v = map(str.strip, line_clean.split('=', 1))
                        if k.upper() == 'ALGO':
                            algo_val = v
                            break
        except Exception:
            pass
    return algo_val

def parse_parchg_bands(st, bt):
    """解析 EIGENVAL 文件，计算并提取目标轨道（VBM/CBM）的积分能量上下界"""
    if not Path("EIGENVAL").exists():
        return None
    with open("EIGENVAL", 'r') as f:
        lines = f.readlines()
    nb = int(lines[5].split()[2])
    ab = []
    for i in range(nb):
        d = lines[8 + i].split()
        ab.append({'e': float(d[1]), 'o': float(d[3]), 's': 'u'})
        if len(d) > 4:
            ab.append({'e': float(d[2]), 'o': float(d[4]), 's': 'd'})
    ab.sort(key=lambda x: x['e'])
    fl = [b for b in ab if st == 't' or b['s'] == st]
    t = None
    if bt == 'vbm':
        for b in reversed(fl):
            if b['o'] > 0.5:
                t = b
                break
    elif bt == 'cbm':
        for b in fl:
            if b['o'] <= 0.5:
                t = b
                break
    if not t:
        return None
    te, idx = t['e'], ab.index(t)
    le = ab[idx - 1]['e'] if idx > 0 else te - 0.1
    ue = ab[idx + 1]['e'] if idx < len(ab) - 1 else te + 0.1
    return {'bounds': ((te + le) / 2, (te + ue) / 2)}

def safe_fast_pack_parchg(master_dir, collected_files, log=None):
    """多核并行 (pigz) 或标准 tar 归档所有生成的 PARCHG 数据文件"""
    tar_path = master_dir / "PARCHG_all_orbitals.tar.gz"
    filenames = [cf.name for cf in collected_files]
    total_size_mb = sum(cf.stat().st_size for cf in collected_files) / (1024 * 1024)
    msg = f"[*] 待归档数据总体积: {total_size_mb:.2f} MB\n"
    if log:
        log.write(msg)
        log.flush()
    else:
        print(f"  {msg.strip()}")

    has_pigz = shutil.which("pigz") is not None
    try:
        if has_pigz:
            msg = "[*] 检测到系统级并行压缩引擎 [pigz]，正在启动全速多核压缩...\n"
            if log:
                log.write(msg)
                log.flush()
            else:
                print(f"  {msg.strip()}")
            tar_cmd = ["tar", "-I", "pigz", "-cf", str(tar_path.name)] + filenames
        else:
            msg = "[*] 正在调用系统优化级原生 tar 管道进行压缩...\n"
            if log:
                log.write(msg)
                log.flush()
            else:
                print(f"  {msg.strip()}")
            tar_cmd = ["tar", "-czf", str(tar_path.name)] + filenames

        res = subprocess.run(tar_cmd, cwd=master_dir, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"系统 tar 命令执行失败: {res.stderr.strip()}")

        msg = f"[√] 压缩归档圆满完成: {tar_path.name}\n"
        if log:
            log.write(msg)
            log.flush()
        else:
            print(f"  {msg.strip()}")
        return True
    except Exception as e:
        msg = f"[-] 提示: 调用系统压缩工具异常 ({e})，自动降级为非压缩纯归档模式...\n"
        if log:
            log.write(msg)
            log.flush()
        else:
            print(f"  {msg.strip()}")
        plain_tar = master_dir / "PARCHG_all_orbitals.tar"
        fallback_cmd = ["tar", "-cf", str(plain_tar.name)] + filenames
        subprocess.run(fallback_cmd, cwd=master_dir, check=True)
        msg = f"[√] 快速纯归档打包完成: {plain_tar.name}\n"
        if log:
            log.write(msg)
            log.flush()
        else:
            print(f"  {msg.strip()}")
        return True

def _daemon_parchg_listener(master_dir, targets, job_records, log_file_path):
    """后台静默守护进程：轮询监听 Slurm 队列并在全部完成后收集打包"""
    with open(log_file_path, "a", encoding="utf-8") as log:
        log.write(f"\n{'='*75}\n")
        log.write(f"⏱️  [PARCHG 后台守护进程已就绪] PID: {os.getpid()}\n")
        log.write(f"    监听目标任务清单: {', '.join([f'{name} (Job {jid})' for name, _, jid in job_records])}\n")
        log.write(f"{'='*75}\n")
        log.flush()

        while job_records:
            time.sleep(15)
            active_jobs = []
            for sub_name, tp, jid in job_records:
                sq = subprocess.run(["squeue", "-j", str(jid)], capture_output=True, text=True)
                if str(jid) in sq.stdout:
                    active_jobs.append((sub_name, tp, jid))
                else:
                    log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [√] 轨道任务 [{sub_name}] (Job ID: {jid}) 已离开队列！\n")
                    log.flush()
            job_records = active_jobs

        log.write(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] [*] 所有 6 个轨道计算已全部完成！开始收集资产...\n")
        log.flush()

        collected_files = []
        for spin_t, band_t in targets:
            sub_name = f"{spin_t}_{band_t}"
            tp = master_dir / sub_name
            parchg_src = tp / "PARCHG"

            if parchg_src.exists() and parchg_src.stat().st_size > 0:
                target_renamed = master_dir / f"PARCHG_{sub_name}"
                shutil.copy2(parchg_src, target_renamed)
                collected_files.append(target_renamed)
                log.write(f"    [+] 提取成功: parchg/PARCHG_{sub_name}\n")
            else:
                log.write(f"    [-] 警告: {sub_name}/PARCHG 不存在或为空！\n")
            log.flush()

        if collected_files:
            safe_fast_pack_parchg(master_dir, collected_files, log=log)
            for cf in collected_files:
                try:
                    cf.unlink()
                except Exception:
                    pass
            log.write(f"[√] 中间过渡文件已清除，各子目录原版 PARCHG 完好保留。\n")

        log.write(f"\n{'='*75}\n")
        log.write(f"🎉 批量 PARCHG 全流程全部完结！守护进程正常退出。\n")
        log.write(f"{'='*75}\n")
        log.flush()

def run_batch_parchg_workflow():
    """并发提交 6 个关键前线轨道 (t/u/d x vbm/cbm) 并注入后台守护监听"""
    print("\n" + "=" * 90)
    print(" 🧭 VASPFLOW PARCHG 批量全自动多轨道流水线 (t/u/d x vbm/cbm)")
    print("=" * 90)

    base_dir = Path(".")
    master_dir = base_dir / "parchg"
    master_dir.mkdir(exist_ok=True)
    log_file_path = base_dir / "parchg_daemon.log"

    targets = [
        ('t', 'vbm'), ('t', 'cbm'),
        ('u', 'vbm'), ('u', 'cbm'),
        ('d', 'vbm'), ('d', 'cbm')
    ]
    job_records = []

    for spin_t, band_t in targets:
        sub_name = f"{spin_t}_{band_t}"
        tp = master_dir / sub_name
        tp.mkdir(exist_ok=True)

        ex_data = parse_parchg_bands(spin_t, band_t)
        if not ex_data:
            print(f"[-] 警告: 无法解析轨道 {sub_name} 的能量区间，跳过该项。")
            continue

        for f in ["KPOINTS", "WAVECAR", "CHGCAR", "INCAR", "vasp_slurm.sh", "POTCAR"]:
            if (base_dir / f).exists() and (base_dir / f).stat().st_size > 0:
                shutil.copy2(base_dir / f, tp / f)

        if (base_dir / "CONTCAR").exists() and (base_dir / "CONTCAR").stat().st_size > 0:
            shutil.copy2("CONTCAR", tp / "POSCAR")
        elif (base_dir / "POSCAR").exists() and (base_dir / "POSCAR").stat().st_size > 0:
            shutil.copy2("POSCAR", tp / "POSCAR")

        grid = get_fft_grid_from_outcar(".")
        inherited_algo = get_inherited_algo()
        incar_targets = {"LWAVE": ".FALSE.", "LCHARG": ".FALSE.", "ALGO": inherited_algo, "ICHARG": "10"}
        if grid:
            incar_targets.update(grid)

        smart_modify_incar(tp / "INCAR", incar_targets, ["NSW", "ISIF", "IBRION", "EDIFFG"])
        eb = ex_data['bounds']
        with open(tp / "INCAR", 'a', encoding='utf-8') as f:
            f.write(f"\nLPARD = .TRUE.\nNBMOD = -2\nEINT = {eb[0]:.6f} {eb[1]:.6f}\n")

        slurm_script = tp / "vasp_slurm.sh"
        if slurm_script.exists():
            print(f"  🚀 正在派发任务 [{sub_name}] -> sbatch vasp_slurm.sh")
            res = subprocess.run(["sbatch", "vasp_slurm.sh"], cwd=tp, capture_output=True, text=True)
            if res.returncode == 0:
                out = res.stdout.strip()
                m = re.search(r'Submitted\s+batch\s+job\s+(\d+)', out, re.IGNORECASE)
                if m:
                    jid = m.group(1)
                    job_records.append((sub_name, tp, jid))
                    print(f"      [+] 提交成功！Job ID: {jid}")
            else:
                print(f"      [-] 提交失败: {res.stderr.strip()}")

    if not job_records:
        print("[-] 错误: 没有成功提交任何批量 PARCHG 任务。")
        return

    with open(log_file_path, "w", encoding="utf-8") as log:
        log.write(f"=== PARCHG 批量监听初始化 ({time.strftime('%Y-%m-%d %H:%M:%S')}) ===\n")
        for s_name, _, jid in job_records:
            log.write(f"已提交: {s_name:<8s} -> Job ID: {jid}\n")

    print("\n" + "-" * 90)
    print("  🚀 所有任务已全部派发完毕！正在将监听与极速归档任务注入后台守护进程...")
    print(f"  📄 实时守护日志文件保存在: ./{log_file_path.name}")
    print("  💡 终端控制权已释放，您可以继续在此窗口操作其他事务或关闭连接。")
    print("-" * 90)

    try:
        pid = os.fork()
        if pid > 0:
            print(f"[√] 后台守护进程注入成功 (Daemon PID: {pid})！正在退出前台主程序。\n")
            return
    except OSError as e:
        print(f"[-] Fork 守护进程失败，回退至前台执行: {e}")
        _daemon_parchg_listener(master_dir, targets, job_records, log_file_path)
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
    with open(os.devnull, 'r') as devnull_r, open(log_file_path, 'a') as devnull_w:
        os.dup2(devnull_r.fileno(), sys.stdin.fileno())
        os.dup2(devnull_w.fileno(), sys.stdout.fileno())
        os.dup2(devnull_w.fileno(), sys.stderr.fileno())

    _daemon_parchg_listener(master_dir, targets, job_records, log_file_path)
    sys.exit(0)

def run_single_parchg_workflow(args):
    """构建单个轨道的 PARCHG 静态计算环境并提交 sbatch"""
    spin_t = args[0].lower()
    band_t = args[1].lower()
    target_dir = args[2] if len(args) > 2 else f"parchg_{spin_t}_{band_t}"

    ex_data = parse_parchg_bands(spin_t, band_t)
    if not ex_data:
        print(f"[-] 错误：无法解析轨道 ({spin_t}, {band_t}) 的能带区间。请确认当前目录下存在有效的 EIGENVAL！")
        sys.exit(1)

    tp = Path(target_dir)
    tp.mkdir(exist_ok=True)

    for f in ["KPOINTS", "WAVECAR", "CHGCAR", "INCAR", "vasp_slurm.sh", "POTCAR"]:
        if Path(f).exists() and Path(f).stat().st_size > 0:
            shutil.copy2(f, tp / f)

    if Path("CONTCAR").exists() and Path("CONTCAR").stat().st_size > 0:
        shutil.copy2("CONTCAR", tp / "POSCAR")
    elif Path("POSCAR").exists() and Path("POSCAR").stat().st_size > 0:
        shutil.copy2("POSCAR", tp / "POSCAR")

    grid = get_fft_grid_from_outcar(".")
    inherited_algo = get_inherited_algo()
    targets = {
        "LWAVE": ".FALSE.",
        "LCHARG": ".FALSE.",
        "ALGO": inherited_algo,
        "ICHARG": "10"
    }
    if grid:
        targets.update(grid)

    smart_modify_incar(tp / "INCAR", targets, ["NSW", "ISIF", "IBRION", "EDIFFG"])

    eb = ex_data['bounds']
    with open(tp / "INCAR", 'a', encoding='utf-8') as f:
        f.write(f"\nLPARD = .TRUE.\nNBMOD = -2\nEINT = {eb[0]:.6f} {eb[1]:.6f}\n")

    print(f"[√] PARCHG ({spin_t}, {band_t}) 静态计算环境配置就绪（继承 ALGO = {inherited_algo}，区间 EINT = [{eb[0]:.4f}, {eb[1]:.4f}]）。")

    slurm_script = tp / "vasp_slurm.sh"
    if slurm_script.exists():
        print(f"  🚀 正在向 Slurm 调度器自动派发作业: cd ./{target_dir} && sbatch vasp_slurm.sh ...")
        submit_res = subprocess.run(["sbatch", "vasp_slurm.sh"], cwd=tp, capture_output=True, text=True)
        if submit_res.returncode == 0:
            print(f"  [√] 提交成功！调度器反馈: {submit_res.stdout.strip()}")
        else:
            print(f"  [-] 自动提交失败，请进入目录手动检查: {submit_res.stderr.strip()}")
    else:
        print("  [-] 提示: 未检测到 vasp_slurm.sh 脚本，跳过自动提交。")

def run_parchg_workflow(args):
    """PARCHG 总调度接口：自动识别 batch 模式或单轨道模式"""
    if len(args) > 0 and args[0].lower() == 'batch':
        run_batch_parchg_workflow()
    elif len(args) < 2:
        print("[-] VASPFLOW 错误: PARCHG 参数不完整！")
        print("    单轨示例: python vaspflow.py parchg t vbm [输出文件夹名]")
        print("    批量示例: python vaspflow.py parchg batch")
        sys.exit(1)
    else:
        run_single_parchg_workflow(args)