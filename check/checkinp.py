# -*- coding: utf-8 -*-
"""VASP 输入一致性自检 —— 提交前拦住"必然算错"的配置。

最常见的三事故：

1. **POTCAR 与 POSCAR 元素顺序不一致** —— VASP 只按 POTCAR 的类型编号计算，
   POSCAR 里的元素名会被覆盖。结果是 C 被当成 Co、N 被当成 Fe 算，
   能量照常收敛、能量值看起来也正常，但物理上完全是另一个体系。
2. **POSCAR 元素名个数 ≠ 计数个数** —— 名字行少写/写连了（如 `FeCoO`），
   VASP 仍按计数行读 6 个类型，后续全部错位。
3. **INCAR 的 MAGMOM / LDAUL / LDAUU 组数与 NIONS 不符**；或 f 元素在 LDAUU≠0
   时给了 `LDAUL = 2`（d 轨道，加 U 必须用 3）；f 元素 `LMAXMIX < 6` 直接判致命（必须 6）；未设 `LASPH=.TRUE.` 给出建议。
"""

import re
from pathlib import Path

# 需要 f 轨道 U 的元素（LDAUL 应为 3、LMAXMIX 应为 6）
try:
    from core import F_BLOCK_ELEMENTS as F_ELEMENTS
except Exception:      # core 不可用时退回内置副本
    F_ELEMENTS = {
        "La", "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er",
        "Tm", "Yb", "Lu", "Ac", "Th", "Pa", "U", "Np", "Pu", "Am", "Cm", "Bk",
        "Cf", "Es", "Fm", "Md", "No", "Lr",
    }

_DIGITS = re.compile(r"^\d+$")


def _read_lines(path: Path):
    try:
        return Path(path).read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return []


def _split_incar_value(value: str):
    """把 `18*0 18*0 3*4.0` 这类简写展开成数字列表。"""
    out = []
    for token in value.replace(",", " ").split():
        m = re.match(r"^(\d+)\*(.+)$", token)
        if m:
            out.extend([m.group(2)] * int(m.group(1)))
        else:
            out.append(token)
    return out


def _incar_value(lines, key):
    """取 INCAR 里某个键的（最后一个未被注释的）值。"""
    found = None
    for raw in lines:
        line = raw.split("#")[0].split("!")[0]
        if "=" not in line:
            continue
        k, v = line.split("=", 1)
        if k.strip().upper() == key.upper():
            # INCAR 模板常在数值后跟 "(说明文字)"；VASP 不把它当值，
            # 这里必须剥掉，否则 "LMAXMIX = 6 (Mixing...)" 会解析失败。
            found = v.split("(", 1)[0].strip()
    return found


def parse_poscar(path) -> tuple[list, list]:
    """返回 (元素名列表, 计数列表)；读不到时给空列表（复用 core.read_poscar_geometry）。"""
    try:
        from core import read_poscar_geometry
        _cell, elements, counts, _cart = read_poscar_geometry(path)
        if not elements or not counts:
            return [], []
        return list(elements), [int(x) for x in counts]
    except Exception:
        return [], []


_VARIANT_SUFFIX = re.compile(r"_(pv|sv|d|h|s|2|3|f|f3|z|sp|hp)$", re.IGNORECASE)


def element_of_potcar_title(title: str) -> str:
    """把 POTCAR 标题里的物种名归一到元素符号。

    TITEL 里常带变体后缀：Na_pv / Fe_pv / In_d / O_s / C_h ……，
    但它们是**同一个元素**的不同赝势版本，元素顺序检查必须按元素比。
    """
    raw = str(title).strip()
    core = raw
    for _ in range(2):                       # 最多剥两层（如 Fe_pv 之后再无）
        stripped = _VARIANT_SUFFIX.sub("", core)
        if stripped == core:
            break
        core = stripped
    return core[:1].upper() + core[1:].lower() if core else core


def parse_potcar_titles(path) -> list:
    """从 POTCAR 里解析每个物种的原始标题名（如 Na_pv、In_d）。"""
    titles = []
    for line in _read_lines(path):
        if "TITEL" not in line:
            continue
        body = line.split("=", 1)[-1].split()
        if len(body) >= 2:
            titles.append(body[1])
    return titles


