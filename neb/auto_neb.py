# -*- coding: utf-8 -*-
import os
import json
import sys
import re
import time
import shutil
import subprocess
from pathlib import Path

from .neb1 import run_neb1_workflow
from .neb2 import run_neb2_workflow
from .multi_neb import (detect_node_resources, retune_slurm_script,
                        retune_existing_scripts, check_neb_script_layout)
import conv
from ui import TaskSubmitter, job_is_running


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
            if job_is_running(jid):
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


def _ionic_steps_and_nsw(folder):
    """返回 (已完成的离子步, NSW)；读不到给 (0, None)。"""
    folder = Path(folder)
    nsw = None
    try:
        for line in (folder / "INCAR").read_text(encoding="utf-8", errors="ignore").splitlines():
            clean = line.split("#")[0].split("!")[0]
            if "=" not in clean:
                continue
            k, v = map(str.strip, clean.split("=", 1))
            if k.upper() == "NSW":
                m = re.match(r"\s*([-+]?\d+)", v)
                if m:
                    nsw = int(m.group(1))
    except OSError:
        return 0, None
    steps = 0
    try:
        for line in (folder / "OSZICAR").read_text(encoding="utf-8", errors="ignore").splitlines():
            if re.match(r"^\s*\d+\s+F=", line):
                steps += 1
    except OSError:
        return 0, nsw
    return steps, nsw


def ensure_endpoints_converged(neb_dir, log, names=("IS", "FS")):
    """IS/FS 必须真正收敛（reached required accuracy）才允许建 NEB 路径。

    返回 True/False。未收敛时不再"仅警告就继续"：
      - NSW 用完仍不收敛 -> 判定失败，提示提高 NSW 重跑
      - 作业被提前终止（离子步 < NSW 且无收敛标记）-> 也判定失败
      - 确需强行继续可设 VASPFLOW_NEB_FORCE=1
    """
    force = os.environ.get("VASPFLOW_NEB_FORCE", "").strip() in ("1", "true", "yes", "y")
    ok_all = True
    for name in names:
        s_dir = Path(neb_dir) / name
        contcar = s_dir / "CONTCAR"
        # 直接复用 check_vasp_convergence：它同时看 CONTCAR 与 'reached required accuracy'
        has_c, reached = check_vasp_convergence(s_dir)
        if has_c and reached:
            steps, _nsw = _ionic_steps_and_nsw(s_dir)
            log.write(f"[√] 端点 [{name}] 已收敛（离子步 {steps}）\n")
            log.flush()
            continue
        steps, nsw = _ionic_steps_and_nsw(s_dir)
        if not has_c:
            reason = "没有有效的 CONTCAR（弛豫可能被取消或异常中断）"
        elif nsw is not None and steps >= nsw:
            reason = f"用尽 NSW={nsw} 仍未收敛"
        else:
            reason = f"未检测到 'reached required accuracy'（离子步 {steps}/{nsw}）"
        if force:
            log.write(f"[!] 端点 [{name}] {reason}，但 VASPFLOW_NEB_FORCE=1，强行继续\n")
            log.flush()
            continue
        log.write(f"[-] 端点 [{name}] {reason} —— 不能用未收敛的结构构建过渡态\n")
        log.flush()
        ok_all = False
    return ok_all


