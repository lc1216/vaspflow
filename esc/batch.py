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
        # 允许 `batch <文件夹> --label=Na18_del0`，所以先跳过 -- 开头的选项；
        # 同时跳过 `batch` 这个关键字本身，这样即使调用方把整个 argv 传进来
        # （而不是 args[1:]），也不会把 "batch" 误当成容器名。
        cand = next((a for a in args
                     if not str(a).startswith("-") and str(a).strip().lower() != "batch"), None)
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


# 容器里除了"计算子目录"，还会混进本工具自己的归集/输出目录（bader/、bader_vtst/、
# elf/、dos/ …）以及用户的杂项目录。它们跟本轮计算无关，不该被当成"缺少资产的待算
# 目录"来报 —— 否则用户看到的是一串莫名其妙的"跳过 dos: 缺少 CHGCAR 文件"。
CALC_MARKERS = ("OUTCAR", "CONTCAR", "POSCAR", "INCAR", "CHGCAR", "WAVECAR")
TOOL_OUTPUT_DIRS = {"bader", "bader_vtst", "elf", "chgspin", "dos", "dos_collected",
                    "dos_all_results", "cohp", "wf"}


def _looks_like_calc_dir(d: Path) -> bool:
    """某个一级子目录是否"像"一个计算目录。

    判据：名字不是本工具自己的归集目录，且至少有 OUTCAR/CONTCAR/POSCAR/INCAR/
    CHGCAR/WAVECAR 之一。

    只在**就绪判据不通过**时用它来区分"跳过(缺资产)"与"忽略(非计算目录)"，
    因此不会影响"产物已存在、只差归集"的子目录——那种目录由 checker 直接判为就绪。
    """
    if d.name in TOOL_OUTPUT_DIRS:
        return False
    return any((d / f).exists() for f in CALC_MARKERS)


def scan_ready_dirs(container: Path, checker, exclude=()):
    """扫描容器下的一级子目录，返回 (ready, skipped, ignored)。

    checker(dir) -> (bool, reason)
      ready   : [(dir, reason)]  满足就绪判据
      skipped : [(dir, reason)]  像计算目录，但缺关键资产
      ignored : [dir]            不是计算目录（本工具输出目录 / 无任何 VASP 标记文件）
    """
    ready, skipped, ignored = [], [], []
    for d in sorted(container.iterdir(), key=lambda p: _del_sort_key(p.name)):
        if not d.is_dir() or d.name.startswith('.') or d.name in exclude:
            continue
        try:
            ok, reason = checker(d)
        except Exception as e:
            ok, reason = False, f"检查异常 ({e!r})"
        if ok:
            ready.append((d, reason))
        elif _looks_like_calc_dir(d):
            skipped.append((d, reason))
        else:
            ignored.append(d)
    return ready, skipped, ignored


def _print_scan_summary(container: Path, ready, skipped, required_desc: str, ignored=()):
    print(f"\n[+] 批量容器: {container.resolve()}")
    print(f"    • 就绪目录 (Ready)  : {len(ready)} 个")
    print(f"    • 跳过目录 (Skipped): {len(skipped)} 个")
    if ignored:
        names = ", ".join(d.name for d in ignored)
        print(f"    • 非计算目录(已忽略): {len(ignored)} 个 -> {names}")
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

# 表头里带空格的多词列名：直接 split() 会让表头 token 数多于数据列数，
# 从而把"按表头定位列号"整体推错位。
_HEADER_MULTIWORD = (('MIN', 'DIST'), ('ATOMIC', 'VOL'))


def _norm_header(parts):
    """把表头切成与数据列一一对应的 token（合并 `MIN DIST` / `ATOMIC VOL` 之类）"""
    out, i = [], 0
    while i < len(parts):
        if i + 1 < len(parts) and (parts[i].upper(), parts[i + 1].upper()) in _HEADER_MULTIWORD:
            out.append(f"{parts[i]}_{parts[i + 1]}")
            i += 2
        else:
            out.append(parts[i])
            i += 1
    return out