def check_dir(path) -> list:
    """返回 [(level, message)]；level 为 'fatal' 或 'warn'。"""
    d = Path(path)
    issues = []
    # 母版结构优先 CONTCAR，但必须是“存在且非空”；空 POSCAR 不能遮蔽有效 CONTCAR
    def _usable(p: Path) -> bool:
        try:
            return p.is_file() and p.stat().st_size > 0
        except OSError:
            return False
    poscar = d / "CONTCAR" if _usable(d / "CONTCAR") else d / "POSCAR"
    incar = d / "INCAR"
    potcar = d / "POTCAR"

    names, counts = parse_poscar(poscar)
    if not names or not counts:
        issues.append(("fatal", f"缺少有效的 POSCAR/CONTCAR（{poscar.name} 为空或无法解析元素/计数行），无法核对输入"))
        return issues

    # ---- 1. POSCAR 名称行与计数行个数 ----
    if len(names) != len(counts):
        issues.append((
            "fatal",
            f"POSCAR 元素名 {len(names)} 个（{' '.join(names)}）≠ 计数 {len(counts)} 个"
            f"（{' '.join(str(c) for c in counts)}）。名字行很可能少写或写连了"
            f"（如 FeCoO），VASP 会按计数行读类型、后续全部错位。",
        ))
    nions = sum(counts)

    # ---- 2. POTCAR 与 POSCAR 的元素顺序 ----
    titles = parse_potcar_titles(potcar) if potcar.exists() else []
    if not titles:
        if potcar.exists() and potcar.stat().st_size > 0:
            issues.append(("warn", "POTCAR 里没解析到 TITEL 行（格式异常？）"))
        else:
            issues.append(("fatal", "缺少有效的 POTCAR（空文件或不存在），VASP 无法运行"))
    else:
        if len(titles) != len(counts):
            issues.append((
                "fatal",
                f"POTCAR 有 {len(titles)} 个物种（{' '.join(titles)}），"
                f"POSCAR 有 {len(counts)} 个（{' '.join(names)}）—— 数目不一致",
            ))
        else:
            els_p = [element_of_potcar_title(t) for t in titles]
            if [e.lower() for e in els_p] != [n.lower() for n in names]:
                issues.append((
                    "fatal",
                    "POTCAR 与 POSCAR 的元素顺序不一致：\n"
                    f"        POSCAR: {' '.join(names)}\n"
                    f"        POTCAR: {' '.join(titles)}\n"
                    "        VASP 只认 POTCAR 的类型编号，POSCAR 里的名字会被覆盖 —— "
                    "这样算出来的能量看着正常，但体系是错的（重打 POTCAR 即可）。",
                ))
            elif [t.lower() for t in titles] != [e.lower() for e in els_p]:
                # 元素一致、只是赝势变体不同（Na_pv vs Na、In_d vs In）—— 提醒即可
                pairs = [f"{e}→{t}" for e, t in zip(els_p, titles) if e.lower() != t.lower()]
                if pairs:
                    issues.append((
                        "warn",
                        f"POTCAR 用了变体赝势（{'、'.join(pairs)}），价电子数与默认版本不同；"
                        "做电荷密度差分时两边的 POTCAR 变体必须一致",
                    ))

    # ---- 3. INCAR 的列表类标签组数 ----
    ilines = _read_lines(incar)
    if ilines:
        magmom = _incar_value(ilines, "MAGMOM")
        if magmom:
            vals = _split_incar_value(magmom)
            if len(vals) != nions:
                issues.append((
                    "fatal",
                    f"MAGMOM 展开后 {len(vals)} 个值，但 NIONS = {nions}。"
                    "VASP 会把整行 token 全部计入，多写少写都会直接报错或错位。",
                ))
        for key in ("LDAUL", "LDAUU", "LDAUJ"):
            val = _incar_value(ilines, key)
            if val:
                vals = _split_incar_value(val)
                if len(vals) not in (len(counts), nions):
                    issues.append((
                        "warn",
                        f"{key} 有 {len(vals)} 个值，元素种类 {len(counts)} 个 / NIONS {nions}，"
                        "建议按物种个数写",
                    ))

        # ---- 4. f 元素的 U 轨道与 LMAXMIX ----
        f_present = [n for n in names if n.capitalize() in F_ELEMENTS]
        if f_present:
            ldaul = _incar_value(ilines, "LDAUL")
            ldauu = _incar_value(ilines, "LDAUU")
            ldaul_vals = _split_incar_value(ldaul) if ldaul else []
            ldauu_vals = _split_incar_value(ldauu) if ldauu else []
            ldau_raw = _incar_value(ilines, "LDAU")
            ldau_on = (ldau_raw is None) or (str(ldau_raw).strip().lower() not in (".false.", "false", ".f.", "f", "0"))
            if ldaul:
                for idx, name in enumerate(names):
                    if name.capitalize() not in F_ELEMENTS or idx >= len(ldaul_vals):
                        continue
                    lval = ldaul_vals[idx]
                    uval = 0.0
                    if idx < len(ldauu_vals):
                        try:
                            uval = float(ldauu_vals[idx])
                        except (TypeError, ValueError):
                            uval = 0.0
                    try:
                        lnum = int(float(lval))
                    except (TypeError, ValueError):
                        lnum = None
                    if lnum == 3:
                        continue
                    # 只有真的对该 f 物种加了 U（LDAUU ≠ 0 且 LDAU 未关闭）时，LDAUL 才是错的；
                    # LDAUL = -1 且 LDAUU = 0 只是"该元素不加 U"，是合法配置，不应拦提交。
                    if not ldau_on or abs(uval) < 1e-12:
                        continue
                    issues.append((
                        "fatal",
                        f"{name} 是 f 元素（第 {idx + 1} 个物种），LDAUU = {uval:g} 但 LDAUL = {lval}；"
                        "4f/5f 加 U 时必须给 3（d 电子才是 2），否则 U 加到了错误的轨道上。",
                    ))
            lmaxmix = _incar_value(ilines, "LMAXMIX")
            try:
                lmax_val = int(float(lmaxmix)) if lmaxmix else 4
            except ValueError:
                lmax_val = 4
            if lmax_val < 6:
                issues.append((
                    "fatal",
                    f"体系含 f 元素 {', '.join(f_present)}，但 LMAXMIX = {lmax_val}；"
                    "f 元素必须设置 LMAXMIX = 6（否则 PAW 电荷/密度混合不完整，"
                    "常导致 SCF 发散或 EDDDAV/ZHEGV 失败）。",
                ))
            lasph = _incar_value(ilines, "LASPH")
            if lasph is None or str(lasph).strip().lower() not in (".true.", "true", ".t.", "t"):
                issues.append((
                    "warn",
                    f"体系含 f 元素 {', '.join(f_present)}，建议设置 LASPH = .TRUE.（非球形 PAW 修正，"
                    "对 f 体系能量/收敛更稳）。",
                ))

        # ---- 5. 重复标签 ----
        seen, dup = set(), set()
        for line in ilines:
            clean = line.split("#")[0].split("!")[0]
            if "=" not in clean:
                continue
            key = clean.split("=", 1)[0].strip().upper()
            if key in seen:
                dup.add(key)
            seen.add(key)
        if dup:
            issues.append(("warn", f"INCAR 里有重复标签：{', '.join(sorted(dup))}（后者生效）"))

    return issues


