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
from .batch import is_batch_args, _force_flag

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

# dos batch 的归集目录名（与归档包 dos_all_results.tar.gz 同名，目录与压缩包一一对应）
DOS_COLLECT_DIRNAME = "dos_all_results"

# vaspkit 113 的元素级 PDOS 形如 PDOS_<元素>_UP.dat / PDOS_<元素>_DW.dat（ISPIN=1 为 PDOS_<元素>.dat）。
# 下列名字不是元素级 PDOS，必须排除——尤其 MERGED：否则重跑时会把上次的融合产物
# PDOS_TOTAL_MERGED_UP.dat 当成元素 "TOTAL" 再融一遍，矩阵里凭空多出一列。
_PDOS_NOT_ELEMENT = ("MERGED", "USER", "TOTAL", "SUM", "ALL")


def _is_element_pdos(path: Path) -> bool:
    """是否为 vaspkit 的元素级 PDOS 文件（排除自身融合产物与 PDOS_USER 之类）"""
    name = path.name.upper()
    if not name.startswith("PDOS_") or not name.endswith(".DAT"):
        return False
    return not any(tok in name for tok in _PDOS_NOT_ELEMENT)


def _is_spin_pdos(path: Path) -> bool:
    name = path.name.upper()
    return name.endswith("_UP.DAT") or name.endswith("_DW.DAT")


def _vaspkit_pdos_files(dos_dir: Path) -> list:
    """收集 vaspkit 已生成的元素级 PDOS（自旋极化优先 UP/DW 形态，否则非自旋形态）"""
    all_pdos = [p for p in sorted(dos_dir.glob("PDOS_*.dat")) if _is_element_pdos(p)]
    spin = [p for p in all_pdos if _is_spin_pdos(p)]
    return spin if spin else all_pdos


def _has_content(path: Path) -> bool:
    """文件存在且非空（与 batch.py 的 _has_content 同义）"""
    try:
        return path.is_file() and path.stat().st_size > 0
    except OSError:
        return False


def _dos_result_ready(dos_dir: Path) -> tuple:
    """`dos batch` 的幂等判据：DOS 已算完 **且** vaspkit 已产出元素级 PDOS。

    返回 (是否已完成, 原因)。两个条件缺一不可：
      * 只有 DOSCAR 而没 PDOS —— 说明 vaspkit 还没跑过后处理，需要继续（不能跳过）；
      * 只有 PDOS 而没有 DOSCAR —— 目录资产不完整，也不能当"已完成"。
    """
    if not _has_content(dos_dir / "DOSCAR"):
        return False, "dos/DOSCAR 缺失或为空"
    pdos = _vaspkit_pdos_files(dos_dir)
    if not pdos:
        return False, "vaspkit 尚未产出元素级 PDOS"
    return True, f"DOSCAR 与 {len(pdos)} 个 PDOS 文件均已就绪"


def _read_energy_axis(path: Path) -> list:
    """读第 1 列作为公共能量轴"""
    energies = []
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            parts = line.strip().split()
            if not parts or parts[0].startswith('#'):
                continue
            try:
                energies.append(float(parts[0]))
            except ValueError:
                continue
    return energies


def _read_last_column(path: Path) -> list:
    """读最后一列（vaspkit 元素 PDOS 的该元素总量列）"""
    vals = []
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            parts = line.strip().split()
            if not parts or parts[0].startswith('#'):
                continue
            try:
                vals.append(float(parts[-1]))
            except ValueError:
                continue
    return vals


def _element_of(pdos_file: Path) -> str:
    """从 PDOS_<元素>_UP.dat / PDOS_<元素>.dat 里取出元素名"""
    m = re.match(r'PDOS_([A-Za-z]+)', pdos_file.name)
    if m:
        return m.group(1)
    parts = pdos_file.stem.split('_')
    return parts[1] if len(parts) > 1 else pdos_file.stem


def _write_matrix(path: Path, energies: list, columns: list) -> None:
    """写规整矩阵：第 1 列能量，随后每列一个 (列名, 数值序列)"""
    header = "# Energy(eV-Ef)  " + "  ".join([f"{name:<12s}" for name, _ in columns])
    with open(path, 'w', encoding='utf-8') as out_f:
        out_f.write(header + "\n")
        for i, e_val in enumerate(energies):
            row_str = f"{e_val:14.6f}"
            for _, series in columns:
                row_str += f"  {series[i] if i < len(series) else 0.0:12.6f}"
            out_f.write(row_str + "\n")