def read_bader_out(path: Path):
    """读取 bader.out，返回 [(元素, ZVAL-CHARGE), ...]。

    优先按**表头**里 `ZVAL-CHARGE` 所在的列取值；表头缺失、列数对不上时回退第 7 列
    （0 基为 6）。这样即使某个目录的 bader.out 是历史版本、列序不同，也不会把
    `ZVAL` 当成 `ZVAL-CHARGE` 读进来（那会让整列数值变成"价电子数"量级）。
    """
    rows = []
    if not _has_content(path):
        return rows
    val_idx = 6
    try:
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                parts = line.split()
                if not parts:
                    continue
                if parts[0].upper() == 'ELEMENT':
                    norm = _norm_header(parts)
                    if 'ZVAL-CHARGE' in [t.upper() for t in norm]:
                        val_idx = [t.upper() for t in norm].index('ZVAL-CHARGE')
                    continue
                if len(parts) <= val_idx:
                    continue
                try:
                    rows.append((parts[0], float(parts[val_idx])))
                except ValueError:
                    continue
    except Exception:
        pass
    return rows


def _key_rows(rows):
    """把 [(元素, 值), ...] 变成 {('元素', 该元素内第几个): 值} 与出现顺序。

    按"元素 + 该元素内序号"对齐，而**不是**按绝对行号对齐：缺陷系列每扣掉一个原子，
    其后面所有原子的行号都会前移一位。若按行号拼列，未参与扣除的元素就会被错位对齐
    ——NVP 里逐步扣 Na，P 与 V 的行号逐列前移，V 的值于是跑到 P 行上（实测就是如此）。
    按元素内序号对齐与"扣了几个"完全无关，也不受各目录 POSCAR 元素块顺序不同的影响。
    """
    seen, keyed, order = {}, {}, []
    for el, val in rows:
        k = seen.get(el, 0) + 1
        seen[el] = k
        key = (el, k)
        keyed[key] = val
        order.append(key)
    return keyed, order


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

    keyed_cols = []
    for name, rows in columns:
        keyed, order = _key_rows(rows)
        keyed_cols.append((name, keyed, order))

    # 行顺序：先按参考列（第一列）的元素内序号排；其余列里多出来的原子（例如掺杂进
    # 来的新元素）追加在后面，保证任何一列的原子都不会被丢掉。
    row_keys, seen_keys = [], set()
    for _n, _k, order in keyed_cols:
        for key in order:
            if key not in seen_keys:
                seen_keys.add(key)
                row_keys.append(key)

    def render_row(key):
        cells = "".join((f"{keyed[key]:>18.6f}" if key in keyed else f"{'':>18s}")
                        for _n, keyed, _o in keyed_cols)
        return f"{key[0]:<10s}{cells}"

    header = f"{'ELEMENT':<10s}" + "".join(f"{name:>18s}" for name, _r in columns)
    rule = "-" * len(header)

    out_path = collect_dir / "bader_ZVAL_CHARGE.dat"
    with open(out_path, 'w', encoding='utf-8') as f:
        f.write("\n".join([header, rule] + [render_row(k) for k in row_keys]) + "\n")
    log.write(f"[√] ZVAL-CHARGE 汇总大表已导出: {out_path} "
              f"({len(row_keys)} 行 × {len(columns)} 列计算)\n")
    log.write("[√] 对齐方式: 行 = (元素, 该元素内序号) —— 扣除某元素不会让其它元素的行错位。\n")

    # 各列相对参考列的原子集合差异（诊断用：一眼看出哪个元素少/多了几个）
    ref_keyed = keyed_cols[0][1]
    for name, keyed, _order in keyed_cols[1:]:
        missing = {}
        for el, k in ref_keyed:
            if (el, k) not in keyed:
                missing[el] = missing.get(el, 0) + 1
        extra = {}
        for el, k in keyed:
            if (el, k) not in ref_keyed:
                extra[el] = extra.get(el, 0) + 1
        if missing or extra:
            bits = []
            if missing:
                bits.append("少 " + ", ".join(f"{el}×{n}" for el, n in sorted(missing.items())))
            if extra:
                bits.append("多 " + ", ".join(f"{el}×{n}" for el, n in sorted(extra.items())))
            log.write(f"    · {name} 相对参考列的原子集合差异: {'；'.join(bits)}\n")
    log.flush()
    return out_path


