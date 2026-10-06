# -*- coding: utf-8 -*-
"""VASPFLOW 通用批量电子结构后处理引擎

支持四个命令的 batch 子模式（容器 = 当前目录，例如 defect/）：

    python vaspflow.py bader      batch   本地顺序跑 bader 引擎
    python vaspflow.py bader_vtst batch   sbatch LAECHG 自洽 -> chgsum.pl + bader
    python vaspflow.py elf        batch   sbatch LELF 静态 -> ELFCAR
    python vaspflow.py chgspin    batch   纯本地解析 CHGCAR -> CHGCARspin

统一流程：
    1. 扫描容器目录下的子计算目录，逐个做"就绪检查"，缺关键资产直接跳过并报告
    2. 部署/提交：提交型（bader_vtst / elf）先并发提交全部作业；本地型（bader /
       chgspin）在后台守护进程内顺序执行
    3. 后台守护等待全部作业离开队列
    4. 归集产物到 <容器>/<collect>/<子目录名>/（必须分子目录：各目录产物同名）
    5. bader / bader_vtst 额外汇总 ZVAL-CHARGE 大表（第一行=列名，第一列=元素）
    6. 打包 <collect>_results.tar.gz 并删除 <collect>/ 临时归集目录
"""
import os
import re
import sys
import time
import shutil
import subprocess
from pathlib import Path

from ui import TaskSubmitter, job_is_running
from core import parse_poscar


# =========================================================================
# 基础工具
# =========================================================================

def _has_content(p: Path) -> bool:
    return p.exists() and p.stat().st_size > 0


def _del_sort_key(name: str):
    """按扣除原子数升序排列（del1 / del_1 / del-1 -> 1），无标记的按名称字母序排最后"""
    m = re.search(r'del[_-]?(\d+)', name, re.IGNORECASE)
    return (int(m.group(1)) if m else 999999, name)


def is_batch_args(args) -> bool:
    """判断是否为 batch 子模式调用"""
    return bool(args) and str(args[0]).strip().lower() == 'batch'


def _resolve_container(args=None):
    """确定批量容器目录。

    优先使用显式参数 `batch <容器路径>`；否则若当前目录下存在 defect/ 子目录，
    自动进入 defect/。这样 `python vaspflow.py bader batch` 既可以在 defect/
    内部执行，也可以在 defect/ 同级执行——后者尤其重要，因为同级还放着
    bader/、elf/ 这些"满钠参考态"结果目录，它们里面同样有 CHGCAR/WAVECAR，
    若把当前目录当容器就会被误当成待处理子目录。

    一律返回绝对路径：守护进程 fork 之后 cwd 不保证仍与调用点一致，
    内部还会对每个子目录 os.chdir()，相对路径会在这种来回切换中变味。
    """
    if args:
        # 允许 `batch <文件夹> --label=Na18_del0`，所以先跳过 -- 开头的选项
        cand = next((a for a in args if not str(a).startswith("-")), None)
    else:
        cand = None
    if cand is not None:
        p = Path(cand)
        if p.is_dir():
            return p.resolve()
        print(f"[-] 指定的批量容器目录不存在: {p}")
        return None
    cwd = Path(".").resolve()
    defect = cwd / "defect"
    if defect.is_dir():
        print("[*] 检测到 ./defect/ 子目录，自动以其为批量容器（满钠参考态取其同级的 bader/）。")
        return defect
    return cwd


def scan_ready_dirs(container: Path, checker, exclude=()):
    """扫描容器下的一级子目录，返回 (ready, skipped)。

    checker(dir) -> (bool, reason)；skipped 元素为 (dir, reason)。
    """
    ready, skipped = [], []
    for d in sorted(container.iterdir(), key=lambda p: _del_sort_key(p.name)):
        if not d.is_dir() or d.name.startswith('.') or d.name in exclude:
            continue
        try:
            ok, reason = checker(d)
        except Exception as e:
            ok, reason = False, f"检查异常 ({e!r})"
        (ready if ok else skipped).append((d, reason))
    return ready, skipped