def _merge_pdos_components(dos_dir: Path, log=None):
    """把各元素 PDOS 融合成**一个**规整矩阵 `PDOS_TOTAL_MERGED.dat`。

    * 自旋极化：同一文件内同时给出 `<元素>_UP` 与 `<元素>_DW` 两套列，
      不再要求用户同时看 UP/DW 两个文件；
      `PDOS_TOTAL_MERGED_UP.dat` / `_DW.dat` 仍会生成，但只作**中间产物**（便于逐通道排查），
      不参与归集。
    * 非自旋：列名就是 `<元素>`。

    返回要归集到 summary 目录的文件列表（现在只有那一个总表）。
    """
    def log_print(msg):
        if log:
            log.write(msg + "\n")
            log.flush()
        else:
            print(msg)

    channels = {}
    for tag in ("UP", "DW"):
        files = [p for p in sorted(dos_dir.glob(f"PDOS_*_{tag}.dat")) if _is_element_pdos(p)]
        if files:
            channels[tag] = files
    if not channels:
        non_spin = [p for p in sorted(dos_dir.glob("PDOS_*.dat"))
                    if _is_element_pdos(p) and not _is_spin_pdos(p)]
        if non_spin:
            channels[""] = non_spin

    if not channels:
        log_print("      [-] 未找到任何元素级 PDOS（PDOS_<元素>_UP/DW.dat），跳过融合。")
        return []

    first = next(iter(channels.values()))[0]
    energies = _read_energy_axis(first)
    if not energies:
        log_print(f"      [-] {first.name} 中没有可用的能量列，跳过融合。")
        return []

    series = {}            # {(元素, 通道): [数值]}
    intermediates = []
    for tag, files in channels.items():
        cols = []
        for pf in files:
            elem = _element_of(pf)
            vals = _read_last_column(pf)
            series[(elem, tag)] = vals
            cols.append((f"{elem}_{tag}" if tag else elem, vals))
        if tag:
            # 中间产物：单通道矩阵（便于逐个自旋排查，不参与归集）
            inter = dos_dir / f"PDOS_TOTAL_MERGED_{tag}.dat"
            _write_matrix(inter, energies, cols)
            intermediates.append(inter)

    # 总表：UP 的全部元素列，紧跟 DW 的全部元素列，共用同一条能量轴
    combined_cols = []
    for tag in ("UP", "DW", ""):
        for elem in sorted({e for (e, t) in series if t == tag}):
            combined_cols.append((f"{elem}_{tag}" if tag else elem, series[(elem, tag)]))

    combined = dos_dir / "PDOS_TOTAL_MERGED.dat"
    _write_matrix(combined, energies, combined_cols)

    log_print(f"      [√] 成功生成总 PDOS 融合矩阵: {combined.name} "
              f"({len(energies)} 行 × {len(combined_cols)} 列: "
              f"{', '.join(name for name, _ in combined_cols)})")
    if intermediates:
        log_print(f"      [·] 单自旋中间矩阵（不归集）: {', '.join(p.name for p in intermediates)}")
    return [combined]