# =========================================================================
# 守护进程：本地型（bader / chgspin）
# =========================================================================

def _daemon_local_loop(container: Path, collect_name: str, plan, worker_kind: str,
                       artifacts, collect_subdir, move: bool, need_zval: bool,
                       log_file_path: Path, label_override=None, force: bool = False):
    """在后台守护进程内顺序执行每个子目录的本地后处理，然后归集/打包

    幂等：若某子目录已存在本轮要归集的那个产物（artifacts[0]，例如 bader.out），
    就跳过重复计算、只做归集与汇总——这样"补算缺的那几个 + 重新整理总表"
    可以直接再跑一次 batch，不会把算过的重新算一遍。`--force` 可强制重算。
    """
    origin = Path.cwd()
    marker_name = Path(artifacts[0]).name
    with open(log_file_path, "a", encoding="utf-8") as log:
        log.write(f"\n{'=' * 85}\n")
        log.write(f"⏱️  [{collect_name.upper()} 批量守护进程已激活] PID: {os.getpid()}\n")
        log.write(f"    待处理目录: {', '.join(name for name, _ in plan)}\n")
        log.write(f"    复用判据: {marker_name}"
                  f"{'（--force 已生效，将全部重算）' if force else '（已存在则跳过计算）'}\n")
        log.write(f"{'=' * 85}\n")
        log.flush()

        collect_dir = container / collect_name
        collect_dir.mkdir(exist_ok=True)
        collected = []
        reused = 0

        for sub_name, sub_dir in plan:
            marker = ((sub_dir / collect_subdir / marker_name) if collect_subdir
                      else (sub_dir / marker_name))
            if (not force) and _has_content(marker):
                reused += 1
                log.write(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] [=>>] {sub_name}: "
                          f"已检测到 {marker_name}，跳过重复计算，直接归集。\n")
                log.flush()
            else:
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

        if reused:
            log.write(f"\n[√] 其中 {reused}/{len(plan)} 个子目录直接复用了已有 {marker_name}，未重复计算。\n")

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
                       worker_kind: str, log_file_path: Path, label_override=None,
                       pre_done=()):
    """后台守护：轮询 Slurm，全部结束后逐个后处理 + 归集 + 打包

    pre_done: [(子目录名, 路径)] —— 产物已存在、本次未提交作业的目录。
    它们跳过后处理与队列等待，直接进入归集与汇总（幂等复算）。
    """
    origin = Path.cwd()
    marker_name = Path(artifacts[0]).name
    with open(log_file_path, "a", encoding="utf-8") as log:
        log.write(f"\n{'=' * 85}\n")
        log.write(f"⏱️  [{collect_name.upper()} 批量守护进程已激活] PID: {os.getpid()}\n")
        log.write(f"    作业清单: {', '.join(f'{n}(Job {j})' for n, _, j in jobs) or '(本次未提交任何作业)'}\n")
        if pre_done:
            log.write(f"    直接归集: {', '.join(n for n, _ in pre_done)}"
                      f"（已存在 {marker_name}，未重复提交）\n")
        log.write(f"{'=' * 85}\n")
        log.flush()

        collect_dir = container / collect_name
        collect_dir.mkdir(exist_ok=True)
        collected = []

        def _handle(sub_name, sub_dir, post=True):
            if post:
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

        # 产物已存在的子目录：跳过提交与后处理，直接归集
        for sub_name, sub_dir in pre_done:
            log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [=>>] {sub_name}: "
                      f"已存在 {marker_name}，跳过提交与后处理，直接归集。\n")
            _handle(sub_name, sub_dir, post=False)
        if pre_done:
            log.write(f"[√] 其中 {len(pre_done)} 个子目录复用了已有 {marker_name}，未提交作业。\n")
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


