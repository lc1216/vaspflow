# -*- coding: utf-8 -*-
import os
import sys
import re
import time
import shutil
import subprocess
from pathlib import Path
from core import get_fft_grid_from_outcar, smart_modify_incar, parse_poscar
from ui import TaskSubmitter, job_is_running
from .batch import is_batch_args

# =========================================================================
# 常量定义与公共工具函数
# =========================================================================

ORBITAL_NUM_MAP = {
    's': 1,
    'p': 3,
    'px': 1, 'py': 1, 'pz': 1,
    'd': 5,
    'dz2': 1, 'dxz': 1, 'dyz': 1, 'dx2-y2': 1, 'dxy': 1,
    't2g': 3, 'eg': 2,
    'f': 7,
    'sp3': 4, 'sp2': 3, 'sp': 2
}

def get_inherited_algo(work_dir="."):
    """继承指定工作目录下 INCAR 中的 ALGO 设置"""
    algo_val = "Normal"
    incar_path = Path(work_dir) / "INCAR"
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

def _is_calc_finished(path: Path) -> tuple[bool, list]:
    """严格检查计算是否已完整收敛完成"""
    required_files = ["CONTCAR", "INCAR", "POTCAR", "CHGCAR", "KPOINTS", "OUTCAR", "WAVECAR"]
    missing = []
    for f in required_files:
        f_path = path / f
        if not f_path.exists() or f_path.stat().st_size == 0:
            missing.append(f)
    return (len(missing) == 0), missing

def _extract_del_count(dir_name: str) -> int:
    """从文件夹名称中提取 del 数量 (如 Na15_del1 -> 1)，用于升序排序"""
    m = re.search(r'del(\d+)', dir_name, re.IGNORECASE)
    if m:
        return int(m.group(1))
    m2 = re.search(r'(\d+)$', dir_name)
    if m2:
        return int(m2.group(1))
    return 999999

# =========================================================================
# DOS/BAND 自动后处理与数据矩阵重组
# =========================================================================

