# -*- coding: utf-8 -*-
import os
import re
import sys
import math
from pathlib import Path


def parse_ediffg_from_incar(incar_path):
    """从 INCAR 读取受力判据 EDIFFG (若为负数则取绝对值)"""
    if not incar_path.exists():
        return 0.05
    try:
        with open(incar_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                line_clean = line.split('#')[0].split('!')[0].strip()
                if '=' in line_clean:
                    k, v = map(str.strip, line_clean.split('=', 1))
                    if k.upper() == 'EDIFFG':
                        return abs(float(v))
    except Exception:
        pass
    return 0.05


def extract_max_forces_from_outcar(outcar_path):
    """流式解析 OUTCAR 中的所有离子步，计算每个离子步的全原子最大受力模长 max(|F|)"""
    if not outcar_path.exists() or outcar_path.stat().st_size == 0:
        return []

    step_max_forces = []
    in_force_block = False
    current_atom_forces = []

    # 匹配坐标与受力行: x y z fx fy fz (6列浮点数)
    coord_force_pattern = re.compile(
        r'^\s*([-\d\.]+)\s+([-\d\.]+)\s+([-\d\.]+)\s+([-\d\.\-E\+]+)\s+([-\d\.\-E\+]+)\s+([-\d\.\-E\+]+)\s*$'
    )

    with open(outcar_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            if "TOTAL-FORCE (eV/Angst)" in line:
                in_force_block = True
                current_atom_forces = []
                continue

            if in_force_block:
                if "---" in line:
                    continue
                m = coord_force_pattern.match(line)
                if m:
                    try:
                        fx = float(m.group(4))
                        fy = float(m.group(5))
                        fz = float(m.group(6))
                        f_norm = math.sqrt(fx * fx + fy * fy + fz * fz)
                        current_atom_forces.append(f_norm)
                    except ValueError:
                        pass
                else:
                    # 遇到非受力数据行说明当前步的受力块结束
                    if current_atom_forces:
                        step_max_forces.append(max(current_atom_forces))
                        current_atom_forces = []
                    in_force_block = False

        # 文件末尾收尾判断
        if in_force_block and current_atom_forces:
            step_max_forces.append(max(current_atom_forces))

    return step_max_forces


def run_neb_force_workflow(args=None):
    """🚀 VASPFLOW 原生 NEB 受力收敛大表 (纯 Python 提取，无外部脚本依赖)"""
    path_dir = Path(".")

    # 兼容在根目录或子目录调用
    if (path_dir / "path").exists() and (path_dir / "path").is_dir():
        path_dir = path_dir / "path"
    elif (path_dir / "neb" / "path").exists():
        path_dir = path_dir / "neb" / "path"

    # 检索 00, 01, 02... 编号目录
    img_dirs = sorted([d for d in path_dir.iterdir() if d.is_dir() and re.match(r'^\d\d$', d.name)])
    if len(img_dirs) < 2:
        print("[-] 错误: 未检测到合规的 NEB 镜像目录序列 (00, 01, 02...)！")
        return

    # 中间可移动镜像（排除固定的 00 与末尾端点）
    inter_dirs = img_dirs[1:-1]
    if not inter_dirs:
        print("[-] 错误: 未检测到可移动的中间镜像！")
        return

    # 获取 EDIFFG 判据
    incar_path = path_dir / "INCAR"
    f_tol = parse_ediffg_from_incar(incar_path)
    if args and len(args) > 0:
        try:
            f_tol = abs(float(args[0]))
        except ValueError:
            pass

    print("\n" + "=" * 95)
    print(f" 🧭 VASPFLOW NEB 受力收敛透视面板 (Native OUTCAR Parser)")
    print(f" 📂 目标路径域: {path_dir.resolve()}")
    print(f" 🎯 目标收敛判据 (EDIFFG): {f_tol:.4f} eV/Å")
    print("=" * 95)

    image_forces = {}
    max_steps = 0

    # 流式提取各个中间镜像的 OUTCAR
    for d in inter_dirs:
        outcar = d / "OUTCAR"
        forces = extract_max_forces_from_outcar(outcar)
        image_forces[d.name] = forces
        if forces:
            print(f"  [√] 镜像 [{d.name}]: 成功捕获 {len(forces):3d} 个离子步的最大受力记录")
            if len(forces) > max_steps:
                max_steps = len(forces)
        else:
            print(f"  [-] 镜像 [{d.name}]: 暂未提取到有效的 TOTAL-FORCE 数据块")

    if max_steps == 0:
        print("\n[-] 提示: 所有中间镜像均未检测到完整的受力步输出，计算可能刚开始或已异常中断。")
        return

    # 打印排齐大表
    col_w = 12
    header = f" {'Step':^6} |"
    for d in inter_dirs:
        header += f" {d.name + ' (eV/Å)':^{col_w}} |"
    header += f" {'Max Force':^{col_w}} | {'Status':^10} |"

    sep_len = len(header)
    print("\n" + header)
    print("-" * sep_len)

    all_max_forces_by_step = []

    for step_idx in range(max_steps):
        row_str = f" {step_idx + 1:^6d} |"
        step_forces = []

        for d in inter_dirs:
            flist = image_forces[d.name]
            if not flist:
                row_str += f" {'N/A':^{col_w}} |"
            elif step_idx < len(flist):
                val = flist[step_idx]
                step_forces.append(val)
                row_str += f" {val:^{col_w}.4f} |"
            else:
                val = flist[-1]
                step_forces.append(val)
                row_str += f" {f'{val:.4f}*':^{col_w}} |"

        if step_forces:
            max_f = max(step_forces)
            all_max_forces_by_step.append(max_f)
            status_str = "CONV" if max_f <= f_tol else "RUNNING"
            row_str += f" {max_f:^{col_w}.4f} | {status_str:^10} |"
        else:
            row_str += f" {'N/A':^{col_w}} | {'N/A':^10} |"

        print(row_str)

    print("-" * sep_len)

    # 最新演化步评估与诊断建议
    latest_max_f = all_max_forces_by_step[-1]
    print(f"\n🎯 最新优化步受力诊断建议 (Step {max_steps}):")
    print(f"  • 全局路径最大原子受力 : {latest_max_f:.4f} eV/Å")
    print(f"  • 设定受力收敛标准阈值 : {f_tol:.4f} eV/Å")
    print("-" * 60)
    if latest_max_f <= f_tol:
        print("  • 物理评估: [√] 全量中间镜像最大原子受力均已达到标准，NEB 反应路径已收敛！")
    else:
        diff = latest_max_f - f_tol
        print(f"  • 物理评估: [~] 正在进行梯度下降优化，尚未收敛 (距阈值还需下降 {diff:.4f} eV/Å)。")
    print("=" * sep_len + "\n")