def _daemon_neb_supervision_loop(neb_dir, is_jid, fs_jid, spring_val, nsw_val, interp_method, log_file_path=None, neb_gpus=0, neb_cpt=None, neb_mem=None):
    with open(log_file_path, "a", encoding="utf-8") as log:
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

        if not ensure_endpoints_converged(neb_dir, log, ("IS", "FS")):
            log.write("\n" + "!" * 80 + "\n")
            log.write("[-] [门禁终止] IS/FS 未完成结构优化，已阻止后续 NEB 路径插值与提交。\n")
            log.write("[-] 处理：把对应端点的 NSW 调大后重跑该端点，收敛后重新执行 `neb`。\n")
            log.write("[-] 确需强行继续可设 VASPFLOW_NEB_FORCE=1。\n")
            log.write("!" * 80 + "\n")
            log.flush()
            return

        log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [√] IS 和 FS 已收敛，开始插值\n")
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
        # 按 IMAGES 与用户选择的 CPU/GPU/内存重调脚本，避免超核（PartitionConfig）
        try:
            cfg = json.loads((Path(neb_dir) / ".neb_resources.json").read_text(encoding="utf-8"))
            neb_gpus = cfg.get("gpus", neb_gpus) or neb_gpus
            neb_cpt = cfg.get("cpt", neb_cpt) or neb_cpt
            neb_mem = cfg.get("mem", neb_mem) or neb_mem
        except Exception:
            pass
        try:
            n_img = _read_images_estimate(neb_dir)
            retune_slurm_script(path_dir / "vasp_slurm.sh", n_img, neb_cpt,
                                neb_gpus or None, mem_gb=neb_mem or None)
            ok_layout, nt, msg = check_neb_script_layout(path_dir / "vasp_slurm.sh", n_img)
            log.write(f"[{'√' if ok_layout else '!'}] 资源校验: {msg}\n"); log.flush()
            if not ok_layout:
                log.write("[-] 资源配置不合法，终止（请检查 GPU/CPU/内存设置）\n"); log.flush()
                return
        except Exception as exc:
            log.write(f"[!] 重调脚本失败: {exc}\n"); log.flush()

        path_jid = TaskSubmitter.submit_job(path_dir, "vasp_slurm.sh", desc="NEB Path Search", verbose=False)
        if not path_jid:
            log.write(f"[-] 提交 NEB 任务失败！\n")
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


def _jobs_in_dir(workdir):
    """返回 WorkDir 等于给定目录的作业号（不依赖 $USER，避免空变量漏查）。"""
    workdir = str(Path(workdir).resolve())
    found = []
    try:
        out = subprocess.run(["squeue", "-h", "-o", "%i"],
                             capture_output=True, text=True, timeout=20).stdout
    except Exception:
        return found
    for jid in [x.strip() for x in out.split() if x.strip().isdigit()]:
        try:
            info = subprocess.run(["scontrol", "show", "job", jid],
                                  capture_output=True, text=True, timeout=20).stdout
        except Exception:
            continue
        m = re.search(r"WorkDir=(\S+)", info)
        if m and str(Path(m.group(1)).resolve()) == workdir:
            found.append(jid)
    return found


def _read_images_estimate(neb_dir):
    """估算本次 NEB 的 IMAGES：优先读已有 neb/path/INCAR，缺省按 5（n_replicas=7）。"""
    incar = Path(neb_dir) / "path" / "INCAR"
    try:
        for line in incar.read_text(encoding="utf-8", errors="ignore").splitlines():
            clean = line.split("#")[0].strip()
            if clean.upper().startswith("IMAGES"):
                m = re.search(r"=\s*(\d+)", clean)
                if m:
                    return max(1, int(m.group(1)))
    except OSError:
        pass
    return 5