def execute_dos_post_processing(dos_dir: Path, target_summary_dir: Path, log=None, force: bool = False):
    """在已算完的 dos 目录下做（幂等的）后处理与归集。

    流程：vaspkit 113/211 产出元素级 PDOS 与能带数据 → 融合总 PDOS →
    把「能带 4 件套 + 合并总表 + vaspkit 元素级 PDOS」复制到 summary 目录。
    原始 dos/ 目录完整保留。

    幂等：目标产物（元素级 PDOS 与 BAND.dat）都在时**不再调用 vaspkit**，
    重跑 batch 只做融合与复制；`force=True` 可强制重跑 vaspkit。
    """
    def log_print(msg):
        if log:
            log.write(msg + "\n")
            log.flush()
        else:
            print(msg)

    need_vaspkit = force or not _vaspkit_pdos_files(dos_dir) or not _has_content(dos_dir / "BAND.dat")
    if need_vaspkit:
        if shutil.which("vaspkit") is None:
            # 离线/未装 vaspkit 时不假装成功：跳过外部程序，仍做已有产物的融合与归集
            log_print("[!] 未检测到 vaspkit 可执行文件，跳过 113/211；只做已有产物的融合与归集。")
        else:
            log_print(f"[*] 正在目录 [{dos_dir.resolve()}] 激活 VASPKIT 全自动数据提取流...")
            subprocess.run(['vaspkit'], cwd=dos_dir, input="11\n113\n", text=True, capture_output=True)
            subprocess.run(['vaspkit'], cwd=dos_dir, input="21\n211\n", text=True, capture_output=True)
    else:
        log_print("[·] 元素级 PDOS 与 BAND.dat 已存在，跳过 vaspkit 调用（--force 可强制重跑）。")

    # 融合成单个总 PDOS 矩阵
    merged_pdos_files = _merge_pdos_components(dos_dir, log=log)

    # 归集清单：能带 4 件套 + 合并总表 + vaspkit 元素级 PDOS（PDOS_<元素>_UP/DW.dat）
    core_files = ["BAND.dat", "BAND_GAP", "KLABELS", "KLINES.dat"]
    carry = [dos_dir / f for f in core_files if _has_content(dos_dir / f)]
    carry += [p for p in merged_pdos_files if _has_content(p)]
    carry += _vaspkit_pdos_files(dos_dir)

    target_summary_dir.mkdir(parents=True, exist_ok=True)
    got = []
    for tf in carry:
        try:
            shutil.copy2(tf, target_summary_dir / tf.name)
            got.append(tf.name)
        except Exception as e:
            log_print(f"  [-] 复制 {tf.name} 失败: {e!r}")
    log_print(f"  [√] 已归集 {len(got)} 个文件至: {target_summary_dir.resolve()}")
    log_print(f"  [√] 子体系计算资产完好保留于: {dos_dir.resolve()}")
    return got


def _collect_single_dos_result(calc_dir: Path, target_dir_name: str, collect_dir: Path, log=None):
    """把一个"已算完且已出 PDOS"的子目录**直接归集**（不提交任何作业）"""
    return execute_dos_post_processing(calc_dir / target_dir_name, collect_dir / calc_dir.name, log=log)


def _archive_dos_collect_dir(container: Path, collect_name: str, log) -> None:
    """把 <容器>/<collect_name> 打包为 dos_all_results.tar.gz。

    刻意**不删除**归集目录：批量结果常需要逐个目录回看（尤其元素级 PDOS 与总表），
    删掉就只能翻压缩包。需要清理时手动删即可。
    """
    tar_name = "dos_all_results.tar.gz"
    has_pigz = shutil.which("pigz") is not None
    try:
        cmd = (["tar", "-I", "pigz", "-cf", tar_name, collect_name] if has_pigz
               else ["tar", "-czf", tar_name, collect_name])
        res = subprocess.run(cmd, cwd=container, capture_output=True, text=True)
        if res.returncode == 0:
            log.write(f"[√] 归档打包成功: {tar_name}（归集目录 {collect_name}/ 保留，便于逐个回看）\n")
        else:
            log.write(f"[-] 打包失败: {(res.stderr or '').strip()}，保留 {collect_name}/\n")
    except Exception as e:
        log.write(f"[-] 归档异常 ({e!r})，保留 {collect_name}/\n")
    log.flush()

# =========================================================================
# 后台守护进程（监听 Slurm 队列并在完结时触发自动流水线）
# =========================================================================

