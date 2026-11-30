# -*- coding: utf-8 -*-
import os
import re
import sys
import shutil
import subprocess
import numpy as np
from pathlib import Path

from core import parse_poscar, get_fft_grid_from_outcar, smart_modify_incar
from ..pdos_common import read_poscar_geometry
from ..esc_core import get_inherited_algo
from ui import TaskSubmitter


GGA_CHOICES = {
    "1": ("PE", "PBE（默认）"),
    "2": ("PS", "PBEsol"),
}


def ask_gga(default="PE", interactive=True):
    """问泛函：PBE (GGA=PE) 还是 PBEsol (GGA=PS)。返回 "PE" / "PS"。"""
    if not interactive:
        return default
    print("\n[*] 交换关联泛函 ——")
    print("      [1] PBE     GGA = PE（默认，母版常用）")
    print("      [2] PBEsol  GGA = PS（固体晶格常数更准，常用土壤/氧化物）")
    raw = input(f"  [?] 选择泛函 (1/2, 回车默认 "
                f"{'1' if default == 'PE' else '2'}): ").strip()
    if not raw:
        return default
    if raw in GGA_CHOICES:
        gga, name = GGA_CHOICES[raw]
    else:
        gga, name = raw.upper(), raw.upper()
    if gga not in ("PE", "PS"):
        print(f"  [!] 无法识别 {raw}，沿用 {default}")
        return default
    print(f"      [√] {name if gga in ('PE','PS') else gga}（GGA = {gga}）")
    return gga


def strip_paren_descriptions(incar_path):
    """去掉 INCAR 生效行末尾的 (...) 描述。

    VASP 的 XC_FOCK_READER 对整行做 GGA 子串搜索，像
        ISYM = 0    (Symmetry: 0=none, 2=GGA, 3=hybrids)
    注释部分的 "GGA" 会被当成第二个 functional，触发
        XC_FOCK_READER: Only one functional can be specified with the GGA or METAGGA tag
    VASP 本来也不读这些描述，删掉无副作用。
    """
    p = Path(incar_path)
    if not p.exists():
        return
    lines = []
    for ln in p.read_text(encoding="utf-8", errors="ignore").splitlines():
        s = ln.strip()
        if not s or s.startswith("#") or s.startswith("!") or "=" not in s:
            lines.append(ln)
            continue
        key, val = s.split("=", 1)
        val = val.split("#", 1)[0]
        val = re.sub(r"\([^)]*\)", "", val).strip()
        lines.append(f"{key.strip()} = {val}" if val else f"{key.strip()} =")
    p.write_text(chr(10).join(lines) + chr(10), encoding="utf-8")


def detect_vacuum_axis(cell, coords_cart):
    """自动扫描 x, y, z 轴，识别最大连续无原子空隙所在的真空层指向轴"""
    axis_names = ['x', 'y', 'z']
    max_gaps = []

    for axis_idx in range(3):
        vals = np.sort(coords_cart[:, axis_idx])
        cell_len = np.linalg.norm(cell[axis_idx])

        # 内部相邻原子最大间距
        diffs = np.diff(vals)
        max_internal_gap = np.max(diffs) if len(diffs) > 0 else 0.0

        # 跨周期边界间隙
        periodic_gap = (vals[0] + cell_len) - vals[-1]
        actual_max_gap = max(max_internal_gap, periodic_gap)
        max_gaps.append(actual_max_gap)

    vac_axis_idx = int(np.argmax(max_gaps))
    vac_axis_name = axis_names[vac_axis_idx]
    return vac_axis_idx, vac_axis_name, max_gaps[vac_axis_idx]