def _print_scan_summary(container: Path, ready, skipped, required_desc: str):
    print(f"\n[+] 批量容器: {container.resolve()}")
    print(f"    • 就绪目录 (Ready)  : {len(ready)} 个")
    print(f"    • 跳过目录 (Skipped): {len(skipped)} 个")
    if ready:
        names = ", ".join(d.name for d, _ in ready)
        print(f"    • 就绪清单: {names}")
    for d, reason in skipped:
        print(f"    [-] 跳过 {d.name}: {reason}")
    if not ready:
        print(f"\n[-] 提示: 未发现任何满足条件的子目录（需要 {required_desc}），流程中止。")


def _collect_artifacts(sub_dir: Path, calc_dir: Path, collect_dir: Path, sub_name: str,
                       artifacts, move: bool, log):
    """把 calc_dir 下的 artifacts 归集到 collect_dir/<sub_name>/"""
    target = collect_dir / sub_name
    got = []
    for rel in artifacts:
        src = calc_dir / rel
        if not _has_content(src):
            continue
        target.mkdir(parents=True, exist_ok=True)
        dst = target / src.name
        try:
            if move:
                shutil.move(str(src), str(dst))
            else:
                shutil.copy2(src, dst)
            got.append(src.name)
        except Exception as e:
            log.write(f"    [-] 归集 {src.name} 失败: {e!r}\n")
    return got


def _archive_and_cleanup(container: Path, collect_name: str, log):
    """打包 <collect_name>/ 为 <collect_name>_results.tar.gz，成功后删除该目录"""
    collect_dir = container / collect_name
    tar_name = f"{collect_name}_results.tar.gz"
    has_pigz = shutil.which("pigz") is not None
    try:
        cmd = (["tar", "-I", "pigz", "-cf", tar_name, collect_name] if has_pigz
               else ["tar", "-czf", tar_name, collect_name])
        res = subprocess.run(cmd, cwd=container, capture_output=True, text=True)
        if res.returncode == 0:
            shutil.rmtree(collect_dir, ignore_errors=True)
            if collect_dir.exists():
                # 例如目录里混进了只读文件；此时绝不能谎报"已删除"
                log.write(f"[√] 归档打包成功: {tar_name}\n")
                log.write(f"[!] 提示: {collect_name}/ 未能完全删除（可能含只读文件），请手动清理。\n")
            else:
                log.write(f"[√] 归档打包成功: {tar_name}，已删除临时归集目录 {collect_name}/\n")
        else:
            log.write(f"[-] 打包失败: {(res.stderr or '').strip()}，保留 {collect_name}/\n")
    except Exception as e:
        log.write(f"[-] 归档异常 ({e!r})，保留 {collect_name}/\n")
    log.flush()


# =========================================================================
# ZVAL-CHARGE 汇总大表（bader / bader_vtst）
# =========================================================================

def read_bader_out(path: Path):
    """读取 bader.out，返回 [(element, ZVAL-CHARGE), ...]（数据行第 6 列）"""
    rows = []
    if not _has_content(path):
        return rows
    try:
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                parts = line.split()
                if len(parts) < 7 or parts[0].upper() == 'ELEMENT':
                    continue
                try:
                    rows.append((parts[0], float(parts[6])))
                except ValueError:
                    continue
    except Exception:
        pass
    return rows


# 电池/缺陷化学里最常见的可迁移物种，作为判定缺陷元素时的启发式回退
_ALKALI_METALS = ("Li", "Na", "K", "Rb", "Cs", "Fr")


