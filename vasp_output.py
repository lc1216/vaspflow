# -*- coding: utf-8 -*-
"""VASP 输出文件通用解析工具。

集中存放能量解析、输出文件定位与组分读取，供 conv 的 sym_energy 命令与
opt 的 sym 报告等模块共享，避免领域包之间互相 import。
"""
import contextlib
import io
import re
from pathlib import Path

from core import parse_poscar

TOTEN_RE = re.compile(
    r'free\s+energy\s+TOTEN\s*=\s*([-+]?\d+(?:\.\d*)?(?:[eE][-+]?\d+)?)')
SIGMA0_RE = re.compile(
    r'energy\s*\(\s*sigma\s*->\s*0\s*\)\s*=\s*([-+]?\d+(?:\.\d*)?(?:[eE][-+]?\d+)?)')
ENTROPY_RE = re.compile(
    r'energy\s+without\s+entropy\s*=\s*([-+]?\d+(?:\.\d*)?(?:[eE][-+]?\d+)?)')
ENCUT_RE = re.compile(r'ENCUT\s*=\s*([-+]?\d+(?:\.\d*)?)')


def has_content(p) -> bool:
    try:
        return Path(p).is_file() and Path(p).stat().st_size > 0
    except OSError:
        return False


def parse_energy_file(path):
    """流式读取一个 VASP 输出文件，取最后一次 FREE ENERGIE 块的三个能量值。"""
    info = {
        'toten': None, 'sigma0': None, 'entropy': None, 'encut': None,
        'n_steps': 0, 'finished': False, 'ionic_ok': False,
    }
    try:
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                m = TOTEN_RE.search(line)
                if m:
                    try:
                        info['toten'] = float(m.group(1))
                        info['n_steps'] += 1
                    except ValueError:
                        pass
                    continue
                m = SIGMA0_RE.search(line)
                if m:
                    try:
                        info['sigma0'] = float(m.group(1))
                    except ValueError:
                        pass
                # 同一行还带着 energy without entropy= X，所以这里不能 continue
                m = ENTROPY_RE.search(line)
                if m:
                    try:
                        info['entropy'] = float(m.group(1))
                    except ValueError:
                        pass
                if "General timing and accounting" in line:
                    info['finished'] = True
                elif "reached required accuracy" in line:
                    info['ionic_ok'] = True
                elif info['encut'] is None:
                    m = ENCUT_RE.search(line)
                    if m:
                        try:
                            info['encut'] = float(m.group(1))
                        except ValueError:
                            pass
    except Exception:
        pass
    return info


def find_energy_source(d):
    """优先 OUTCAR；没有则回退 vasp.log / vasp_*.out / *.log（都是 VASP 标准输出）"""
    d = Path(d)
    cands = [d / "OUTCAR"]
    if not has_content(d / "OUTCAR"):
        cands = [d / "OUTCAR", d / "vasp.log"]
        cands.extend(sorted(d.glob("vasp_*.out")))
        cands.extend(sorted(d.glob("*.log")))
    for p in cands:
        if not has_content(p):
            continue
        info = parse_energy_file(p)
        if info['toten'] is not None:
            return p, info
    return None, None


def read_composition(d):
    """从 CONTCAR（优先）或 POSCAR 读组分，形如 Na16V8P8O48；读不到返回空串。"""
    d = Path(d)
    for name in ("CONTCAR", "POSCAR"):
        p = d / name
        if not has_content(p):
            continue
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                elements, counts, *_ = parse_poscar(p)
        except (Exception, SystemExit):
            continue
        if elements and counts:
            return "".join(f"{el}{int(c)}" for el, c in zip(elements, counts))
    return ""