def run_wf_workflow(args=None):
    """🚀 VASPFLOW MODE: 表面功函数 (Work Function) 静态计算环境自动化装配"""
    base_dir = Path(".")
    raw_args = list(args or [])
    gga_sel = None
    vdw_choice = None          # None=沿用母版, 0=关闭, 其它=对应 IVDW 值
    kept = []
    for a in raw_args:
        if a.startswith("--gga="):
            gga_sel = a.split("=", 1)[1].upper()
        elif a in ("--novdw", "--no-vdw", "--nod3"):
            vdw_choice = 0
        elif a.startswith("--vdw="):
            from dispersion import parse_spec
            vdw_choice = parse_spec(a.split("=", 1)[1])
        elif a in ("--vdw", "--d3"):
            vdw_choice = 12
        elif a == "--no-ask":
            gga_sel = gga_sel or "PE"
        else:
            kept.append(a)
    args = kept
    target_folder = args[0] if (args and len(args) > 0) else "wf"

    print("\n" + "=" * 90)
    # 泛函先定：PBEsol 时目录名用 wf_sol（与 PBE 的 wf/ 分开，便于 report 选择）
    _gga = gga_sel if gga_sel in ('PE', 'PS') else ask_gga('PE', interactive=True)
    if gga_sel is not None and gga_sel not in ('PE', 'PS'):
        print(f"  [!] --gga 只支持 PE / PS（收到 {gga_sel}），沿用 PE")
        _gga = 'PE'
    # 色散校正：问一次；选了具体方法就把方法名写进目录名，避免不同泛函/色散结果混在一起
    _vdw_explicit = vdw_choice is not None
    if vdw_choice is None:
        from dispersion import ask_dispersion
        vdw_choice = ask_dispersion(default=None, interactive=True)

    custom_dir = bool(kept) and kept[0] != "wf"
    if not custom_dir:
        if _gga == 'PS':
            target_folder = 'wf_sol'
            print(f"[*] 使用 PBEsol -> 输出目录改为 ./{target_folder}/")
        from dispersion import suffix_for, label_for
        _sfx = suffix_for(vdw_choice)
        if _sfx:
            target_folder = f"{target_folder}{_sfx}"
            print(f"[*] 色散校正 = {label_for(vdw_choice)} -> 输出目录改为 ./{target_folder}/")
    target_dir = base_dir / target_folder        # 目录名可能刚被改成 wf_sol，必须重算

    print(f" ⚡ VASPFLOW WF: 表面功函数与静电势分析环境构建 ➡️ [ 目标域: ./{target_folder}/ ]")
    print("=" * 90)

    # 1. 结构资产交割 (优先 CONTCAR，降级 POSCAR)
    src_structure = base_dir / "CONTCAR" if (base_dir / "CONTCAR").exists() and (base_dir / "CONTCAR").stat().st_size > 0 else base_dir / "POSCAR"
    if not src_structure.exists() or src_structure.stat().st_size == 0:
        print("[-] 错误: 当前目录下未检测到有效的 CONTCAR 或 POSCAR 结构资产！")
        return

    target_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src_structure, target_dir / "POSCAR")
    print(f"[*] 结构模型载入完成: {src_structure.name} ➡️ ./{target_folder}/POSCAR")

    # 2. 读取晶胞与几何（解析走共享内核），自动检测真空层指向轴
    cell, _wf_elements, _wf_counts, coords_cart = read_poscar_geometry(src_structure)
    if cell is None:
        print("[-] 错误: 无法解析结构文件的晶胞与坐标！")
        return

    vac_axis_idx, vac_axis_name, max_gap = detect_vacuum_axis(cell, coords_cart)
    print(f"    • 自动检出真空层指向轴: 【{vac_axis_name.upper()} 轴】 (连续真空区域跨度: {max_gap:.3f} Å)")

    # 3. 平移可继承的必要环境资产
    inherited_files = ["INCAR", "POTCAR", "KPOINTS", "vasp_slurm.sh", "CHGCAR"]
    for f in inherited_files:
        src_f = base_dir / f
        if src_f.exists() and src_f.stat().st_size > 0:
            shutil.copy2(src_f, target_dir / f)
            print(f"  [+] 继承关键运行资产: {f}")

    # 若未找到 POTCAR 则调用 vaspkit 生成（同时检查非空，避免残留 0 字节文件抑制生成）
    _potcar = target_dir / "POTCAR"
    if not _potcar.exists() or _potcar.stat().st_size == 0:
        print(f"  [*] 未检测到有效 POTCAR，正在调用 vaspkit 103 生成...")
        subprocess.run(['vaspkit'], cwd=target_dir, input="103\n", text=True, capture_output=True)

    # 4. INCAR 参数覆盖与功函数标签注入
    inherited_algo = get_inherited_algo()
    overrides = {
        'NSW': 0,               # 静态自洽计算
        'IBRION': -1,
        'ALGO': inherited_algo, # 继承母版优化器，防止自洽发散
        'LWAVE': ".FALSE.",
        'LCHARG': ".TRUE.",     # 保留电荷密度
        'LVTOT': ".TRUE.",      # 输出总局域静电势 LOCPOT
        'LVHAR': ".TRUE.",      # 输出 Hartree 静电势 (推荐用于计算真空能级)
        'LDIPOL': ".TRUE.",     # 开启表面偶极矩修正
        'IDIPOL': vac_axis_idx + 1  # 对应真空层轴 (1:x, 2:y, 3:z)
    }

    overrides['GGA'] = _gga
    print(f"  [+] 交换关联泛函: GGA = {_gga}"
          + ("  (PBEsol)" if _gga == 'PS' else "  (PBE)"))

    # 继承精细 FFT 空间网格
    grid = get_fft_grid_from_outcar(".")
    if grid:
        overrides.update(grid)
        print(f"  [+] 成功继承母版精细 FFT 空间网格: {grid}")

    dest_incar = target_dir / "INCAR"
    if not dest_incar.exists():
        dest_incar.touch()

    # 移除结构弛豫标签与动力学标签
    to_disable = [
        'ISIF', 'EDIFFG', 'POTIM', 'SPRING', 'IMAGES',
        'LCLIMB', 'ICHAIN', 'IOPT', 'MDALGO', 'SMASS', 'TEBEG', 'TEEND',
        # VASP 的 XC_FOCK_READER 按前缀读 GGA，GGA_COMPAT 会被当成第二个泛函标签，
        # 报 "Only one functional can be specified with the GGA or METAGGA tag"
        'GGA_COMPAT',
    ]
    # 色散校正（D2 / D3-zero / D3-BJ / TS / TS-HI / MBD / dDsC / D4 …）
    # PBEsol（GGA=PS）与 IVDW 共存会让 VASP 报 "Only one functional"，由
    # apply_dispersion 自动注释掉 IVDW。
    from dispersion import apply_dispersion
    apply_dispersion(overrides, to_disable, vdw_choice, incar_path=dest_incar)
    smart_modify_incar(dest_incar, overrides, to_disable=to_disable)
    strip_paren_descriptions(dest_incar)   # 避免 ISYM 等行的注释里 "GGA" 被 VASP 误读
    print(f"  [√] 功函数专用 INCAR 配置就绪 (已激活 LVHAR/LVTOT 及 {vac_axis_name.upper()} 轴偶极修正)")

    print("\n" + "=" * 90)
    print(f"[√] 🎉 功函数静态计算环境装配大功告成！执行目录: {target_dir.resolve()}/")
    print("=" * 90)

    # 5. 可选自动派发 Slurm 计算 (统一收归至 TaskSubmitter)
    slurm_script = target_dir / "vasp_slurm.sh"
    if slurm_script.exists():
        sub_choice = input("\n[?] 是否立即调用 sbatch 提交该作业？ (y/n, 回车默认 y): ").strip().lower() or 'y'
        if sub_choice == 'y':
            TaskSubmitter.submit_job(target_dir, "vasp_slurm.sh", desc="WF Work Function")