def _detect_defect_element(container: Path, elements, counts, log=None):
    """判定"缺陷元素"——即满钠列名里应该用哪个元素。

    绝不用"第一个元素"拍脑袋：POSCAR 的元素顺序由 POTCAR 拼接顺序决定。
    典型 NVP 是 `O Na P V / 72 18 18 12`，第一个元素是 O，而真正被逐步扣除
    的缺陷元素是 Na。依次尝试三步，并把命中依据写进日志：
      1. 容器下子目录的命名（与元素表做最长匹配，`Na15_del1` -> Na）
      2. 与子目录内 POSCAR/CONTCAR 的计数比对（计数减少的那个元素）
      3. CONTCAR 中的碱金属（Li/Na/K/Rb/Cs）
      4. 都判不出来才回退第一个元素，并明确告警
    """
    def _say(msg):
        if log:
            log.write(msg + "\n")

    try:
        subs = [d for d in sorted(container.iterdir())
                if d.is_dir() and not d.name.startswith('.')]
    except Exception:
        subs = []

    # 依据 1：子目录命名
    votes = {}
    for d in subs:
        for el in sorted(elements, key=len, reverse=True):
            if re.search(rf"(?<![A-Za-z]){re.escape(el)}(?=\d|_|-|$)", d.name, re.IGNORECASE):
                votes[el] = votes.get(el, 0) + 1
                break
    if len(votes) == 1:
        el = next(iter(votes))
        _say(f"[√] 缺陷元素判定: {el}（依据子目录命名，{votes[el]} 个目录提到它）")
        return el
    if len(votes) > 1:
        _say(f"[-] 子目录命名指向多个元素 {votes}，改用结构比对判定。")

    # 依据 2：与子目录结构比对
    drops = {}
    for d in subs:
        for fname in ("POSCAR", "CONTCAR"):
            p = d / fname
            if not _has_content(p):
                continue
            try:
                e2, c2, *_ = parse_poscar(p)
            except Exception:
                break
            if list(e2) == list(elements) and len(c2) == len(counts):
                for el, c_full, c_sub in zip(elements, counts, c2):
                    if c_sub < c_full:
                        drops[el] = drops.get(el, 0) + (c_full - c_sub)
            break
    if drops:
        el = max(drops, key=lambda k: drops[k])
        _say(f"[√] 缺陷元素判定: {el}（依据与子目录结构比对，累计减少 {drops[el]} 个原子）")
        return el

    # 依据 3：碱金属
    for el in elements:
        if str(el).strip().capitalize() in _ALKALI_METALS:
            _say(f"[√] 缺陷元素判定: {el}（CONTCAR 中的碱金属，启发式回退）")
            return el

    # 依据 4：兜底
    el = elements[0]
    _say(f"[!] 警告: 无法从子目录命名或结构比对判定缺陷元素，回退为 CONTCAR 第一个元素 "
         f"{el}；若与实际不符，请用 --label=<列名> 显式指定。")
    return el


def _infer_label_from_names(container: Path, elements, log=None):
    """从子目录命名反推满钠列名：`Na15_del1` -> `Na16_del0`（15 + 1 = 16）。

    优先用这条路径，是为了让满钠列与各缺陷列处在**同一个数字体系**里
    （CONTCAR 里 Na 的绝对个数未必等于子目录命名所用的基准）。
    同一批目录若给出一致的满钠计数（Na15_del1 -> 16 且 Na14_del2 -> 16），
    说明体系自洽，直接采用；不一致时取最大值（满钠态原子最多）并告警。
    """
    def _say(msg):
        if log:
            log.write(msg + "\n")

    pat = re.compile(r"([A-Z][a-z]?)\s*(\d+)\s*[_-]?\s*del[_-]?\s*(\d+)", re.IGNORECASE)
    try:
        subs = [d for d in sorted(container.iterdir())
                if d.is_dir() and not d.name.startswith('.')]
    except Exception:
        subs = []

    known = [str(e) for e in (elements or [])]
    found = {}      # 元素 -> {满钠计数: 出现次数}
    for d in subs:
        m = pat.search(d.name)
        if not m:
            continue
        raw_el, n, k = m.group(1), int(m.group(2)), int(m.group(3))
        el = next((e for e in known if e.lower() == raw_el.lower()), None)
        if el is None:
            if known:
                # 名字里的元素不在结构里，多半是误匹配（如 siteA1_del2），跳过
                continue
            el = raw_el.strip().capitalize()
        found.setdefault(el, {})
        full = n + k
        found[el][full] = found[el].get(full, 0) + 1

    if not found:
        return None

    el = max(found, key=lambda e: sum(found[e].values()))
    cand = found[el]
    full = max(cand, key=lambda v: (cand[v], v))
    if len(cand) > 1:
        _say(f"[!] 提示: {el} 的子目录命名给出的满钠计数不一致 {sorted(cand)}，"
             f"取最大值 {full}；如不合意请用 --label=<列名> 指定。")
    label = f"{el}{full}_del0"
    _say(f"[√] 满钠列名 = {label}（依据子目录命名反推：名字中的 {el} 计数 + 扣除数 = {full}）")
    return label