def _daemon_dos_listener(base_container_dir: Path, target_folder_name: str, job_records: list, log_file_path: Path,
                         collect_dir_name: str = DOS_COLLECT_DIRNAME):
    """
    后台独立轮询 Slurm 队列：
    - 任务完成一个，立即做后处理并把「能带 4 件套 + 合并总表 + 元素级 PDOS」
      归集到 <容器>/<collect_dir_name>/<子目录名>/
    - 全部完成后把 <容器>/<collect_dir_name> 打包为 dos_all_results.tar.gz（**保留**该目录）

    collect_dir_name 必须与作业工作目录区分开：单目录模式下两者若同名，
    归档时就可能动到刚算完的 dos/（含原始 DOSCAR/OUTCAR/CHGCAR/WAVECAR）。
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
                    if _has_content(dos_dir / "DOSCAR"):
                        sub_target_dir = master_dos_dir / calc_dir.name
                        execute_dos_post_processing(dos_dir, sub_target_dir, log=log)
                    else:
                        log.write(f"    [-] 警告: {calc_dir.name}/{target_folder_name} 未检测到有效 DOSCAR，可能计算异常中止！\n")
                    log.flush()
            pending_jobs = still_active

        # 所有任务完工后：打包归集目录（保留，便于逐个回看）
        log.write(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] [*] 所有子目录任务均已处理完毕！开始执行 {collect_dir_name}/ 总归档打包...\n")
        log.flush()
        _archive_dos_collect_dir(base_container_dir, collect_dir_name, log)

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
    if shutil.which("vaspkit") is not None:
        subprocess.run(['vaspkit'], cwd=tp, input="03\n302\n", text=True, capture_output=True)
        if (tp / "KPATH.in").exists():
            shutil.move(tp / "KPATH.in", tp / "KPOINTS")
    else:
        print("  [!] 未检测到 vaspkit，跳过高密 DOS K 网格生成（沿用母版 KPOINTS）。")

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


def _run_dos_batch(container: Path, target_dir_name='dos', explicit=False, force=False):
    """在 <container> 下扫描已收敛子目录，逐个提交 DOS，算完后归集并打包。

    **幂等**：若某子目录的 `<子目录>/dos/` 已算完（DOSCAR 非空）**且** vaspkit 已产出
    元素级 PDOS，则**不再提交作业**，直接做后处理与归集（`--force` 可强制重算）。
    与 `bader batch` / `elf batch` 的幂等语义一致，所以"补算缺的几个 + 重新归集"再跑一次即可。

    explicit=True 来自 `dos batch [目录名]`（容器已解析好、打印容器路径）；
    explicit=False 为历史就地模式（当前目录当容器）。
    归集目录用 <容器>/dos_all_results/，与各子目录内的作业工作目录分开。
    """
    collect_name = DOS_COLLECT_DIRNAME
    cname = container.resolve().name or str(container.resolve())

    if explicit:
        print(f"=== [VASPFLOW MODE: DOS BATCH] 批量容器: {container.resolve()} ===")
    else:
        print("=== [VASPFLOW MODE: DOS] 未检测到当前目录完整自洽资产，启动高通量完成态巡检 ===")

    all_sub_dirs = [d for d in container.iterdir()
                    if d.is_dir() and not d.name.startswith(".")
                    and d.name not in (target_dir_name, collect_name,
                                       f"{collect_name}_collected", "dos_collected")]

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

    # ---- 幂等分类：已完成（跳过计算，只归集） vs 待计算（提交作业）----
    pre_done, todo = [], []
    for d in ready_dirs:
        ok, why = _dos_result_ready(d / target_dir_name)
        if ok and not force:
            pre_done.append((d, why))
        else:
            todo.append((d, why if not ok else "已有完整结果（--force 强制重算）"))

    print(f"    • 已完成 DOS 且已出 PDOS（跳过计算，只归集）: {len(pre_done)} 个")
    print(f"    • 待提交计算                              : {len(todo)} 个")

    print("\n[√] 以下已就绪子目录将按扣除原子数升序处理:")
    status_map = {id(d): "复用" for d, _ in pre_done}
    status_map.update({id(d): "待算" for d, _ in todo})
    for idx, d in enumerate(ready_dirs, 1):
        del_num = _extract_del_count(d.name)
        del_tag = f"扣除 {del_num} 个原子" if del_num != 999999 else "默认次序"
        print(f"  [{idx:2d}] {d.name:<22s} ({del_tag})  [{status_map.get(id(d), '')}]")

    if not todo:
        print("\n[*] 全部子目录均已完成，本次不提交任何作业，只做后处理与归集。")

    print("-" * 80)
    confirm = input(f"[?] 确认处理上述 {len(ready_dirs)} 个子目录"
                    f"（待提交 {len(todo)} 个，已完成只归集 {len(pre_done)} 个），"
                    f"汇总至 {cname}/{collect_name}/ ? [Y/n]: "
                    ).strip().lower()
    if confirm in ['n', 'no']:
        print("[-] 操作已取消。")
        return

    # ---- 已完成的子目录：直接归集，不提交、不等待 ----
    collect_dir = container / collect_name
    collected = []
    if pre_done:
        print(f"\n[=] 以下 {len(pre_done)} 个子目录已完成计算，跳过提交，直接归集:")
        for d, why in pre_done:
            print(f"\n  ♻️  {d.name}/ ({why})")
            try:
                got = _collect_single_dos_result(d, target_dir_name, collect_dir)
                collected.append((d, got))
                print(f"      [√] 已归集 {len(got)} 个文件 -> {collect_name}/{d.name}/")
            except Exception as e:
                print(f"      [-] 归集失败: {e!r}")

    # ---- 待计算的子目录：正常提交 ----
    job_records = []
    if todo:
        print("\n🚀 开始按次序流水线创建并提交 DOS 计算任务...")
        for d, why in todo:
            del_num = _extract_del_count(d.name)
            print(f"\n  ⚙️  正在处理: {d.name}/ (del: {del_num}) -> {d.name}/{target_dir_name}/")
            if force:
                print(f"      [!] --force 生效: {why}")
            jid = _execute_single_dos(d, target_dir_name)
            if jid:
                job_records.append((d, jid))

    if not job_records:
        # 没有待等待的作业：已完成的就地收尾（打包，但保留归集目录）
        if collected:
            print(f"\n[*] 本次无待提交作业；已完成 {len(collected)} 个子目录的归集。")
            if TaskSubmitter.SUBMIT_ENABLED:
                log_file_path = container / "dos_batch_daemon.log"
                with open(log_file_path, "a", encoding="utf-8") as log:
                    log.write(f"\n=== DOS 批量就地归集 ({time.strftime('%Y-%m-%d %H:%M:%S')}) ===\n")
                    for c_dir, got in collected:
                        log.write(f"已复用: {c_dir.name:<24s} -> {len(got)} 个文件\n")
                    _archive_dos_collect_dir(container, collect_name, log)
                print(f"[√] 归集目录: {collect_dir.resolve()}")
            else:
                print(f"[~] --no-submit 演练模式：跳过归档打包，归集目录保留在 {collect_dir.resolve()}")
        else:
            print("[-] 提示: 没有任务被成功提交，也没有已完成可归集的子目录。")
        return

    log_file_path = container / "dos_batch_daemon.log"
    with open(log_file_path, "w", encoding="utf-8") as log:
        log.write(f"=== DOS 批量监听初始化 ({time.strftime('%Y-%m-%d %H:%M:%S')}) ===\n")
        for c_dir, got in collected:
            log.write(f"已复用: {c_dir.name:<24s} -> {len(got)} 个文件（未提交作业）\n")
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
    force = _force_flag(args)

    if is_batch_args(args):
        container = _resolve_dos_container(args[1:])
        if container is None:
            return
        return _run_dos_batch(container, target_dir_name='dos', explicit=True, force=force)

    base_dir = Path(".")
    target_dir_name = next((a for a in args if not str(a).startswith("-")), 'dos')

    # -------------------------------------------------------------
    # 模式 A: 当前目录本身就是已收敛的单点计算目录
    # -------------------------------------------------------------
    is_finished_current, _ = _is_calc_finished(base_dir)
    if is_finished_current:
        collect_name = f"{target_dir_name}_collected"

        # 幂等：DOS 已算完且 vaspkit 已出 PDOS -> 不重算、不提交，只归集
        ready, why = _dos_result_ready(base_dir / target_dir_name)
        if ready and not force:
            print(f"=== [VASPFLOW MODE: DOS] ./{target_dir_name}/ 已完成计算（{why}）===")
            print("  [=] 跳过计算与提交，只做后处理与归集。")
            got = execute_dos_post_processing(base_dir / target_dir_name, base_dir / collect_name)
            print(f"  [√] 已归集 {len(got)} 个文件 -> ./{collect_name}/")
            return

        print(f"=== [VASPFLOW MODE: DOS] 当前目录自洽已完成: 建立态密度计算子目录 ./{target_dir_name} ===")
        print("  [*] 正在调用 vaspkit 生成高密 DOS K 网格...")
        jid = _execute_single_dos(base_dir, target_dir_name)
        if jid:
            log_file = base_dir / "dos_daemon.log"
            # 收纳目录必须与作业工作目录(dos/)分离，避免归档/清理误伤原始产物。
            print(f"  [*] 归档收纳目录: ./{collect_name}/ （作业工作目录 ./{target_dir_name}/ 及原始 DOSCAR 将完整保留）")
            TaskSubmitter.daemonize(_daemon_dos_listener, base_dir, target_dir_name, [(base_dir, jid)],
                                    log_file=log_file, collect_dir_name=collect_name)
        return

    # -------------------------------------------------------------
    # 模式 B: 当前为母容器目录（历史行为：当前目录即容器）
    # -------------------------------------------------------------
    _run_dos_batch(base_dir, target_dir_name, explicit=False, force=force)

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