# -*- coding: utf-8 -*-
import os
import re
import sys
from pathlib import Path
import numpy as np

try:
    from ase import Atoms
    from ase.io import read as ase_read
    from ase.io import write as ase_write
    from ase.geometry import find_mic
    ASE_AVAILABLE = True
except ImportError:
    ASE_AVAILABLE = False


def run_neb_traj_workflow(args=None):
    """🚀 真实优化路径轨迹无损熔炼 (00/末尾读取 POSCAR，中间镜像读取 CONTCAR)"""
    print("\n" + "=" * 80)
    print(" 🧭 VASPFLOW 真实优化路径轨迹熔炼 (neb_traj)")
    print("=" * 80)

    if not ASE_AVAILABLE:
        print("[-] 错误: 轨迹抽取功能强依赖 ase 模块！请执行: pip install ase")
        return

    base_dir = Path(".")
    path_dir = base_dir

    img_dirs = [d for d in path_dir.iterdir() if d.is_dir() and re.match(r'^\d\d$', d.name)]
    img_dirs.sort(key=lambda x: x.name)

    if len(img_dirs) < 2:
        print("[-] 错误: 当前目录下未检测到合规的 NEB 镜像文件夹序列 (00, 01...)！")
        return

    first_dir = img_dirs[0]
    last_dir = img_dirs[-1]
    inter_dirs = img_dirs[1:-1]

    images_structs = []

    # 1. 初始端点 (00): 严格锁定读取其目录下的 POSCAR
    p00 = first_dir / "POSCAR"
    if p00.exists() and p00.stat().st_size > 0:
        images_structs.append(p00)
        print(f"  [+] 初始端点 [{first_dir.name}]: 成功捕获固定格点结构 -> {p00}")
    else:
        print(f"[-] 错误: 端点目录 {first_dir.name} 下未找到有效的 POSCAR 文件！")
        return

    # 2. 中间演化镜像 (01, 02...): 严格读取各目录下的 CONTCAR
    for d in inter_dirs:
        contcar = d / "CONTCAR"
        poscar = d / "POSCAR"
        if contcar.exists() and contcar.stat().st_size > 0:
            images_structs.append(contcar)
            print(f"  [√] 演化镜像 [{d.name}]: 成功捕获弛豫收敛结构 -> {contcar}")
        elif poscar.exists() and poscar.stat().st_size > 0:
            images_structs.append(poscar)
            print(f"  [-] 演化镜像 [{d.name}]: 未检测到有效 CONTCAR，降级读取初始结构 -> {poscar}")
        else:
            print(f"[-] 错误: 镜像目录 {d.name} 下缺失有效结构文件！")
            return

    # 3. 末尾端点 (如 06): 严格锁定读取其目录下的 POSCAR
    pend = last_dir / "POSCAR"
    if pend.exists() and pend.stat().st_size > 0:
        images_structs.append(pend)
        print(f"  [+] 末尾端点 [{last_dir.name}]: 成功捕获固定格点结构 -> {pend}")
    else:
        print(f"[-] 错误: 端点目录 {last_dir.name} 下未找到有效的 POSCAR 文件！")
        return

    print(f"\n[*] 正在加载全部 {len(images_structs)} 帧路径结构资产并启动 3D 周期性位移消除 (Unwrapping)...")
    try:
        images = [ase_read(str(p)) for p in images_structs]
    except Exception as e:
        print(f"[-] 结构加载失败: {e}")
        return

    n_frames = len(images)
    n_atoms = len(images[0])
    cell = images[0].get_cell()
    pbc = images[0].get_pbc()

    unwrapped_positions = np.zeros((n_frames, n_atoms, 3))
    unwrapped_positions[0] = images[0].get_positions()

    for r in range(1, n_frames):
        diff, _ = find_mic(images[r].get_positions() - unwrapped_positions[r - 1], cell, pbc)
        unwrapped_positions[r] = unwrapped_positions[r - 1] + diff

    total_path_diff = unwrapped_positions[-1] - unwrapped_positions[0]
    pbc_displacements = np.linalg.norm(total_path_diff, axis=1)

    moving_indices = np.where(pbc_displacements > 0.8)[0]
    if len(moving_indices) == 0:
        moving_indices = np.array([np.argmax(pbc_displacements)])

    skeleton_indices = np.array([i for i in range(n_atoms) if i not in moving_indices])
    mean_skeleton = np.mean(unwrapped_positions[:, skeleton_indices, :], axis=0)
    skeleton_symbols = [images[0][i].symbol for i in skeleton_indices]

    migrating_symbols = []
    migrating_positions = []
    for idx in moving_indices:
        sym = images[0][idx].symbol
        for r in range(n_frames):
            migrating_symbols.append(sym)
            migrating_positions.append(unwrapped_positions[r, idx, :])

    stacked_symbols = skeleton_symbols + migrating_symbols
    stacked_positions = np.vstack([mean_skeleton, migrating_positions])

    traj_structure = Atoms(symbols=stacked_symbols, positions=stacked_positions, cell=cell, pbc=pbc)
    traj_structure.wrap()

    out_file = path_dir / "POSCAR_traj"
    ase_write(str(out_file), traj_structure, format="vasp", direct=True)
    print(f"\n[√] 🎉 真实优化路径叠盘完成！文件已导出至: ./{out_file.name}\n")