def full_state_label(container: Path, log=None, override=None):
    """满钠参考态列的列名，例如 `Na16_del0`。

    优先从子目录命名反推（保证与各缺陷列同一数字体系）；反推不出来时，
    退回"元素由实际内容判定 + 原子数取容器同级 CONTCAR/POSCAR"。
    """
    if override:
        if log:
            log.write(f"[√] 满钠列名由 --label 显式指定: {override}\n")
        return override

    parent = container.resolve().parent
    elements, counts = None, None
    for fname in ("CONTCAR", "POSCAR"):
        p = parent / fname
        if not _has_content(p):
            continue
        try:
            e_i, c_i, *_ = parse_poscar(p)
        except Exception as e:
            if log:
                log.write(f"[-] 解析 {fname} 失败 ({e!r})，尝试下一个候选\n")
            continue
        if e_i and c_i:
            elements, counts = e_i, c_i
            if log:
                log.write(f"[*] 满钠态结构 {p}: 元素 {list(elements)} / 计数 {list(counts)}\n")
            break

    # 依据 A（首选）：跟随子目录的数字体系
    lbl = _infer_label_from_names(container, elements, log)
    if lbl:
        return lbl

    # 依据 B：CONTCAR 计数 + 元素分级判定
    if elements and counts:
        el = _detect_defect_element(container, elements, counts, log)
        cnt = next((c for e_i, c in zip(elements, counts) if e_i == el), None)
        if cnt is not None:
            label = f"{el}{cnt}_del0"
            if log:
                log.write(f"[√] 满钠列名 = {label}"
                          f"（子目录命名无法反推，改用 CONTCAR 中 {el} 的原子数 {cnt}）\n")
            return label

    if log:
        log.write("[-] 未能判定满钠列名（子目录命名无 delN 体系且同级无 CONTCAR/POSCAR），回退为目录名。\n")
    return None


def _label_override(args):
    """从 `--label=<列名>` 取显式指定的满钠列名"""
    for a in (args or []):
        s = str(a)
        if s.startswith("--label="):
            return s.split("=", 1)[1].strip() or None
    return None


def find_reference_bader_out(container: Path, collect_name: str):
    """满钠参考态的 bader.out：位于容器同级的 <collect_name>/ 下（如 defect 同级）"""
    parent = container.resolve().parent
    for cand in (parent / collect_name / "bader.out", parent / "bader.out"):
        if _has_content(cand):
            return cand
    return None