def format_issues(issues, title="输入自检") -> str:
    """把检查结果排版成一段文本（无问题时返回空串）。"""
    if not issues:
        return ""
    fatal = [m for lv, m in issues if lv == "fatal"]
    warn = [m for lv, m in issues if lv != "fatal"]
    out = [f"\n{'=' * 90}", f" 🔍 {title}"]
    out.append("-" * 90)
    for msg in fatal:
        out.append("  [✗ 致命] " + msg)
    for msg in warn:
        out.append("  [! 提醒] " + msg)
    out.append("=" * 90)
    return "\n".join(out)


def run_check_cli(args=None) -> int:
    """vaspflow check [目录...] —— 手动自检（也可用于 CI/批处理）。"""
    args = [a for a in (args or []) if not a.startswith("-")]
    targets = [Path(a) for a in args] or [Path(".")]
    bad = 0
    for target in targets:
        issues = check_dir(target)
        text = format_issues(issues, title=f"输入自检 ➡️ {target.resolve()}")
        if text:
            print(text)
        else:
            print(f"  [√] {target}: POTCAR / POSCAR / INCAR 一致，未发现问题")
        if any(lv == "fatal" for lv, _m in issues):
            bad += 1
        # 手动 check 时同样给出 f 区 U 建议（与 INCAR 生成/改写时的提示一致）
        try:
            from core import print_f_block_u_advice
            pfile = target / "POSCAR" if (target / "POSCAR").exists() else target / "CONTCAR"
            els, _cnt = parse_poscar(pfile)
            if els:
                print_f_block_u_advice(els, context_name=f"check {target}")
        except Exception:
            pass
    if bad:
        print(f"\n[×] {bad} 个目录存在致命问题，修正前不要提交。")
        return 1
    return 0
