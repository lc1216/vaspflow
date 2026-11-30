# -*- coding: utf-8 -*-
import re
import shutil
import subprocess
from pathlib import Path
from core import parse_poscar, setup_magmom_and_u, smart_modify_incar, TM_DATA


def apply_vaspkit_kpoints(target_dir, kspace_val):
    if str(kspace_val).strip() in ["0", "0.0", ""]:
        subprocess.run(['vaspkit'], cwd=target_dir, input="102\n1\n1 1 1\n", text=True, capture_output=True)
    else:
        subprocess.run(['vaspkit'], cwd=target_dir, input=f"102\n2\n{kspace_val}\n", text=True, capture_output=True)


def read_incar_value(incar_path, key):
    """读 INCAR 里某个键的生效值（只看未注释的行，取最后一次出现），找不到返回 None。

    会去掉行尾的 `(...)` 说明文字：VASP 不把括号当注释，但我们的模板里普遍用
    `LREAL = .FALSE.  (Projection operators: automatic)` 这种写法，取值时不该
    把说明文字也算进去。
    """
    p = Path(incar_path)
    if not p.exists():
        return None
    pattern = re.compile(rf"^\s*{re.escape(key)}\s*=\s*([^#!\n]+)", re.IGNORECASE)
    val = None
    try:
        with open(p, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                m = pattern.match(line)
                if m:
                    raw = m.group(1)
                    raw = raw.split('(')[0]          # 去掉行内括号说明（可能重复出现）
                    val = raw.strip()
    except OSError:
        return None
    return val


def potcar_recommended_encut(potcar_path):
    """读 POTCAR 里所有 ENMAX，返回推荐的 ENCUT = int(1.3 × max(ENMAX))。

    1.3 倍是 VASP 社区的通行走法：足够覆盖 POTCAR 自带截断能之上的收敛需求，
    又不会像 1.5 倍那样白白增加机时。读不到 POTCAR 或没有 ENMAX 时返回 None，
    调用方应据此保留 INCAR 里的原值。
    """
    p = Path(potcar_path)
    if not p.exists():
        return None
    enmax_vals = []
    try:
        with open(p, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if "ENMAX" in line:
                    m = re.search(r"ENMAX\s*=\s*([\d\.]+)", line)
                    if m:
                        enmax_vals.append(float(m.group(1)))
    except OSError:
        return None
    return int(max(enmax_vals) * 1.3) if enmax_vals else None


IBRION_HINTS = {
    1: "准牛顿（构建 Hessian）。适合：自由度少 + 体系硬 + 要变胞（ISIF=3 的小/中单胞、半导体氧化物）",
    2: "共轭梯度 CG（不用曲率）。适合：自由度多 + 体系软 + 只弛豫原子（大 slab、超胞、非晶）",
    3: "阻尼 MD。最稳但慢：CG 与准牛顿都失败时用，POTIM 取 0.1~0.3",
}


def suggest_ibrion(isif=None, n_free=None):
    """按"自由度少 + 体系硬 + 要变胞 -> 1 / 自由度多 + 体系软 + 只弛豫原子 -> 2"给建议。"""
    if isif == 3:
        return 1
    if isif == 2:
        return 1 if (n_free is not None and n_free <= 12) else 2
    return 2


def ask_ibrion(default=2, isif=None, n_free=None, note=None):
    """交互选择 IBRION，并打印适用场景提示。返回 1/2/3。"""
    sug = suggest_ibrion(isif, n_free)
    print("\n[*] 离子弛豫算法 IBRION ——")
    for k in sorted(IBRION_HINTS):
        mark = "   <-- 建议" if k == sug else ""
        print(f"      [{k}] {IBRION_HINTS[k]}{mark}")
    if isif == 3:
        print("      💡 本次是变胞弛豫 (ISIF=3)：通常选 1（准牛顿），CG 在硬晶胞上容易")
        print("         出现 'ZBREND: fatal error in bracketing' 或能量平坦但不收敛")
    elif isif == 2:
        print("      💡 本次只弛豫原子 (ISIF=2)：大体系/表面用 2；小体系且要精修可用 1")
    if note:
        print(f"      💡 {note}")
    raw = input(f"  [?] 选择 IBRION (1/2/3, 回车默认 {default}): ").strip() or str(default)
    if raw not in ("1", "2", "3"):
        print(f"  [!] 无法识别 '{raw}'，回落到默认 {default}")
        raw = str(default)
    val = int(raw)
    print(f"      [√] IBRION = {val}（{IBRION_HINTS[val].split('。')[0]}）")
    return val


def resolve_metal_smearing(elements, only_metals, user_inputs, what="体系"):
    """纯金属体系用金属展宽：ISMEAR 固定为 1，SIGMA 交互输入（默认 0.2）。

    只在"所有元素都是金属"（`parse_poscar` 的 only_metals，或调用方自行判定的
    "基底全金属"）时启用，否则返回 None，保持 INCAR 模板原值。

    `what` 只影响提示文字（cell/geo 用"体系"，surf 用"基底"）。

    交互结果会写回 `user_inputs['sigma']`，因此：
    * `cell` 只问一次；
    * `defect_opt` 那种在循环里反复调用 `deploy_single_cell_calc` 的流程也只问一次。
    """
    if not only_metals:
        return None
    sig = user_inputs.get('sigma')
    if sig is None:
        print(f"\n[*] 检测到{what}仅含金属元素（{' '.join(elements)}），按金属处理：")
        print("    ISMEAR 将自动设为 1（Methfessel-Paxton），SIGMA 请你确认。")
        raw = input("  [?] 输入 SIGMA（eV，回车默认 0.2）: ").strip() or "0.2"
        try:
            sig = float(raw)
        except ValueError:
            print(f"  [!] 无法解析 '{raw}'，回落到默认值 0.2")
            sig = 0.2
        if sig <= 0:
            print("  [!] SIGMA 必须为正数，回落到默认值 0.2")
            sig = 0.2
        user_inputs['sigma'] = sig
    return sig


def ask_vdw(default=None, interactive=True):
    """问是否加色散校正。

    返回 None=沿用母版 / False=关闭 / True=开启 DFT-D3(BJ) IVDW=11。
    """
    if not interactive:
        return default
    print("\n[*] 色散校正（IVDW / DFT-D3）——")
    print("      [1] 沿用母版 INCAR 的设置（默认）")
    print("      [2] 关闭色散校正（吸附/层状体系建议保留，vacuum 弛豫可关）")
    print("      [3] 开启 DFT-D3(BJ)：IVDW = 11（母版没设时用）")
    raw = input("  [?] 选择 (1/2/3, 回车默认 1): ").strip() or "1"
    if raw == "2":
        return False
    if raw == "3":
        return True
    if raw != "1":
        print(f"  [!] 无法识别 {raw}，沿用母版")
    return None


def deploy_single_cell_calc(target_dir, base_dir, spin_choice, user_inputs, parent_ldauu_vals=None, inherit_parent_incar=False, vdw=None):
    """
    通用单胞计算环境装配（保持完全解耦）:
    - inherit_parent_incar=False: 原版标准逻辑，由 vaspkit 101 全新生成 INCAR (供 cell_opt, geo_opt 等调用)
    - inherit_parent_incar=True : 深度克隆模式，直接继承 base_dir 的 INCAR (供 defect_opt 高通量调用，保留 AMIX/NELMIN/混合参数)
    """
    target_dir.mkdir(parents=True, exist_ok=True)

    # 1. 组装 POTCAR 与 KPOINTS
    subprocess.run(['vaspkit'], cwd=target_dir, input="103\n", text=True, capture_output=True)
    apply_vaspkit_kpoints(target_dir, user_inputs.get('kspace', '0'))

    # 2. 拷贝集群 Slurm 作业脚本
    if (base_dir / "vasp_slurm.sh").exists() and base_dir.resolve() != target_dir.resolve():
        shutil.copy2(base_dir / "vasp_slurm.sh", target_dir / "vasp_slurm.sh")

    # 3. 处理 INCAR：继承母版 vs 全新模板
    parent_incar = base_dir / "INCAR"
    target_incar = target_dir / "INCAR"

    if inherit_parent_incar and parent_incar.exists() and parent_incar.stat().st_size > 0:
        shutil.copy2(parent_incar, target_incar)
    else:
        subprocess.run(['vaspkit'], cwd=target_dir, input="01\n101\nMGPUSR\n", text=True, capture_output=True)

    # 4. 解析目标 POSCAR 结构
    p_elements, p_counts, p_has_tm, _, p_only_metals = parse_poscar(target_dir / "POSCAR")

    # 4.5) 离子弛豫算法：问一次并缓存到 user_inputs['ibrion']，
    #      defect_opt 那种循环调用 deploy_single_cell_calc 的流程只问一次。
    #      必须在 overrides 之前算出来。
    if 'ibrion' not in user_inputs:
        user_inputs['ibrion'] = ask_ibrion(
            default=suggest_ibrion(user_inputs.get('isif')),
            isif=user_inputs.get('isif'),
        )
    try:
        _ibrion_val = int(user_inputs['ibrion'])
    except (TypeError, ValueError):
        _ibrion_val = int(suggest_ibrion(user_inputs.get('isif')))

    # 5. 组装动力学覆盖参数
    overrides = {
        'IBRION': _ibrion_val,
        'ISIF': int(user_inputs.get('isif', 3)),
        'ALGO': user_inputs.get('algo', 'Fast'),
        'NELM': int(user_inputs.get('nelm', 400)),
        'NSW': int(user_inputs.get('nsw', 400)),
        'EDIFF': user_inputs.get('ediff', '1E-05'),
        'EDIFFG': user_inputs.get('ediffg', '-3E-02'),
        'ISYM': int(user_inputs.get('isym', 0)),
        'LREAL': user_inputs.get('lreal', 'Auto')
    }

    # 继承模式下，同步对齐细节物理标签（确保强制激活并取消原版可能存在的注释）
    if inherit_parent_incar:
        extra_keys = [
            'encut', 'ismear', 'sigma', 'prec', 'amix', 'bmix', 
            'amix_mag', 'bmix_mag', 'voskown', 'nelmin', 'lasph', 'addgrid'
        ]
        for k in extra_keys:
            if k in user_inputs:
                overrides[k.upper()] = user_inputs[k]

    to_disable = []

    # POTCAR ENMAX 动态修正（若未显式指定 ENCUT）
    if 'encut' not in user_inputs:
        _enc = potcar_recommended_encut(target_dir / "POTCAR")
        if _enc:
            overrides['ENCUT'] = _enc

    # 5.5) 纯金属体系：自动切到金属展宽（ISMEAR=1），SIGMA 交互确认（默认 0.2）
    #      放在自旋分支之前 —— 纯金属无论开不开自旋都按金属展宽处理。
    metal_sigma = resolve_metal_smearing(p_elements, p_only_metals, user_inputs)
    if metal_sigma is not None:
        overrides['ISMEAR'] = 1
        overrides['SIGMA'] = f"{metal_sigma:g}"

    # 6. 处理自旋极化与 MAGMOM 重排
    if spin_choice == 'y':
        if p_only_metals:
            overrides['ISPIN'] = 1
            to_disable.extend(['MAGMOM', 'LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ'])
        else:
            shared_u_dict = {el: data['u_default'] for el, data in TM_DATA.items()}
            if parent_ldauu_vals and len(parent_ldauu_vals) == len(p_elements):
                for el, u_val_str in zip(p_elements, parent_ldauu_vals):
                    try:
                        shared_u_dict[el] = float(u_val_str)
                    except ValueError:
                        pass

            mag_str, ldaul, ldauu, ldauj = setup_magmom_and_u(p_elements, p_counts, p_has_tm, context_name="Relax-Cell", u_dict=shared_u_dict)
            overrides['ISPIN'] = 2
            # 无过渡金属时 setup_magmom_and_u 返回空串，绝不能写出无值的 MAGMOM 行
            if mag_str:
                overrides['MAGMOM'] = mag_str
            if p_has_tm:
                overrides.update({'LDAU': ".TRUE.", 'LDAUTYPE': 2, 'LDAUL': ldaul, 'LDAUU': ldauu, 'LDAUJ': ldauj})
    else:
        overrides['ISPIN'] = 1
        to_disable.extend(['MAGMOM', 'LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ'])

    # ---- 色散校正（IVDW / DFT-D3）----
    # vdw=None 沿用母版；False 关闭；True 开启 D3(BJ) IVDW=11
    _vdw_params = ['LUSE_VDW', 'VDW_S6', 'VDW_S8', 'VDW_A1', 'VDW_A2',
                   'VDW_RADIUS', 'VDW_R0', 'VDW_C6', 'VDW_D']
    if vdw is False:
        to_disable.append('IVDW')
        to_disable.extend(_vdw_params)
        print("  [√] 已关闭色散校正（注释 IVDW 与手动 vdW 参数）")
    elif vdw is True:
        _gga_now = (read_incar_value(target_incar, 'GGA') or '').upper()
        if _gga_now in ('PS', 'PS1', 'PS2'):
            # PBEsol 与 IVDW 共存会让 VASP 直接退出，这里连母版残留的 IVDW 一起注掉
            to_disable.append('IVDW')
            print("  [!] PBEsol(GGA=PS) 与 IVDW 冲突（VASP 会报 "
                  "\"Only one functional\"），已注释 IVDW、不开启色散")
        else:
            overrides['IVDW'] = 11
            to_disable.extend(_vdw_params)   # 避免和手写 vdW 参数混用
            print("  [√] 已开启 DFT-D3(BJ)：IVDW = 11")

    smart_modify_incar(target_incar, overrides, to_disable=to_disable)