def _ready_checker(base_checker, artifacts, collect_subdir):
    """就绪判据：基础资产齐全，**或者**本轮要归集的产物已经存在。

    后者是"已经算完、这次只需归集/汇总"的情形——此时不该因为缺 CHGCAR 之类的
    输入资产就把这个子目录整个漏掉（那样总表会少一列，而它其实是有结果的）。
    """
    marker_name = Path(artifacts[0]).name

    def _check(d):
        ok, reason = base_checker(d)
        if ok:
            return True, ""
        m = (d / collect_subdir / marker_name) if collect_subdir else (d / marker_name)
        if _has_content(m):
            return True, ""
        return False, reason

    return _check


def _force_flag(args):
    """`batch ... --force`：即使已有产物也重新计算"""
    return any(str(a).strip().lower() in ('--force', '-f') for a in (args or []))


def _start_local_batch(container, collect_name, checker, worker_kind, artifacts,
                       collect_subdir, move, need_zval, required_desc,
                       label_override=None, force=False):
    checker = _ready_checker(checker, artifacts, collect_subdir)
    marker_name = Path(artifacts[0]).name
    required_desc = f"{required_desc}（或已存在的 {marker_name}）"
    ready, skipped, ignored = scan_ready_dirs(container, checker, exclude=(collect_name,))
    _print_scan_summary(container, ready, skipped, required_desc, ignored=ignored)
    if not ready:
        return
    plan = [(d.name, d) for d, _ in ready]

    done = [n for n, d in plan
            if _has_content((d / collect_subdir / marker_name) if collect_subdir
                            else (d / marker_name))]
    if done and not force:
        head = ", ".join(done[:6]) + (" 等" if len(done) > 6 else "")
        print(f"  [=] 其中 {len(done)}/{len(plan)} 个已存在 {marker_name}，"
              f"将直接复用、不再重复计算: {head}")
    elif done and force:
        print(f"  [!] --force 生效: {len(done)} 个子目录虽已有 {marker_name}，仍将重新计算。")

    log_file = container / f"{collect_name}_daemon.log"
    if need_zval:
        _lbl = full_state_label(container, override=label_override)
        print(f"  [*] 满钠参考态列名: {_lbl or '(未找到容器同级的 CONTCAR/POSCAR，将回退为目录名)'}")
    print(f"  [*] 归集目录: ./{collect_name}/<子目录名>/ | 日志: ./{log_file.name}")
    TaskSubmitter.daemonize(_daemon_local_loop, container, collect_name, plan, worker_kind,
                            artifacts, collect_subdir, move, need_zval, log_file=log_file,
                            label_override=label_override, force=force)


def _start_slurm_batch(container, collect_name, checker, worker_kind, artifacts,
                       collect_subdir, move, need_zval, required_desc, deployer,
                       label_override=None, force=False):
    checker = _ready_checker(checker, artifacts, collect_subdir)
    marker_name = Path(artifacts[0]).name
    required_desc = f"{required_desc}（或已存在的 {marker_name}）"
    ready, skipped, ignored = scan_ready_dirs(container, checker, exclude=(collect_name,))
    _print_scan_summary(container, ready, skipped, required_desc, ignored=ignored)
    if not ready:
        return

    # 产物已存在的子目录：**不再提交作业**，但仍要归集与汇总。
    # 一次误判会静默少算一个目录，所以判据只看"本轮要归集的最终产物是否已在"，
    # 且控制台与日志都会明确列出复用名单；--force 可强制全部重新提交。
    already = []            # 产物已存在的目录名（仅用于提示，不受 --force 影响）
    pre_done, todo = [], []
    for d, _ in ready:
        m = (d / collect_subdir / marker_name) if collect_subdir else (d / marker_name)
        has = _has_content(m)
        if has:
            already.append(d.name)
        if has and not force:
            pre_done.append((d.name, d))
        else:
            todo.append((d.name, d))

    if already:
        head = ", ".join(already[:6]) + (" 等" if len(already) > 6 else "")
        if force:
            print(f"  [!] --force 生效: {len(already)} 个子目录虽已有 {marker_name}，仍将重新提交: {head}")
        else:
            print(f"  [=] 其中 {len(already)}/{len(ready)} 个已存在 {marker_name}，"
                  f"不再提交作业、直接归集: {head}")

    origin = Path.cwd()
    jobs = []
    if todo:
        print(f"\n[*] 正在并发部署并提交 {len(todo)} 个子目录的作业...")
        for d_name, d in todo:
            jid = None
            try:
                os.chdir(d)
                jid = deployer()
            except (Exception, SystemExit) as e:
                print(f"    [-] {d_name} 部署失败: {e!r}")
            finally:
                os.chdir(origin)
            if jid:
                print(f"    [+] {d_name}: 作业已提交 (Job {jid})")
            else:
                print(f"    [-] {d_name}: 未产生待等待作业（资产已存在或提交未成功）")
            jobs.append((d_name, d, jid))
    else:
        print(f"\n[*] 全部 {len(ready)} 个子目录均已完成，本次只做归集与汇总，不提交任何作业。")

    log_file = container / f"{collect_name}_daemon.log"
    if need_zval:
        _lbl = full_state_label(container, override=label_override)
        print(f"  [*] 满钠参考态列名: {_lbl or '(未找到容器同级的 CONTCAR/POSCAR，将回退为目录名)'}")
    print(f"  [*] 归集目录: ./{collect_name}/<子目录名>/ | 日志: ./{log_file.name}")
    TaskSubmitter.daemonize(_daemon_slurm_loop, container, collect_name, jobs, artifacts,
                            collect_subdir, move, need_zval, worker_kind, log_file=log_file,
                            label_override=label_override, pre_done=pre_done)