def write_zval_charge_matrix(collect_dir: Path, sub_entries, ref_path, log, ref_label=None):
    """写出 ZVAL-CHARGE 汇总大表。

    布局（按用户约定）：
      第一行 = 列名（第二列起依次为"满钠参考态"与各个扣除数递增的子目录）
      第一列 = 元素符号，其后每行一个原子
      行列长不一致的补空白
    满钠列的列名优先用 ref_label（由 CONTCAR/POSCAR 推出的 Na16_del0 形式）。
    """
    columns = []
    if ref_path is not None:
        ref_rows = read_bader_out(ref_path)
        if ref_rows:
            label = ref_label or ref_path.parent.parent.name or ref_path.parent.name or "FULL"
            columns.append((label, ref_rows))
            log.write(f"[√] 已载入满钠参考态: {ref_path} ({len(ref_rows)} 个原子, 列名 {label})\n")
        else:
            log.write(f"[-] 参考态 {ref_path} 无法解析出 ZVAL-CHARGE 列，汇总表不含满钠列。\n")
    else:
        log.write("[-] 未在容器同级找到满钠参考态 bader.out，汇总表不含满钠列。\n")

    for sub_name, p in sub_entries:
        rows = read_bader_out(p)
        if rows:
            columns.append((sub_name, rows))
        else:
            log.write(f"[-] {sub_name} 的 bader.out 无法解析，跳过该列。\n")

    if not columns:
        log.write("[-] 没有任何可用的 bader.out，跳过 ZVAL-CHARGE 汇总。\n")
        return None

    n_rows = max(len(rows) for _, rows in columns)
    elem_source = columns[0][1]

    header = f"{'ELEMENT':<10s}" + "".join(f"{name:>18s}" for name, _ in columns)
    lines = [header, "-" * len(header)]
    for i in range(n_rows):
        el = elem_source[i][0] if i < len(elem_source) else ""
        cells = "".join((f"{rows[i][1]:>18.6f}" if i < len(rows) else f"{'':>18s}")
                        for _, rows in columns)
        lines.append(f"{el:<10s}{cells}")

    out_path = collect_dir / "bader_ZVAL_CHARGE.dat"
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write("\n".join(lines) + "\n")
    log.write(f"[√] ZVAL-CHARGE 汇总大表已导出: {out_path} "
              f"({n_rows} 行 × {len(columns)} 列计算)\n")
    return out_path


# =========================================================================
# 守护进程：本地型（bader / chgspin）
# =========================================================================

def _daemon_local_loop(container: Path, collect_name: str, plan, worker_kind: str,
                       artifacts, collect_subdir, move: bool, need_zval: bool,
                       log_file_path: Path, label_override=None):
    """在后台守护进程内顺序执行每个子目录的本地后处理，然后归集/打包"""
    origin = Path.cwd()
    with open(log_file_path, "a", encoding="utf-8") as log:
        log.write(f"\n{'=' * 85}\n")
        log.write(f"⏱️  [{collect_name.upper()} 批量守护进程已激活] PID: {os.getpid()}\n")
        log.write(f"    待处理目录: {', '.join(name for name, _ in plan)}\n")
        log.write(f"{'=' * 85}\n")
        log.flush()

        collect_dir = container / collect_name
        collect_dir.mkdir(exist_ok=True)
        collected = []

        for sub_name, sub_dir in plan:
            log.write(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] [>>>] 处理 {sub_name} ...\n")
            log.flush()
            try:
                os.chdir(sub_dir)
                if worker_kind == 'bader':
                    from .bader import run_bader_workflow
                    run_bader_workflow([])
                elif worker_kind == 'chgspin':
                    from .esc_core import run_chgspin
                    run_chgspin([])
            except (Exception, SystemExit) as e:
                # core.parse_poscar / run_bader_workflow 用 sys.exit 报错，
                # SystemExit 不属于 Exception，必须一并捕获，否则单个目录失败会杀掉守护进程
                log.write(f"    [-] {sub_name} 执行失败: {e!r}\n")
            finally:
                os.chdir(origin)
            log.flush()

            calc_dir = (sub_dir / collect_subdir) if collect_subdir else sub_dir
            got = _collect_artifacts(sub_dir, calc_dir, collect_dir, sub_name, artifacts, move, log)
            if got:
                collected.append((sub_name, calc_dir))
                log.write(f"    [√] {sub_name}: 已归集 {', '.join(got)}\n")
            else:
                log.write(f"    [-] {sub_name}: 未产出可归集文件\n")
            log.flush()

        if need_zval:
            ref = find_reference_bader_out(container, collect_name)
            # 必须从归集目录读：move 语义下原始 calc_dir 里的 bader.out 已经被移走，
            # 若仍按 calc_dir 定位会读不到文件、导致汇总表只剩满钠一列。
            entries = [(n, (collect_dir / n / Path(artifacts[0]).name)) for n, _ in collected]
            write_zval_charge_matrix(collect_dir, entries, ref, log,
                                     ref_label=full_state_label(container, log,
                                                                override=label_override))

        _archive_and_cleanup(container, collect_name, log)
        log.write(f"\n🎉 {collect_name} 批量流水线完结，守护进程退出。\n")
        log.flush()