def ask_endpoint_resources(interactive=True):
    """端点结构优化（IS/FS 弛豫）的 GPU 与 CPU 线程数。"""
    hw = detect_node_resources()
    cores, gpus = hw["cores"], hw["gpus"]
    g_default = min(gpus, 2) if gpus else 0
    c_default = max(1, cores // 2) if cores else 32
    print(f"\n[*] ① 端点结构优化（IS / FS 的弛豫）")
    print(f"    节点: {hw['node'] or '本地'}  {cores} 核"
          f"{'，' + str(gpus) + ' × GPU' if gpus else '（无 GPU）'}")
    if not interactive:
        return g_default, c_default
    if gpus:
        raw = input(f"  [?] 使用几张 GPU (1-{gpus}, 回车默认 {g_default}): ").strip()
        try:
            g = int(raw) if raw else g_default
        except ValueError:
            g = g_default
        g = max(1, min(gpus, g))
    else:
        g = 0
    raw = input(f"  [?] 每个 rank 的 CPU 线程数 (回车默认 {c_default}): ").strip()
    try:
        c = int(raw) if raw else c_default
    except ValueError:
        c = c_default
    print(f"  [√] 结构优化: --gres=gpu:{g or '-'}，--cpus-per-task={max(1, c)}")
    return g, max(1, c)


def ask_resources(images_count, interactive=True):
    """按服务器配置推荐 GPU / CPU 线程 / 内存，并让用户确认。

    关系：ntasks = images_count（IMAGES，VASP 要求其整数倍）
          cpus-per-task = ⌊核数 / ntasks⌋（且 ntasks × cpt ≤ 核数）
          gpu = min(可用 GPU, ntasks)
          mem  = 节点内存的 85%（不超过 RealMemory）
    """
    hw = detect_node_resources()
    cores, gpus, node = hw["cores"], hw["gpus"], hw["node"]
    n_tasks = max(1, int(images_count))
    cpt_default = max(1, cores // n_tasks) if cores else 1
    gpu_default = min(gpus, n_tasks) if gpus else 0
    mem_total_gb = _node_mem_gb()
    mem_default = int(mem_total_gb * 0.85) if mem_total_gb else 0

    print(f"\n[*] 节点资源: {node or '本地'}  {cores} 核"
          f"{', ' + str(gpus) + ' × GPU' if gpus else '（未检测到 GPU）'}"
          f"{', 内存 ' + str(int(mem_total_gb)) + ' GB' if mem_total_gb else ''}")
    print(f"    NEB 每个作业跑 IMAGES={n_tasks} 个可动像：ntasks 必须是 {n_tasks} 的整数倍，"
          f"且 ntasks × cpus-per-task ≤ {cores}")

    if not interactive:
        return gpu_default, cpt_default, mem_default

    if gpus:
        raw = input(f"  [?] 使用几张 GPU (1-{gpus}, 回车默认 {gpu_default}): ").strip()
        try:
            g = int(raw) if raw else gpu_default
        except ValueError:
            g = gpu_default
        g = max(1, min(gpus, g))
    else:
        g = 0
    raw = input(f"  [?] 每个 rank 的 CPU 线程数 (回车默认 {cpt_default} = {cores} 核 / {n_tasks}): ").strip()
    try:
        c = int(raw) if raw else cpt_default
    except ValueError:
        c = cpt_default
    c = max(1, c)
    while n_tasks * c > cores and c > 1:
        c -= 1
    if mem_default:
        raw = input(f"  [?] 内存 (GB, 回车默认 {mem_default} = 节点 {int(mem_total_gb)} GB × 85%): ").strip()
        try:
            m = int(raw) if raw else mem_default
        except ValueError:
            m = mem_default
    else:
        m = 0
    print(f"  [√] 本次配置: ntasks={n_tasks}, --cpus-per-task={c}, "
          f"--gres=gpu:{g or '-'}, --mem={m or '-'}G")
    return g, c, m


def _node_mem_gb():
    """节点物理内存（GB）；优先 scontrol 的 RealMemory(MB)。"""
    try:
        node = subprocess.run(["hostname", "-s"], capture_output=True, text=True, timeout=10).stdout.strip()
        out = subprocess.run(["scontrol", "show", "node", node or "localhost"],
                             capture_output=True, text=True, timeout=10).stdout
        m = re.search(r"RealMemory=(\d+)", out)
        if m:
            return int(m.group(1)) / 1024.0
    except Exception:
        pass
    try:
        import psutil
        return psutil.virtual_memory().total / (1024 ** 3)
    except Exception:
        return 0.0


def run_auto_neb_workflow(args=None):
    root_dir = Path(".").resolve()

    def _has_eps(d):
        return (d / "IS").is_dir() and (d / "FS").is_dir()

    # 可选位置参数：neb <NEB目录>（如 neb neb2）
    target = None
    for a in (args or []):
        s = str(a)
        if s.startswith("-") or s.lower() in ("linear", "idpp"):
            continue
        target = Path(s).expanduser()
        break

    if target is not None:
        neb_dir = target if target.is_absolute() else (root_dir / target)
        neb_dir.mkdir(parents=True, exist_ok=True)
        print(f"[i] 使用指定的 NEB 目录: {neb_dir}")
    elif _has_eps(root_dir):
        # 就地执行：IS/FS 就在当前目录
        neb_dir = root_dir
        print("[i] 当前目录含 IS/FS，就地执行（不再搜索 neb/）")
    elif _has_eps(root_dir / "neb"):
        # 只有 neb/ 里有 IS/FS —— 明确询问，不再静默使用
        print(f"[i] 当前目录没有 IS/FS，但发现 {root_dir / 'neb'}/IS 与 FS；")
        ans = input("    使用 neb/ 里的端点继续？(Y/n，n = 不使用并退出): ").strip().lower()
        if ans == "n":
            rel = (root_dir / "neb").name
            print("[-] 已取消，未做任何改动。")
            print(f"    提示：端点就在 neb/ 下，请在命令里**加上目录名**再执行：")
            print(f"          python vaspflow.py neb {rel}")
            print(f"      也可进入该目录直接执行： cd {rel} && python vaspflow.py neb")
            print(f"      若想在别处新建端点：   python vaspflow.py neb <新目录名>")
            return
        neb_dir = root_dir / "neb"
    else:
        neb_dir = root_dir / "neb"
        neb_dir.mkdir(exist_ok=True)
        print(f"[i] 当前目录与 neb/ 都没有 IS/FS，将新建 {neb_dir}")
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

    is_dir = neb_dir / "IS"
    fs_dir = neb_dir / "FS"
    reuse = is_dir.is_dir() and fs_dir.is_dir() and any(is_dir.iterdir()) and any(fs_dir.iterdir())

    if reuse:
        print(f"\n[*] 检测到已有端点目录：{neb_dir}/IS、{neb_dir}/FS")
        print("    → 不重新生成端点、不重复提交弛豫，先校验结构优化是否完成")

        def _print_status():
            log = open(log_file, "a", encoding="utf-8")
            ok = ensure_endpoints_converged(neb_dir, log, ("IS", "FS"))
            log.close()
            return ok

        if not _print_status():
            print("\n[-] IS/FS 尚未完成结构优化，不能构建过渡态路径。")
            print("    处理：把对应端点的 NSW 调大后重跑（在 IS/ 或 FS/ 里 sbatch vasp_slurm.sh），")
            print("          收敛后重新执行 `neb` 即可，届时会自动更新 path。")
            print("    确需强行继续：export VASPFLOW_NEB_FORCE=1")
            return
        print("  [√] IS 与 FS 均已收敛，将直接更新 path")
        stale = _jobs_in_dir(neb_dir / "path")
        if stale:
            print(f"  [!] path/ 下仍有作业在队列中: {' '.join(stale)}")
            print("      请先手动取消（scancel " + " ".join(stale) + "），再重新执行 neb")
            return
    else:
        run_neb1_workflow(args, target_base=neb_dir)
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

    # ---- CPU / GPU / 内存：按服务器配置推荐并让用户确认 ----
    rd = _read_images_estimate(neb_dir)
    print("\n[*] ② 过渡态 NEB 路径（每个作业跑 IMAGES 个可动像）")
    neb_gpus, neb_cpt, neb_mem = ask_resources(rd)
    try:
        (neb_dir / ".neb_resources.json").write_text(json.dumps(
            {"gpus": neb_gpus, "cpt": neb_cpt, "mem": neb_mem, "images": rd}),
            encoding="utf-8")
    except OSError:
        pass
    print("-" * 70)

    # ① 先设置「结构优化」的 CPU/GPU，并重调端点脚本（复用时端点已算完，不再询问）
    if not reuse:
        ep_gpus, ep_cpt = ask_endpoint_resources()
        from .multi_neb import retune_endpoints
        for _name, _nt, _cpt, _g in retune_endpoints(neb_dir, gpus=ep_gpus, cpus_per_task=ep_cpt):
            print(f"  [√] 端点 {_name}/vasp_slurm.sh -> ntasks={_nt}, cpus-per-task={_cpt}, "
                  f"gres=gpu:{_g or '-'}")

    # 提交 IS 和 FS 任务（复用模式下它们已收敛，不再提交）
    if reuse:
        is_jid, fs_jid = "done", "done"
        print("  [i] 复用已有 IS/FS：跳过端点弛豫提交")
        old_path = neb_dir / "path"
        if old_path.is_dir():
            bak = neb_dir / f"path_bak_{time.strftime('%Y%m%d_%H%M%S')}"
            try:
                old_path.rename(bak)
                print(f"  [i] 旧路径已备份为 {bak.name}，将按当前两端结构重建 path")
            except OSError as exc:
                print(f"  [!] 备份旧 path 失败: {exc}")
    else:
        is_jid = TaskSubmitter.submit_job(is_dir, "vasp_slurm.sh", desc="NEB IS Endpoint")
        fs_jid = TaskSubmitter.submit_job(fs_dir, "vasp_slurm.sh", desc="NEB FS Endpoint")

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

    # 后台双重 fork 注入 (收归至 TaskSubmitter)
    TaskSubmitter.daemonize(
        _daemon_neb_supervision_loop,
        neb_dir,
        is_jid,
        fs_jid,
        spring_val,
        nsw_val,
        interp_method,
        log_file=log_file
    )