def run_bader_batch(args=None):
    """python vaspflow.py bader batch [容器] [--label=列名] [--force]

    幂等：已存在 `<子目录>/bader/bader.out` 的子目录直接复用、不重算
    （`--force` 可强制重算），所以"补算缺的几个 + 重新整理总表"直接再跑一次即可。
    归集用**复制**：各子目录内的 `bader/bader.out`、`bader/ACF.dat` 原样保留，
    既是"已算完"的判据，也便于逐个回看（与 dos/elf/chgspin 的约定一致）。
    """
    container = _resolve_container(args)
    if container is None:
        return
    _start_local_batch(container, "bader", _check_has_chgcar, 'bader',
                       ["bader.out", "ACF.dat"], "bader", False, True,
                       "CHGCAR", _label_override(args), force=_force_flag(args))


def run_bader_vtst_batch(args=None):
    """python vaspflow.py bader_vtst batch [容器] [--label=列名] [--force]

    幂等：已存在 `<子目录>/bader_vtst/bader.out` 的子目录不再提交作业（也不重做后处理），
    只做归集与汇总；`--force` 可强制全部重新提交。
    归集用**复制**：各子目录内的 `bader_vtst/bader.out`、`bader_vtst/ACF.dat` 保留。
    """
    container = _resolve_container(args)
    if container is None:
        return

    def _deploy():
        from .bader import run_bader_vtst_workflow
        return run_bader_vtst_workflow([], deploy_only=True)

    _start_slurm_batch(container, "bader_vtst", _check_has_chgcar, 'bader_vtst',
                       ["bader.out", "ACF.dat"], "bader_vtst", False, True,
                       "CHGCAR", _deploy, _label_override(args), force=_force_flag(args))


def run_elf_batch(args=None):
    """python vaspflow.py elf batch [容器] [--force]

    幂等：已存在 elf/ELFCAR 的子目录不再提交作业，只做归集；--force 可强制重新提交。
    """
    container = _resolve_container(args)
    if container is None:
        return

    def _deploy():
        from .esc_core import run_post_workflow
        return run_post_workflow('elf', [])

    _start_slurm_batch(container, "elf", _check_has_restart_asset, 'elf',
                       ["ELFCAR"], "elf", False, False,
                       "WAVECAR 或 CHGCAR", _deploy, _label_override(args),
                       force=_force_flag(args))


def run_chgspin_batch(args=None):
    """python vaspflow.py chgspin batch [容器] [--force]

    幂等：已存在 CHGCARspin 的子目录直接复用、不重算。
    """
    container = _resolve_container(args)
    if container is None:
        return
    _start_local_batch(container, "chgspin", _check_has_chgcar, 'chgspin',
                       ["CHGCARspin"], None, False, False,
                       "CHGCAR", _label_override(args), force=_force_flag(args))