# =========================================================================
# 守护进程：提交型（bader_vtst / elf）
# =========================================================================

def _daemon_slurm_loop(container: Path, collect_name: str, jobs, artifacts,
                       collect_subdir: str, move: bool, need_zval: bool,
                       worker_kind: str, log_file_path: Path, label_override=None):
    """后台守护：轮询 Slurm，全部结束后逐个后处理 + 归集 + 打包"""
    origin = Path.cwd()
    with open(log_file_path, "a", encoding="utf-8") as log:
        log.write(f"\n{'=' * 85}\n")
        log.write(f"⏱️  [{collect_name.upper()} 批量守护进程已激活] PID: {os.getpid()}\n")
        log.write(f"    作业清单: {', '.join(f'{n}(Job {j})' for n, _, j in jobs)}\n")
        log.write(f"{'=' * 85}\n")
        log.flush()

        collect_dir = container / collect_name
        collect_dir.mkdir(exist_ok=True)
        collected = []

        def _handle(sub_name, sub_dir):
            os.chdir(origin)
            try:
                os.chdir(sub_dir)
                if worker_kind == 'bader_vtst':
                    from .bader import finalize_vtst_bader
                    finalize_vtst_bader(sub_dir / collect_subdir, sub_dir)
            except (Exception, SystemExit) as e:
                log.write(f"    [-] {sub_name} 后处理失败: {e!r}\n")
            finally:
                os.chdir(origin)
            log.flush()

            calc_dir = sub_dir / collect_subdir
            got = _collect_artifacts(sub_dir, calc_dir, collect_dir, sub_name, artifacts, move, log)
            if got:
                collected.append((sub_name, calc_dir))
                log.write(f"    [√] {sub_name}: 已归集 {', '.join(got)}\n")
            else:
                log.write(f"    [-] {sub_name}: 未产出可归集文件\n")
            log.flush()

        # 没有作业的任务（例如 AECCAR 已存在）立即收尾
        pending = []
        for sub_name, sub_dir, jid in jobs:
            if jid:
                pending.append((sub_name, sub_dir, jid))
            else:
                log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {sub_name}: 无待等待作业，直接收尾\n")
                _handle(sub_name, sub_dir)

        while pending:
            time.sleep(20)
            still = []
            for sub_name, sub_dir, jid in pending:
                if job_is_running(jid):
                    still.append((sub_name, sub_dir, jid))
                else:
                    log.write(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] [√] {sub_name} (Job {jid}) 已离开队列\n")
                    _handle(sub_name, sub_dir)
            pending = still

        if need_zval:
            ref = find_reference_bader_out(container, collect_name)
            # 必须从归集目录读：move 语义下原始 calc_dir 里的 bader.out 已经被移走，
            # 若仍按 calc_dir 定位会读不到文件、导致汇总表只剩满钠一列。
            entries = [(n, (collect_dir / n / Path(artifacts[0]).name)) for n, _ in collected]
            write_zval_charge_matrix(collect_dir, entries, ref, log,
                                     ref_label=full_state_label(container, log,
                                                                override=label_override))

        _archive_and_cleanup(container, collect_name, log)
        log.write(f"\n🎉 {collect_name} 批量流水线完结，守护进程退出。\n")
        log.flush()


# =========================================================================
# 四个命令的批量入口
# =========================================================================

def _check_has_chgcar(d):
    if _has_content(d / "CHGCAR"):
        return True, ""
    return False, "缺少 CHGCAR 文件"


def _check_has_restart_asset(d):
    has_w = _has_content(d / "WAVECAR")
    has_c = _has_content(d / "CHGCAR")
    if has_w or has_c:
        return True, ""
    return False, "缺少 WAVECAR/CHGCAR 文件"