def _merge_pdos_components(dos_dir: Path, log=None):
    """
    流式读取各元素的 PDOS 文件，取任意元素的第 1 列能量为公共 X 轴，
    依次抓取各元素的最后一列分量，拼装输出规整的 PDOS_TOTAL_MERGED_*.dat 文件
    """
    def log_print(msg):
        if log:
            log.write(msg + "\n")
            log.flush()
        else:
            print(msg)

    up_files = sorted(list(dos_dir.glob("PDOS_*_UP.dat")))
    dw_files = sorted(list(dos_dir.glob("PDOS_*_DW.dat")))
    non_spin_files = sorted([f for f in dos_dir.glob("PDOS_*.dat") if "_UP" not in f.name and "_DW" not in f.name and "MERGED" not in f.name])

    created_merged = []

    def process_spin_channel(files, spin_tag):
        if not files:
            return None
        base_file = files[0]
        energies = []
        with open(base_file, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                parts = line.strip().split()
                if not parts or parts[0].startswith('#'):
                    continue
                try:
                    energies.append(float(parts[0]))
                except ValueError:
                    continue

        element_series = {}
        for pf in files:
            m = re.match(r'PDOS_([A-Za-z]+)_.*\.dat', pf.name)
            elem_name = m.group(1) if m else pf.stem.split('_')[1]
            last_col_vals = []
            with open(pf, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    parts = line.strip().split()
                    if not parts or parts[0].startswith('#'):
                        continue
                    try:
                        last_col_vals.append(float(parts[-1]))
                    except ValueError:
                        continue
            element_series[elem_name] = last_col_vals

        merged_filename = f"PDOS_TOTAL_MERGED_{spin_tag}.dat" if spin_tag else "PDOS_TOTAL_MERGED.dat"
        merged_path = dos_dir / merged_filename
        elems = list(element_series.keys())

        header = f"# Energy(eV-Ef)  " + "  ".join([f"{e:<12s}" for e in elems])
        with open(merged_path, 'w', encoding='utf-8') as out_f:
            out_f.write(header + "\n")
            n_rows = len(energies)
            for i in range(n_rows):
                e_val = energies[i]
                row_str = f"{e_val:14.6f}"
                for e in elems:
                    val = element_series[e][i] if i < len(element_series[e]) else 0.0
                    row_str += f"  {val:12.6f}"
                out_f.write(row_str + "\n")

        log_print(f"      [√] 成功生成总 PDOS 融合矩阵: {merged_filename} (元素: {', '.join(elems)})")
        return merged_path

    if up_files:
        p_up = process_spin_channel(up_files, "UP")
        if p_up: created_merged.append(p_up)
    if dw_files:
        p_dw = process_spin_channel(dw_files, "DW")
        if p_dw: created_merged.append(p_dw)
    if not up_files and not dw_files and non_spin_files:
        p_non = process_spin_channel(non_spin_files, "")
        if p_non: created_merged.append(p_non)

    return created_merged

def execute_dos_post_processing(dos_dir: Path, target_summary_dir: Path, log=None):
    """
    在完成的单个 dos 目录下执行 vaspkit 113 + 211，融合 PDOS，
    将 5 项核心文件提取至 defect/dos//（保留子任务内原始的 dos/ 文件夹完好无损）
    """
    def log_print(msg):
        if log:
            log.write(msg + "\n")
            log.flush()
        else:
            print(msg)

    log_print(f"[*] 正在目录 [{dos_dir.resolve()}] 激活 VASPKIT 全自动数据提取流...")

    # 1. 运行 vaspkit 113 与 211
    subprocess.run(['vaspkit'], cwd=dos_dir, input="11\n113\n", text=True, capture_output=True)
    subprocess.run(['vaspkit'], cwd=dos_dir, input="21\n211\n", text=True, capture_output=True)

    # 2. 融合总 PDOS
    merged_pdos_files = _merge_pdos_components(dos_dir, log=log)

    # 3. 收集 5 项核心文件
    core_files = ["BAND.dat", "BAND_GAP", "KLABELS", "KLINES.dat"]
    transfer_files = [dos_dir / f for f in core_files if (dos_dir / f).exists()] + merged_pdos_files

    # 4. 拷贝到 defect/dos//
    target_summary_dir.mkdir(parents=True, exist_ok=True)
    for tf in transfer_files:
        if tf.exists():
            shutil.copy2(tf, target_summary_dir / tf.name)
    log_print(f"  [√] 5 项核心数据已成功归集至: {target_summary_dir.resolve()}")
    log_print(f"  [√] 子体系计算资产完好保留于: {dos_dir.resolve()}")

# =========================================================================
# 后台守护进程（监听 Slurm 队列并在完结时触发自动流水线）
# =========================================================================

def _daemon_dos_listener(base_container_dir: Path, target_folder_name: str, job_records: list, log_file_path: Path,
                         collect_dir_name: str = "dos"):
    """
    后台独立轮询 Slurm 队列：
    - 任务完成一个，立即执行 vaspkit 提取 5 个文件归集到 <容器>/<collect_dir_name>/<子目录名>/
    - 全部完成后，将 <容器>/<collect_dir_name> 打包为 dos_all_results.tar.gz 并删除该"收纳"目录

    collect_dir_name 必须与作业工作目录区分开：单目录模式下两者若同名，
    归档后的 rmtree 会把刚算完的 dos/（含原始 DOSCAR/OUTCAR/CHGCAR/WAVECAR）一起删掉。
    """
    with open(log_file_path, "a", encoding="utf-8") as log:
        log.write(f"\n{'='*80}\n")
        log.write(f"⏱️  [DOS 高通量后处理守护进程已就绪] PID: {os.getpid()}\n")
        log.write(f"    监听列表: {', '.join([f'{d.name} (Job {jid})' for d, jid in job_records])}\n")
        log.write(f"{'='*80}\n")
        log.flush()

        pending_jobs = list(job_records)
        master_dos_dir = base_container_dir / collect_dir_name
        master_dos_dir.mkdir(exist_ok=True)

        while pending_jobs:
            time.sleep(20)
            still_active = []
            for calc_dir, jid in pending_jobs:
                if job_is_running(jid):
                    still_active.append((calc_dir, jid))
                else:
                    log.write(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] [√] 子目录 [{calc_dir.name}] (Job ID: {jid}) 已离开队列！\n")
                    log.flush()
                    dos_dir = calc_dir / target_folder_name
                    if (dos_dir / "DOSCAR").exists() and (dos_dir / "DOSCAR").stat().st_size > 0:
                        sub_target_dir = master_dos_dir / calc_dir.name
                        execute_dos_post_processing(dos_dir, sub_target_dir, log=log)
                    else:
                        log.write(f"    [-] 警告: {calc_dir.name}/{target_folder_name} 未检测到有效 DOSCAR，可能计算异常中止！\n")
                    log.flush()
            pending_jobs = still_active

        # 所有任务完工后：打包收纳目录并删除它（作业工作目录不受影响）
        log.write(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] [*] 所有子目录任务均已处理完毕！开始执行 {collect_dir_name}/ 总归档打包...\n")
        log.flush()

        final_tar = base_container_dir / "dos_all_results.tar.gz"
        has_pigz = shutil.which("pigz") is not None
        try:
            if has_pigz:
                tar_cmd = ["tar", "-I", "pigz", "-cf", str(final_tar.name), collect_dir_name]
            else:
                tar_cmd = ["tar", "-czf", str(final_tar.name), collect_dir_name]

            res = subprocess.run(tar_cmd, cwd=base_container_dir, capture_output=True, text=True)
            if res.returncode == 0:
                shutil.rmtree(master_dos_dir)
                log.write(f"[√] 归档打包圆满成功: {final_tar.name}\n")
                log.write(f"[√] 已删除临时收纳目录 {collect_dir_name}/（各子计算目录内的 dos/ 与原始产物完好保留）。\n")
            else:
                log.write(f"[-] 打包失败: {res.stderr.strip()}，保留 {collect_dir_name}/ 目录。\n")
        except Exception as e:
            log.write(f"[-] 归档异常 ({e})，保留 {collect_dir_name}/ 目录。\n")
        log.flush()

        log.write(f"\n{'='*80}\n")
        log.write(f"🎉 批量 DOS 自动化流水线圆满完结！守护进程安全退出。\n")
        log.write(f"{'='*80}\n")
        log.flush()

# =========================================================================
# 1. 经典 DOS 核心单目录构建函数
# =========================================================================

def _execute_single_dos(source_dir: Path, target_folder_name='dos'):
    """在指定的单个计算目录下构建 DOS 静态环境并统一通过 TaskSubmitter 提交"""
    tp = source_dir / target_folder_name
    tp.mkdir(exist_ok=True)

    # 1. 复制静态计算基础资产
    for f in ["KPOINTS", "WAVECAR", "CHGCAR", "INCAR", "vasp_slurm.sh", "POTCAR"]:
        src_f = source_dir / f
        if src_f.exists() and src_f.stat().st_size > 0:
            shutil.copy2(src_f, tp / f)

    # 2. 结构文件优先选用已收敛的 CONTCAR
    shutil.copy2(source_dir / "CONTCAR", tp / "POSCAR")

    # 3. 调用 vaspkit 生成高密 DOS K 网格 (03 -> 302)
    subprocess.run(['vaspkit'], cwd=tp, input="03\n302\n", text=True, capture_output=True)
    if (tp / "KPATH.in").exists():
        shutil.move(tp / "KPATH.in", tp / "KPOINTS")

    # 4. 组装并修改 INCAR 静态参数
    grid = get_fft_grid_from_outcar(str(source_dir))
    inherited_algo = get_inherited_algo(source_dir)
    targets = {
        "LWAVE": ".FALSE.",
        "LCHARG": ".FALSE.",
        "ALGO": inherited_algo,
        "ICHARG": "11",
        "LORBIT": "11",
        "NEDOS": "2001"
    }
    if grid:
        targets.update(grid)

    smart_modify_incar(tp / "INCAR", targets, ["NSW", "ISIF", "IBRION", "EDIFFG"])

    # 5. 提交统一收归至 TaskSubmitter
    return TaskSubmitter.submit_job(tp, "vasp_slurm.sh", desc=f"DOS for {source_dir.name}")

def _resolve_dos_container(args=None):
    """确定 `dos batch` 的批量容器目录。

    约定与 bader / bader_vtst / elf / chgspin 的 batch 完全一致：
      * 显式目录名 `dos batch <目录名>` 优先；
      * 不给目录名时默认 ./defect/（存在的话）；
      * ./defect/ 不存在则退回当前目录 —— 这样 `cd defect && python vaspflow.py dos batch`
        照样能跑。
    一律返回绝对路径：守护进程 fork 之后 cwd 不再保证与调用点一致。
    """
    cand = next((a for a in (args or []) if not str(a).startswith("-")), None)
    if cand is not None:
        p = Path(cand)
        if p.is_dir():
            return p.resolve()
        print(f"[-] 指定的批量容器目录不存在: {p}")
        return None
    cwd = Path(".").resolve()
    defect = cwd / "defect"
    if defect.is_dir():
        print("[*] 未指定目录名，按约定使用 ./defect/ 作为批量容器。")
        return defect
    return cwd


def _run_dos_batch(container: Path, target_dir_name='dos', explicit=False):
    """在 <container> 下扫描已收敛子目录，逐个提交 DOS，算完后归集并打包清理。

    explicit=True 来自 `dos batch [目录名]`（容器已解析好、打印容器路径）；
    explicit=False 为历史就地模式（当前目录当容器）。
    归集目录用 <容器>/<target_dir_name>/，与各子目录内的作业工作目录分开，
    归档后的 rmtree 不会碰到刚算完的产物。
    """
    collect_name = target_dir_name
    cname = container.resolve().name or str(container.resolve())

    if explicit:
        print(f"=== [VASPFLOW MODE: DOS BATCH] 批量容器: {container.resolve()} ===")
    else:
        print("=== [VASPFLOW MODE: DOS] 未检测到当前目录完整自洽资产，启动高通量完成态巡检 ===")

    all_sub_dirs = [d for d in container.iterdir()
                    if d.is_dir() and not d.name.startswith(".")
                    and d.name not in (target_dir_name, collect_name,
                                       f"{collect_name}_collected")]

    if not all_sub_dirs:
        print(f"[-] 错误: 容器 [{cname}] 下未发现任何可检查的子计算目录！")
        return

    all_sub_dirs.sort(key=lambda d: (_extract_del_count(d.name), d.name))

    ready_dirs = []
    unready_dirs = []

    for d in all_sub_dirs:
        finished, missing = _is_calc_finished(d)
        if finished:
            ready_dirs.append(d)
        else:
            unready_dirs.append((d, missing))

    print(f"\n[+] 扫描完成统计 (共检索 {len(all_sub_dirs)} 个子目录):")
    print(f"    • 已完成优化并就绪 (Ready)   : {len(ready_dirs)} 个")
    print(f"    • 未完成/缺少收敛输出 (Unready) : {len(unready_dirs)} 个")

    if not ready_dirs:
        print("\n[-] 提示: 未发现任何同时具备完整收敛资产的就绪子目录，流程中止。")
        return

    print("\n[√] 以下已就绪子目录将按扣除原子数升序依次提交:")
    for idx, d in enumerate(ready_dirs, 1):
        del_num = _extract_del_count(d.name)
        del_tag = f"扣除 {del_num} 个原子" if del_num != 999999 else "默认次序"
        print(f"  [{idx:2d}] {d.name:<22s} ({del_tag})")

    print("-" * 80)
    confirm = input(f"[?] 确认按序在上述 {len(ready_dirs)} 个子目录内创建 ./{target_dir_name}，"
                    f"提交并在算完后汇总至 {cname}/{collect_name}/ 并打包清理该目录? [Y/n]: "
                    ).strip().lower()
    if confirm in ['n', 'no']:
        print("[-] 操作已取消。")
        return

    print("\n🚀 开始按次序流水线创建并提交 DOS 计算任务...")
    job_records = []
    for d in ready_dirs:
        del_num = _extract_del_count(d.name)
        print(f"\n  ⚙️  正在处理: {d.name}/ (del: {del_num}) -> {d.name}/{target_dir_name}/")
        jid = _execute_single_dos(d, target_dir_name)
        if jid:
            job_records.append((d, jid))

    if not job_records:
        print("[-] 提示: 没有任务被成功提交。")
        return

    log_file_path = container / "dos_batch_daemon.log"
    with open(log_file_path, "w", encoding="utf-8") as log:
        log.write(f"=== DOS 批量监听初始化 ({time.strftime('%Y-%m-%d %H:%M:%S')}) ===\n")
        for c_dir, jid in job_records:
            log.write(f"已提交: {c_dir.name:<24s} -> Job ID: {jid}\n")

    # 守护进程统一交由 TaskSubmitter 注入（显式给出归集目录名，避免落到与作业工作目录同名的默认值）
    TaskSubmitter.daemonize(_daemon_dos_listener, container, target_dir_name, job_records,
                            log_file=log_file_path, collect_dir_name=collect_name)


def run_dos_workflow(args):
    """🚀 标准常规 DOS 态密度工作流 (单任务或高通量批量派发 + 资产归集与打包)

    批量子模式: `python vaspflow.py dos batch [目录名]`
      —— 目录名缺省为 defect（不存在则退回当前目录）。在容器下扫描已收敛子目录，
         逐个创建 ./dos/ 并提交，算完后归集到 <容器>/dos/、打包并清理该目录。
    """
    args = list(args or [])

    if is_batch_args(args):
        container = _resolve_dos_container(args[1:])
        if container is None:
            return
        return _run_dos_batch(container, target_dir_name='dos', explicit=True)

    base_dir = Path(".")
    target_dir_name = args[0] if len(args) > 0 else 'dos'

    # -------------------------------------------------------------
    # 模式 A: 当前目录本身就是已收敛的单点计算目录
    # -------------------------------------------------------------
    is_finished_current, _ = _is_calc_finished(base_dir)
    if is_finished_current:
        print(f"=== [VASPFLOW MODE: DOS] 当前目录自洽已完成: 建立态密度计算子目录 ./{target_dir_name} ===")
        print("  [*] 正在调用 vaspkit 生成高密 DOS K 网格...")
        jid = _execute_single_dos(base_dir, target_dir_name)
        if jid:
            log_file = base_dir / "dos_daemon.log"
            # 收纳目录必须与作业工作目录(dos/)分离：否则归档后的 rmtree 会把刚算完的
            # dos/（含原始 DOSCAR/OUTCAR/CHGCAR/WAVECAR）一并删除。
            collect_name = f"{target_dir_name}_collected"
            print(f"  [*] 归档收纳目录: ./{collect_name}/ （作业工作目录 ./{target_dir_name}/ 及原始 DOSCAR 将完整保留）")
            TaskSubmitter.daemonize(_daemon_dos_listener, base_dir, target_dir_name, [(base_dir, jid)],
                                    log_file=log_file, collect_dir_name=collect_name)
        return

    # -------------------------------------------------------------
    # 模式 B: 当前为母容器目录（历史行为：当前目录即容器）
    # -------------------------------------------------------------
    _run_dos_batch(base_dir, target_dir_name, explicit=False)

# =========================================================================
# 2. DOS_90 专属工具函数 (仅供 dos_90 使用)
# =========================================================================

def _get_ispin_from_incar(incar_path="INCAR"):
    """读取 INCAR 中的 ISPIN 设定，默认返回 1"""
    if not Path(incar_path).exists():
        return 1
    try:
        with open(incar_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                line_clean = line.split('#')[0].split('!')[0].strip()
                if '=' in line_clean:
                    k, v = map(str.strip, line_clean.split('=', 1))
                    if k.upper() == 'ISPIN':
                        return int(v.split()[0])
    except Exception:
        pass
    return 1

def _get_efermi_and_nbands(outcar_path="OUTCAR"):
    """从 OUTCAR 中流式提取费米能级 E-fermi 与总能带数 NBANDS"""
    efermi = 0.0
    nbands = None
    if not Path(outcar_path).exists():
        return efermi, nbands

    try:
        with open(outcar_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if "NBANDS" in line and nbands is None:
                    m = re.search(r'NBANDS\s*=\s*(\d+)', line)
                    if m:
                        nbands = int(m.group(1))
                if "E-fermi" in line:
                    parts = line.split()
                    for idx, token in enumerate(parts):
                        if "E-fermi" in token and idx + 2 < len(parts):
                            try:
                                efermi = float(parts[idx + 2])
                            except ValueError:
                                pass
    except Exception:
        pass
    return efermi, nbands

def _get_lattice_from_poscar(poscar_path="POSCAR"):
    """读取 POSCAR 的真实笛卡尔晶格基矢"""
    if not Path(poscar_path).exists():
        return None
    try:
        with open(poscar_path, 'r', encoding='utf-8', errors='ignore') as f:
            lines = [l.strip() for l in f if l.strip()]
        scale = float(lines[1])
        lat = []
        for i in range(2, 5):
            lat.append([float(x) * scale for x in lines[i].split()[:3]])
        return lat
    except Exception:
        return None

def _get_kgrid_from_kpoints(kpoints_path="KPOINTS"):
    """从 KPOINTS 读取规则网格尺寸 (N1, N2, N3)"""
    if not Path(kpoints_path).exists():
        return None
    try:
        with open(kpoints_path, 'r', encoding='utf-8', errors='ignore') as f:
            lines = [l.strip() for l in f if l.strip()]
        for line in lines[2:]:
            parts = line.split()
            if len(parts) >= 3 and all(p.isdigit() for p in parts[:3]):
                return [int(p) for p in parts[:3]]
    except Exception:
        pass
    return None

def _interactive_generate_wannier_win(win_path, element_counts, total_nbands=None, efermi=0.0, lattice=None, kgrid=None):
    """仅供 dos_90 调用：交互式生成完整的 wannier90.win 文件"""
    print("\n" + "=" * 78)
    print(" 🛠️  [Wannier90 核心参数交互面板] 自动分析基准与参数调优")
    print(f"  体系元素与原子数 : {element_counts}")
    print(f"  自洽 OUTCAR 侦测基准: 费米能级 E_Fermi = {efermi:.4f} eV | 总能带数 NBANDS = {total_nbands}")
    if kgrid:
        print(f"  侦测到 K 网格划分: {kgrid[0]} x {kgrid[1]} x {kgrid[2]}")
    print("=" * 78)

    # 1. 轨道投影解析
    print("\n[1/4] 设定拟投影的目标元素与轨道 (用于自适应推导 num_wann):")
    print("      格式示例: Fe:d; O:p  或  Ti:d,s; O:p; C:p")
    user_proj = input("  [?] 请输入投影规则: ").strip()

    projections_block = []
    num_wann = 0

    if user_proj:
        specs = [item.strip() for item in user_proj.split(';') if item.strip()]
        for spec in specs:
            if ':' not in spec:
                continue
            elem, orbitals_str = spec.split(':', 1)
            elem = elem.strip()
            orbitals = [o.strip().lower() for o in orbitals_str.split(',') if o.strip()]

            if elem not in element_counts:
                print(f"  [-] 警告: 元素 {elem} 不在 POSCAR 结构中，跳过此项。")
                continue

            elem_count = element_counts[elem]
            for orb in orbitals:
                projections_block.append(f"{elem}:{orb}")
                orb_deg = ORBITAL_NUM_MAP.get(orb, 1)
                num_wann += elem_count * orb_deg

    print(f"  [√] 自适应推导完成 -> 目标 Wannier 轨道中心总数 (num_wann) = {num_wann}")

    # 2. 能带条数设置
    default_nbands = total_nbands if (total_nbands and total_nbands >= num_wann) else max(num_wann + 16, num_wann)
    print(f"\n[2/4] 设置参与计算的能带数 num_bands:")
    nb_in = input(f"  [?] 能带数 num_bands [默认: {default_nbands}]: ").strip()
    num_bands = int(nb_in) if nb_in.isdigit() else default_nbands

    # 3. 解纠缠能窗设置
    def_win_min = round(efermi - 15.0, 2)
    def_win_max = round(efermi + 8.0, 2)
    def_froz_min = round(efermi - 12.0, 2)
    def_froz_max = round(efermi + 2.5, 2)

    print(f"\n[3/4] 解纠缠与冻结能窗设定 (Disentanglement Windows):")
    print(f"      推荐基准: 外能窗 [{def_win_min}, {def_win_max}] eV | 内冻结窗 [{def_froz_min}, {def_froz_max}] eV")
    use_win = input("  [?] 是否写入解纠缠能窗? (强烈推荐启用) [Y/n]: ").strip().lower()

    win_min, win_max, froz_min, froz_max = None, None, None, None
    if use_win not in ['n', 'no']:
        win_str = input(f"  [?] 外能窗范围 dis_win_min dis_win_max [默认: {def_win_min} {def_win_max}]: ").strip()
        if win_str:
            parts = win_str.split()
            win_min, win_max = float(parts[0]), float(parts[1])
        else:
            win_min, win_max = def_win_min, def_win_max

        froz_str = input(f"  [?] 内冻结窗范围 dis_froz_min dis_froz_max [默认: {def_froz_min} {def_froz_max}]: ").strip()
        if froz_str:
            parts = froz_str.split()
            froz_min, froz_max = float(parts[0]), float(parts[1])
        else:
            froz_min, froz_max = def_froz_min, def_froz_max

    # 4. DOS 计算控制参数
    def_dos_emin = round(efermi - 15.0, 2)
    def_dos_emax = round(efermi + 10.0, 2)
    def_dos_spacing = 0.01

    print(f"\n[4/4] Wannier 插值态密度 (DOS) 参数控制:")
    dos_range_in = input(f"  [?] DOS 采样能量范围 dos_emin dos_emax [默认: {def_dos_emin} {def_dos_emax}]: ").strip()
    if dos_range_in:
        parts = dos_range_in.split()
        dos_emin, dos_emax = float(parts[0]), float(parts[1])
    else:
        dos_emin, dos_emax = def_dos_emin, def_dos_emax

    dos_step_in = input(f"  [?] DOS 能量格点步长 dos_spacing (eV) [默认: {def_dos_spacing}]: ").strip()
    dos_spacing = float(dos_step_in) if dos_step_in else def_dos_spacing

    # 5. 组装输出文本
    content = []
    content.append("! ========================================================")
    content.append("! Generated automatically by VASPFLOW dos_90 mode")
    content.append("! ========================================================\n")
    content.append(f"num_wann        = {num_wann}")
    content.append(f"num_bands       = {num_bands}")
    content.append("dis_num_iter    = 1000")
    content.append("num_iter        = 500")
    content.append("iprint          = 2\n")

    if kgrid:
        content.append(f"mp_grid         = {kgrid[0]} {kgrid[1]} {kgrid[2]}\n")

    content.append("! --- Wannier Interpolated DOS Settings ---")
    content.append("dos             = true")
    content.append("dos_project     = true")
    content.append(f"dos_emin        = {dos_emin:.4f}")
    content.append(f"dos_emax        = {dos_emax:.4f}")
    content.append(f"dos_spacing     = {dos_spacing:.4f}\n")

    if win_min is not None and win_max is not None:
        content.append("! --- Disentanglement Window Settings ---")
        content.append(f"dis_win_min     = {win_min:.4f}")
        content.append(f"dis_win_max     = {win_max:.4f}")
    if froz_min is not None and froz_max is not None:
        content.append(f"dis_froz_min    = {froz_min:.4f}")
        content.append(f"dis_froz_max    = {froz_max:.4f}")
    content.append("")

    if lattice:
        content.append("begin unit_cell_cart")
        content.append("Ang")
        for vec in lattice:
            content.append(f"  {vec[0]:14.8f} {vec[1]:14.8f} {vec[2]:14.8f}")
        content.append("end unit_cell_cart\n")

    if projections_block:
        content.append("begin projections")
        for proj in projections_block:
            content.append(f"  {proj}")
        content.append("end projections\n")

    win_text = "\n".join(content)
    with open(win_path, 'w', encoding='utf-8') as f:
        f.write(win_text)

    print(f"\n  [√] 成功写入主配置文件: {win_path.name}")
    return win_text

# =========================================================================
# 3. DOS_90 专属模式 (保持完全解耦独立)
# =========================================================================

def run_dos_90_workflow(args):
    """🚀 VASPFLOW DOS_90 模式：Wannier90 辅助高精插值态密度流水线"""
    target_dir = args[0] if len(args) > 0 else 'dos_90'
    print(f"=== [VASPFLOW MODE: DOS_90] 建立 Wannier90 辅助态密度计算目录: {target_dir} ===")
    tp = Path(target_dir)
    tp.mkdir(exist_ok=True)

    # 1. 拷贝输入输出文件
    for f in ["KPOINTS", "WAVECAR", "CHGCAR", "INCAR", "vasp_slurm.sh", "POTCAR"]:
        if Path(f).exists() and Path(f).stat().st_size > 0:
            shutil.copy2(f, tp / f)

    # 2. 结构文件优先选用 CONTCAR
    source_poscar = None
    if Path("CONTCAR").exists() and Path("CONTCAR").stat().st_size > 0:
        shutil.copy2("CONTCAR", tp / "POSCAR")
        source_poscar = "CONTCAR"
    elif Path("POSCAR").exists() and Path("POSCAR").stat().st_size > 0:
        shutil.copy2("POSCAR", tp / "POSCAR")
        source_poscar = "POSCAR"
    else:
        print("[-] 错误: 当前目录缺失结构文件 (POSCAR/CONTCAR)！")
        sys.exit(1)

    # 3. 稳健解析元素信息
    poscar_res = parse_poscar(source_poscar)
    elements, counts = poscar_res[0], poscar_res[1]
    elem_counts = dict(zip(elements, counts))

    # 4. 解析计算上下文
    efermi, nbands_found = _get_efermi_and_nbands("OUTCAR")
    lattice = _get_lattice_from_poscar(source_poscar)
    kgrid = _get_kgrid_from_kpoints("KPOINTS")
    ispin = _get_ispin_from_incar("INCAR")

    # 5. 交互式生成 wannier90.win 模板
    win_text = _interactive_generate_wannier_win(
        tp / "wannier90.win",
        elem_counts,
        total_nbands=nbands_found,
        efermi=efermi,
        lattice=lattice,
        kgrid=kgrid
    )

    if ispin == 2:
        print("  [*] 检测到自旋极化计算 (ISPIN = 2)，同步生成 wannier90.up.win 与 wannier90.dn.win...")
        with open(tp / "wannier90.up.win", 'w', encoding='utf-8') as f:
            f.write(win_text)
        with open(tp / "wannier90.dn.win", 'w', encoding='utf-8') as f:
            f.write(win_text)

    # 6. 配置 INCAR
    grid = get_fft_grid_from_outcar(".")
    inherited_algo = get_inherited_algo()
    targets = {
        "ICHARG": "11",
        "ALGO": inherited_algo,
        "LWANNIER90": ".TRUE.",
        "LWRITE_UNK": ".FALSE.",
        "LWAVE": ".FALSE.",
        "LCHARG": ".FALSE.",
        "ISYM": "0"
    }
    # LWANNIER90 只负责写出接口文件；真正运行 wannier90（产出 wannier90.dos，
    # 即本流程的目标）需要 LWANNIER90_RUN。旧实现只在 ISPIN=2 时设置，
    # 导致 ISPIN=1 静默不运行 wannier90、dos_90 无产出。
    targets["LWANNIER90_RUN"] = ".TRUE."

    if grid:
        targets.update(grid)

    smart_modify_incar(tp / "INCAR", targets, ["NSW", "ISIF", "IBRION", "EDIFFG"])
    print(f"[√] INCAR 配置已就绪 (LWANNIER90 = .TRUE., ISYM = 0, 继承 ALGO = {inherited_algo})。")

    # 7. 统一使用 TaskSubmitter 派发任务
    TaskSubmitter.submit_job(tp, "vasp_slurm.sh", desc="Wannier90 DOS")