def _start_local_batch(container, collect_name, checker, worker_kind, artifacts,
                       collect_subdir, move, need_zval, required_desc, label_override=None):
    ready, skipped = scan_ready_dirs(container, checker, exclude=(collect_name,))
    _print_scan_summary(container, ready, skipped, required_desc)
    if not ready:
        return
    plan = [(d.name, d) for d, _ in ready]
    log_file = container / f"{collect_name}_daemon.log"
    if need_zval:
        _lbl = full_state_label(container, override=label_override)
        print(f"  [*] 满钠参考态列名: {_lbl or '(未找到容器同级的 CONTCAR/POSCAR，将回退为目录名)'}")
    print(f"  [*] 归集目录: ./{collect_name}/<子目录名>/ | 日志: ./{log_file.name}")
    TaskSubmitter.daemonize(_daemon_local_loop, container, collect_name, plan, worker_kind,
                            artifacts, collect_subdir, move, need_zval, log_file=log_file,
                            label_override=label_override)


def _start_slurm_batch(container, collect_name, checker, worker_kind, artifacts,
                       collect_subdir, move, need_zval, required_desc, deployer,
                       label_override=None):
    ready, skipped = scan_ready_dirs(container, checker, exclude=(collect_name,))
    _print_scan_summary(container, ready, skipped, required_desc)
    if not ready:
        return

    origin = Path.cwd()
    jobs = []
    print(f"\n[*] 正在并发部署并提交 {len(ready)} 个子目录的作业...")
    for d, _ in ready:
        jid = None
        try:
            os.chdir(d)
            jid = deployer()
        except (Exception, SystemExit) as e:
            print(f"    [-] {d.name} 部署失败: {e!r}")
        finally:
            os.chdir(origin)
        if jid:
            print(f"    [+] {d.name}: 作业已提交 (Job {jid})")
        else:
            print(f"    [-] {d.name}: 未产生待等待作业（资产已存在或提交未成功）")
        jobs.append((d.name, d, jid))

    log_file = container / f"{collect_name}_daemon.log"
    if need_zval:
        _lbl = full_state_label(container, override=label_override)
        print(f"  [*] 满钠参考态列名: {_lbl or '(未找到容器同级的 CONTCAR/POSCAR，将回退为目录名)'}")
    print(f"  [*] 归集目录: ./{collect_name}/<子目录名>/ | 日志: ./{log_file.name}")
    TaskSubmitter.daemonize(_daemon_slurm_loop, container, collect_name, jobs, artifacts,
                            collect_subdir, move, need_zval, worker_kind, log_file=log_file,
                            label_override=label_override)


def run_bader_batch(args=None):
    """python vaspflow.py bader batch —— 本地顺序跑 bader 引擎"""
    container = _resolve_container(args)
    if container is None:
        return
    _start_local_batch(container, "bader", _check_has_chgcar, 'bader',
                       ["bader.out", "ACF.dat"], "bader", True, True,
                       "CHGCAR", _label_override(args))


def run_bader_vtst_batch(args=None):
    """python vaspflow.py bader_vtst batch —— 提交 LAECHG 自洽后 chgsum + bader"""
    container = _resolve_container(args)
    if container is None:
        return

    def _deploy():
        from .bader import run_bader_vtst_workflow
        return run_bader_vtst_workflow([], deploy_only=True)

    _start_slurm_batch(container, "bader_vtst", _check_has_chgcar, 'bader_vtst',
                       ["bader.out", "ACF.dat"], "bader_vtst", True, True,
                       "CHGCAR", _deploy, _label_override(args))


def run_elf_batch(args=None):
    """python vaspflow.py elf batch —— 提交 LELF 静态计算，归集 ELFCAR"""
    container = _resolve_container(args)
    if container is None:
        return

    def _deploy():
        from .esc_core import run_post_workflow
        return run_post_workflow('elf', [])

    _start_slurm_batch(container, "elf", _check_has_restart_asset, 'elf',
                       ["ELFCAR"], "elf", False, False,
                       "WAVECAR 或 CHGCAR", _deploy, _label_override(args))


def run_chgspin_batch(args=None):
    """python vaspflow.py chgspin batch —— 纯本地提取自旋密度"""
    container = _resolve_container(args)
    if container is None:
        return
    _start_local_batch(container, "chgspin", _check_has_chgcar, 'chgspin',
                       ["CHGCARspin"], None, False, False,
                       "CHGCAR", _label_override(args))
