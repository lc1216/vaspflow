# -*- coding: utf-8 -*-
import os
import sys
import re
import shutil
import hashlib
import subprocess
from itertools import combinations, permutations
from pathlib import Path
from external import run_vaspkit

try:
    from core import parse_poscar, setup_magmom_and_u, smart_modify_incar, TM_DATA
except ImportError:
    raise ImportError("严重错误: 未能导入 core.py 核心解析模块！") from None

try:
    import spglib
    from ase.io import read as ase_read
    from ase.io import write as ase_write
    SPGLIB_AVAILABLE = True
except ImportError:
    SPGLIB_AVAILABLE = False

from .sym_cluster import (equivalent_members, rank_clusters, describe_cluster,
                          enumerate_patterns, pattern_label,
                          bridge_map, is_bridged, describe_bridges,
                          enumerate_bridge_chains)

try:
    from ui import TaskSubmitter
except ImportError:
    TaskSubmitter = None


def get_crystal_system(num):
    if 1 <= num <= 2: return "三斜晶系 (Triclinic)"
    if 3 <= num <= 15: return "单斜晶系 (Monoclinic)"
    if 16 <= num <= 74: return "正交晶系 (Orthorhombic)"
    if 75 <= num <= 142: return "四方晶系 (Tetragonal)"
    if 143 <= num <= 167: return "三方晶系 (Trigonal)"
    if 168 <= num <= 194: return "六方晶系 (Hexagonal)"
    if 195 <= num <= 230: return "立方晶系 (Cubic)"
    return "未知晶系"


# =========================================================================
# 造样共用助手（单点位模式与多元共掺杂模式共用，避免两套 INCAR 逻辑漂移）
# =========================================================================

def _run_vaspkit_potcar(tp):
    """在子目录内用 vaspkit 103 生成 POTCAR；没装 vaspkit 时给提示而不是崩掉"""
    if shutil.which("vaspkit") is None:
        print("      [!] 未检测到 vaspkit，跳过 POTCAR 生成（请手动放入 POTCAR）。")
        return False
    ok, msg = run_vaspkit(tp, "103\n")
    if not ok:
        print(f"      [!] vaspkit 生成 POTCAR 失败: {msg}")
    return ok


def _stage_common_files(base_dir, tp):
    """把母版的 KPOINTS / slurm 脚本平移进子目录（存在才拷）"""
    for f in ["KPOINTS", "vasp_slurm.sh"]:
        if (base_dir / f).exists():
            shutil.copy2(base_dir / f, tp / f)


def _cluster_from_atom_ids(atoms, candidates, atom_ids, cart, cell_mat,
                           bridges=None, bridge_mode="chain", bridge_symbol="O"):
    """把用户输入的原子编号解释成一组被取代的位点。

    规则（按需求放宽后）：
      * 第一个位点只要是**母体元素的原子**即可（通常取不等价代表）；
      * 其余位点**不要求**是不等价代表、**不要求**与第一个同属一个等价类——
        同类、隔壁团、镜像/反演等价原子都可以；
      * 唯一硬约束：相邻两个位点必须由 ``bridge_symbol`` 桥接（或按 clique 全连接）。

    返回 ``(cluster 字典 或 None, 错误说明)``。
    """
    n_atoms = len(atoms)
    low = [i + 1 for i in atom_ids if i < 0 or i >= n_atoms]
    if low:
        return None, f"原子编号越界: {low}（结构里只有 {n_atoms} 个原子，编号从 1 开始）"
    if len(set(atom_ids)) != len(atom_ids):
        return None, "同一个原子编号重复出现了。"
    if not atom_ids:
        return None, "至少要给一个原子编号。"

    wrong_el = [f"{i + 1}({atoms[i].symbol})" for i in atom_ids
                if atoms[i].symbol not in candidates]
    if wrong_el:
        return None, (f"原子 {wrong_el} 不是所选母体元素（{', '.join(candidates)}）的原子；"
                      f"掺杂只能替换母体原子。")

    if bridges and len(atom_ids) >= 2:
        ids = sorted(atom_ids)
        if bridge_mode == "clique":
            missing = [(a + 1, b + 1) for a, b in combinations(ids, 2) if (a, b) not in bridges]
        else:
            missing = [(a + 1, b + 1) for a, b in zip(ids, ids[1:]) if (a, b) not in bridges]
        if missing:
            return None, (f"这些相邻位点之间没有 {bridge_symbol} 桥接: "
                          + ", ".join(f"{a}-{b}" for a, b in missing)
                          + f"；可以换位点、把 cutoff 调大，或输入 none 关闭该约束。")

    metrics = describe_cluster(list(atom_ids), cart, cell_mat)
    return {"reps": list(atom_ids), **metrics}, None


def _list_bridge_partners(seed, atoms, dataset, bridges, candidates):
    """列出与 seed 通过桥接元素相连的**母体元素**原子（含同类/等价镜像原子）。

    返回 ``[{idx, same_class, distance, via}]``，按距离升序。
    """
    from .sym_cluster import mic_distance          # 局部导入，避免顶层多引一个名字
    symbols = atoms.get_chemical_symbols()
    cart = atoms.get_positions()
    cell = atoms.get_cell()
    seed_class = int(dataset.equivalent_atoms[seed])
    out = []
    for (a, b), via in (bridges or {}).items():
        if seed not in (a, b):
            continue
        other = b if a == seed else a
        if other == seed or symbols[other] not in candidates:
            continue
        out.append({
            "idx": other,
            "same_class": int(dataset.equivalent_atoms[other]) == seed_class,
            "distance": mic_distance(cart[seed], cart[other], cell),
            "via": via,
        })
    out.sort(key=lambda r: r["distance"])
    return out


def _prompt_batch_submit(created, master_folder_name, script_name="vasp_slurm.sh"):
    """造样完成后，一次性批量提交所有构型（sym 不等待、不做后处理）。"""
    ready = [(name, tp) for name, tp in created if (tp / script_name).exists()]
    if not ready:
        return []
    if TaskSubmitter is None:
        print("[!] 未能导入 ui.TaskSubmitter，跳过批量提交。")
        return []

    print(f"\n[*] 可批量提交的构型: {len(ready)} 个")
    for name, _ in ready[:10]:
        print(f"    · {name}")
    if len(ready) > 10:
        print(f"    · ...（另有 {len(ready) - 10} 个）")

    if not TaskSubmitter.confirm_submit(f"[?] 是否立即批量提交这 {len(ready)} 个作业？ (y/n, 回车默认 y): "):
        print("[*] 已跳过提交。之后可自行批量提交：")
        print(f'    for d in ./{master_folder_name}/*/; do (cd "$d" && sbatch {script_name}); done')
        return []

    queue = [(name, tp, "sym") for name, tp in ready]
    submitted = TaskSubmitter.submit_batch(queue, script_name)
    if submitted:
        print(f"\n[√] 已提交 {len(submitted)} 个作业：")
        for name, _dir, jid in submitted:
            print(f"    · {name:<30s} -> Job {jid}")
    else:
        print("[!] 没有作业被成功提交（--no-submit 演练模式，或 sbatch 报错，详见上方输出）。")
    return submitted


def _read_parent_spin_and_u(base_incar):
    """从母版 INCAR 取 ISPIN 与 LDAUU（LDAUU 按母版元素顺序返回列表）"""
    parent_ispin, parent_ldauu_vals = "1", None
    if not base_incar.exists():
        return parent_ispin, parent_ldauu_vals
    try:
        with open(base_incar, 'r', encoding='utf-8', errors='ignore') as inf:
            for line in inf:
                line_clean = line.replace('\xa0', ' ').split('#')[0].split('!')[0].split('(')[0].strip()
                if '=' in line_clean:
                    k, v = map(str.strip, line_clean.split('=', 1))
                    if k.upper() == 'ISPIN':
                        parent_ispin = v.split()[0]
                    if k.upper() == 'LDAUU':
                        parent_ldauu_vals = v.split()
    except Exception:
        pass
    return parent_ispin, parent_ldauu_vals


def _ask_mixing():
    """交互设置 AMIX / AMIX_MAG（用于抑制 SCF 电荷震荡）"""
    print("\n[*] 请设置电荷与磁矩线性混合参数 (用于抑制SCF电荷震荡):")
    print("   -> 💡 提示: 一般 AMIX_MAG 是 AMIX 的 2 到 4 倍。")
    mix_input = input("   -> 请输入 AMIX 和 AMIX_MAG (以空格或逗号分隔, 例如 '0.1 0.4', 回车默认 '0.2 0.8'): ").strip()
    amix_val, amix_mag_val = "0.2", "0.8"
    if mix_input:
        mix_parts = [p.strip() for p in re.split(r'[,\s]+', mix_input) if p.strip()]
        if len(mix_parts) >= 2:
            amix_val = mix_parts[0]
            amix_mag_val = mix_parts[1]
        elif len(mix_parts) == 1:
            amix_val = mix_parts[0]
            try:
                amix_mag_val = str(float(amix_val) * 4)
            except ValueError:
                pass
    print(f"      [√] 注入混合矩阵: AMIX={amix_val}, AMIX_MAG={amix_mag_val}, (BMIX/BMIX_MAG 将锁定为 0.0001以强行抑制长波震荡)")
    return amix_val, amix_mag_val


def _write_ordered_poscar(atoms_orig, atoms_mod, tp):
    """把 atoms_mod 按"原始元素出现顺序"重排后写 POSCAR。

    保证元素块连续（VASP 的惯例）；新增元素紧跟在它替换掉的那个元素之后。
    空位模式（原子数变少、没有新元素）只会照原顺序重排。
    """
    if len(atoms_mod) == len(atoms_orig):
        replacements = {i: a.symbol for i, a in enumerate(atoms_mod)
                        if a.symbol != atoms_orig[i].symbol}
    else:
        replacements = {}

    orig_order = []
    for a in atoms_orig:
        if a.symbol not in orig_order:
            orig_order.append(a.symbol)

    desired_order = []
    for el in orig_order:
        if el not in desired_order:
            desired_order.append(el)
        for idx, new_sym in replacements.items():
            if (atoms_orig[idx].symbol == el and new_sym not in orig_order
                    and new_sym not in desired_order):
                desired_order.append(new_sym)
    for a in atoms_mod:                       # 兜底：理论上不会命中
        if a.symbol not in desired_order:
            desired_order.append(a.symbol)

    new_indices = []
    for el in desired_order:
        new_indices.extend([i for i, a in enumerate(atoms_mod) if a.symbol == el])
    ordered = atoms_mod[new_indices]
    ase_write(str(tp / "POSCAR"), ordered, format="vasp", direct=True)
    return ordered


def _inherit_incar_child(base_dir, base_incar, tp, original_poscar,
                         parent_ispin, parent_ldauu_vals,
                         amix_val, amix_mag_val, context_name):
    """复制母版 INCAR 并按 ISPIN 继承/修正自旋与 LDAU 设定。

    * 母版 ISPIN=2：用母版 LDAUU（长度对得上时）覆盖 TM 默认 U，写 MAGMOM/LDAU 数组；
      派生结构已无过渡金属时**显式禁用**整套 LDAU，否则会与新的元素列表错位。
    * 母版 ISPIN=1：只写 ISPIN/AMIX/BMIX，并禁用所有自旋与 LDAU 标签。
    """
    if not base_incar.exists():
        return False
    shutil.copy2(base_incar, tp / "INCAR")
    p_elements, p_counts, p_has_tm, _, _ = parse_poscar(tp / "POSCAR")

    overrides = {}
    to_disable = []

    if parent_ispin == "2":
        shared_u_dict = {el: data['u_default'] for el, data in TM_DATA.items()}
        orig_el, _, _, _, _ = parse_poscar(original_poscar)
        if parent_ldauu_vals and len(parent_ldauu_vals) == len(orig_el):
            for el, u_val_str in zip(orig_el, parent_ldauu_vals):
                try:
                    shared_u_dict[el] = float(u_val_str)
                except ValueError:
                    pass

        mag_str, ldaul, ldauu, ldauj = setup_magmom_and_u(
            p_elements, p_counts, p_has_tm,
            context_name=context_name,
            u_dict=shared_u_dict
        )
        overrides['ISPIN'] = 2
        # 无过渡金属时 setup_magmom_and_u 返回空串，绝不能写出无值的 MAGMOM 行
        if mag_str:
            overrides['MAGMOM'] = mag_str
        overrides['AMIX'] = amix_val
        overrides['BMIX'] = "0.0001"
        overrides['AMIX_MAG'] = amix_mag_val
        overrides['BMIX_MAG'] = "0.0001"

        if p_has_tm:
            overrides.update({
                'LDAU': ".TRUE.", 'LDAUTYPE': 2,
                'LDAUL': ldaul, 'LDAUU': ldauu, 'LDAUJ': ldauj
            })
        else:
            to_disable.extend(['LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ'])
    else:
        overrides['ISPIN'] = 1
        overrides['AMIX'] = amix_val
        overrides['BMIX'] = "0.0001"
        to_disable.extend(['MAGMOM', 'LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ',
                           'AMIX_MAG', 'BMIX_MAG'])

    smart_modify_incar(tp / "INCAR", overrides, to_disable=to_disable)
    # 含 f 元素时 LMAXMIX 必须为 6（smart_modify_incar 也会按同目录 POSCAR 自动补）
    from core import apply_f_block_lmaxmix
    apply_f_block_lmaxmix(tp / "INCAR", p_elements)
    return True


def _print_classes(atoms, dataset, elements):
    """打印指定元素的不等价位点，以及每个位点的**全部等价原子**"""
    symbols = atoms.get_chemical_symbols()
    classes_by_el, order = {}, []
    for el in elements:
        classes = equivalent_members(dataset.equivalent_atoms, symbols, element=el)
        classes_by_el[el] = classes
        order.extend(classes)
        print(f"\n✨ 元素 【{el}】: {len(classes)} 个不等价位点")
        for i, cls in enumerate(classes, 1):
            rep = cls["members"][0]
            members = ", ".join(str(m + 1) for m in cls["members"])
            print(f"   [{i}] 代表原子 {rep + 1:<3d} | Wyckoff={dataset.wyckoffs[rep]:<4s} "
                  f"| 点群对称性={dataset.site_symmetry_symbols[rep]:<6s} "
                  f"| 等价原子 {len(cls['members'])} 个: {members}")
    return classes_by_el, order


def _ask_bridging(atoms, symbols, cart, cell_mat, candidates):
    """询问共掺位点的桥接连通约束（默认：由 O 桥接，链式）。

    返回 ``(bridge_symbol, cutoff, mode, bridges)``；用户选择"不约束"时 bridges 为空 dict。
    """
    present = sorted(set(symbols))
    # 桥接元素默认取母体元素之外的 O；没有 O 就退回任意存在的元素
    default_bridge = "O" if "O" in present else next((s for s in present if s not in candidates), present[0])
    print("\n[*] 共掺位点连通性约束（两个被取代的位点必须由桥接元素相连）")
    raw = input(f"   -> 桥接元素 (回车默认 {default_bridge}; 输入 none 表示不约束): ").strip()
    if raw.lower() in ("none", "no", "n", "无"):
        print("      [·] 已跳过桥接约束。")
        return None, None, "chain", {}
    bridge_symbol = raw or default_bridge
    if bridge_symbol not in present:
        print(f"      [!] 结构里没有 {bridge_symbol}，跳回默认 {default_bridge}。")
        bridge_symbol = default_bridge

    raw = input("   -> M–桥接元素 键长上限 cutoff (Å, 回车默认 2.4): ").strip()
    try:
        cutoff = float(raw) if raw else 2.4
    except ValueError:
        print("      [!] 输入非数字，使用默认 2.4 Å。")
        cutoff = 2.4

    raw = input("   -> 连通模式 [1] 链式(相邻两对)  [2] 全连接(任意两对) (回车默认 1): ").strip()
    mode = "clique" if raw == "2" else "chain"

    # 只认"同种母体元素–桥接元素–同种母体元素"，即 Fe–O–Fe 这种桥连
    bridges = bridge_map(symbols, cart, cell_mat, bridge_symbol, cutoff,
                         host_symbols=candidates)
    pair_kinds = "、".join(f"{el}–{bridge_symbol}–{el}" for el in candidates)
    print(f"      桥接方式: {pair_kinds}（M–{bridge_symbol}–M' 这种混搭不算）")
    n_pairs = len(bridges)
    print(f"      [√] 已建立桥接图: {bridge_symbol} (cutoff {cutoff} Å) -> {n_pairs} 对 "
          f"{'/'.join(candidates)} 原子相连; 模式={'链式' if mode == 'chain' else '全连接'}")
    if n_pairs == 0:
        print(f"      [!] 没有找到任何 {pair_kinds} 桥接，稍后候选团会为空；可考虑加大 cutoff。")
    return bridge_symbol, cutoff, mode, bridges


def _show_partners(seed, partners, candidates):
    """打印"与第一个位点通过桥接元素相连的母体原子"清单"""
    if not partners:
        print(f"      [-] 没有找到与 {seed + 1} 号原子通过桥接元素相连的 "
              f"{'/'.join(candidates)} 原子；可以只掺这一个位点，或加大 cutoff。")
        return
    print(f"      [*] 与 {seed + 1} 号原子通过桥接元素相连的 {'/'.join(candidates)} 原子"
          f"（共 {len(partners)} 个，按距离升序）:")
    for p in partners:
        tag = "同一等价类" if p["same_class"] else "不同等价类"
        via = "/".join(str(v + 1) for v in p["via"])
        print(f"        · 原子 {p['idx'] + 1:<4d} ({tag}, d={p['distance']:.3f} Å, via {via})")


def _expand_single_seed(atoms, dataset, candidates, seed_idx, bridges,
                        cart, cell_mat, bridge_mode, bridge_symbol):
    """只给了一个原子编号时：列出与它桥接相连的母体原子，允许再挑 0-2 个。

    校验（母体元素 / 越界 / 重复 / 桥接）都在本层就地做，输错只重问这一句。
    """
    partners = _list_bridge_partners(seed_idx, atoms, dataset, bridges, candidates)
    _show_partners(seed_idx, partners, candidates)
    if not partners:
        return [seed_idx]

    n_atoms = len(atoms)
    while True:
        raw = input("      -> 还要掺入哪些原子？输入原子编号（逗号分隔，最多再 2 个；"
                    "回车 = 只掺这一个）: ").strip()
        if not raw:
            return [seed_idx]
        more = [int(x) - 1 for x in re.split(r'[,\s]+', raw) if x.isdigit()]
        if len(more) > 2:
            print(f"      [-] 最多再选 2 个（当前给了 {len(more)} 个）。")
            continue
        out_of_range = [i + 1 for i in more if not (0 <= i < n_atoms)]
        if out_of_range:
            print(f"      [-] 原子编号越界: {out_of_range}（结构共 {n_atoms} 个原子）。")
            continue
        wrong_el = [f"{i + 1}({atoms[i].symbol})" for i in more
                    if atoms[i].symbol not in candidates]
        if wrong_el:
            print(f"      [-] 原子 {wrong_el} 不是母体元素（{'/'.join(candidates)}）；"
                  f"掺杂只能替换母体原子。")
            continue
        trial = [seed_idx] + more
        if len(set(trial)) != len(trial):
            print("      [-] 同一个原子编号重复出现了。")
            continue
        _, err = _cluster_from_atom_ids(atoms, candidates, trial, cart, cell_mat,
                                        bridges, bridge_mode, bridge_symbol)
        if err:
            print(f"      [-] {err}")
            continue
        return trial


def _symmetry_operations(atoms, symprecs=(0.01, 0.05)):
    """按从严到松的 ``symprec`` 依次求对称操作，返回 ``[(ops, symprec), ...]``。

    操作里**含纯平移**（超胞里同一晶位的镜像）。取不到时对应项 ops 为 None。
    """
    cell = (atoms.get_cell(), atoms.get_scaled_positions(), atoms.get_atomic_numbers())
    out = []
    for sp in symprecs:
        try:
            data = spglib.get_symmetry(cell, symprec=sp)
            ops = [(R.tolist(), t.tolist())
                   for R, t in zip(data["rotations"], data["translations"])]
            out.append((ops or None, sp))
        except Exception:
            out.append((None, sp))
    return out


def _pick_symmetry_ops(atoms, verbose=True):
    """挑一组用于判重的对称操作。

    优先用严判据；只有当严判据只剩恒等时才放宽 ``symprec``，并明确告知。
    判重必须用**母体**的群——掺杂后的结构多半是 P1，用它判重等于不判。
    """
    cands = _symmetry_operations(atoms)
    for ops, sp in cands:
        if ops and len(ops) > 1:
            if verbose:
                print(f"\n6. 对称性判重基准: symprec={sp} 找到 {len(ops)} 个操作（含纯平移）")
                strict = cands[0]
                if strict[1] != sp:
                    n0 = len(strict[0]) if strict[0] else 0
                    print(f"    （更严的 symprec={strict[1]} 只找到 {n0} 个，已放宽到 {sp}；"
                          f"畸变较大时可接受）")
            return ops, sp

    ops, sp = next(((o, s) for o, s in cands if o), (None, None))
    if verbose:
        if ops:
            print(f"\n6. 对称性搜索只找到恒等操作（symprec={sp}）——判重无法生效。")
            print("    👉 若这是**母体**结构，说明畸变超过 symprec；")
            print("       若你给的是**已掺杂**的结构，请改用母体（未掺杂）POSCAR 运行：")
            print("       掺杂后多为 P1，此时任何判重都不会合并。")
        else:
            print("\n6. 取不到对称信息（spglib 不可用？），跳过对称性判重。")
    return ops, sp


def _position_lookup(frac, tol=1e-3):
    """把分数坐标建成"容差网格"，用于在对称操作下找回原子索引"""
    grid = {}
    for idx, f in enumerate(frac):
        key = tuple(int(round((x % 1.0) / tol)) for x in f)
        grid.setdefault(key, []).append(idx)
    n = int(round(1.0 / tol))

    def find(pos):
        base = [int(round((x % 1.0) / tol)) for x in pos]
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    key = ((base[0] + dx) % n, (base[1] + dy) % n, (base[2] + dz) % n)
                    for idx in grid.get(key, ()):
                        if all(abs((frac[idx][k] - pos[k] + 0.5) % 1.0 - 0.5) <= tol * 2
                               for k in range(3)):
                            return idx
        return None

    return find


def _decoration_key(assignment, frac, ops, tol=1e-3):
    """把"哪几个原子被换成什么"在全部对称操作下取最小表示，用于判重。

    两个装饰等价 ⟺ 存在一个对称操作把其中一个映射成另一个。
    """
    if not ops:
        return None
    find = _position_lookup(frac, tol)
    best = None
    for R, t in ops:
        mapped = []
        ok = True
        for idx, el in assignment.items():
            f = frac[idx]
            pos = [sum(R[i][j] * f[j] for j in range(3)) + t[i] for i in range(3)]
            j = find(pos)
            if j is None:
                ok = False
                break
            mapped.append((j, el))
        if not ok:
            continue
        key = tuple(sorted(mapped))
        if best is None or key < best:
            best = key
    return best


def _run_stepwise_codoping(atoms, dataset, base_dir, parent_dir, master_folder_name,
                           poscar_path, base_incar):
    """分步 O 桥连共掺：元素 1 铺满每个不等价位点，元素 2..n 放到与前者 O 桥连的原子上。

    枚举量 = Σ(每个不等价位点的桥接链数目)。例如 3 个不等价 Fe、每个有 2 个 O 桥连
    的 Fe 伙伴、掺 2 个元素 -> 3 x 2 = 6 个结构。
    """
    symbols = atoms.get_chemical_symbols()
    cell_mat = [[float(x) for x in row] for row in atoms.get_cell()]
    cart = [[float(x) for x in p] for p in atoms.get_positions()]

    # 1) 母体元素
    present = sorted(set(symbols))
    while True:
        raw = input(f"\n1. 请输入要参与置换的母体元素 (可多个, 逗号分隔; 结构里有: "
                    f"{', '.join(present)}): ").strip()
        candidates = [el.strip() for el in re.split(r'[,\s]+', raw) if el.strip()]
        bad = [el for el in candidates if el not in present]
        if candidates and not bad:
            break
        print(f"[-] 错误: 元素 {bad or '(未输入)'} 不在当前结构中，请重新输入。")

    # 2) 不等价位点（元素 1 就铺在这些点上）
    _classes_by_el, classes = _print_classes(atoms, dataset, candidates)
    if not classes:
        print("[-] 没有不等价位点，流程结束。")
        return

    # 3) 桥接约束
    bridge_symbol, cutoff, bridge_mode, bridges = _ask_bridging(
        atoms, symbols, cart, cell_mat, candidates)
    if not bridges:
        print("[-] 分步取代依赖桥接关系；当前没有可用的桥接图，流程结束。")
        return

    # 4) 置换元素：顺序有意义——第 1 个进不等价位点，后面的沿 O 桥接链往后放
    while True:
        raw = input(f"\n4. 请输入置换元素（顺序即落位顺序：第 1 个 -> 不等价位点，"
                    f"第 2 个 -> 与它 O 桥连的原子；1-3 个）: ").strip()
        dopants = [el.strip() for el in re.split(r'[,\s]+', raw) if el.strip()]
        if 1 <= len(dopants) <= 3:
            break
        print("[-] 需要 1-3 个元素。")

    # 5) 枚举桥接链 x 元素全排列（含 Al/Gd 互换）
    plan = []            # [(class_index, seed, chain, assignment)]
    for ci, cls in enumerate(classes):
        seed = cls["members"][0]
        for ch in enumerate_bridge_chains(seed, bridges, len(dopants)):
            for perm in permutations(dopants):
                plan.append((ci, seed, list(ch), {idx: el for el, idx in zip(perm, ch)}))

    print(f"\n5. 分步取代枚举（{' → '.join(dopants)}，含元素互换）:")
    for ci, cls in enumerate(classes):
        seed = cls["members"][0]
        n_here = sum(1 for (c2, _s, _ch, _a) in plan if c2 == ci)
        n_chain = len(enumerate_bridge_chains(seed, bridges, len(dopants)))
        print(f"   [位点 {ci + 1}] {dopants[0]}@{seed + 1:<4d} "
              f"(Wyckoff={dataset.wyckoffs[seed]}) -> O 桥连链 {n_chain} 条 "
              f"x 元素排列 {len(list(permutations(dopants)))} 种 = {n_here} 个结构")
    print(f"   候选合计 {len(plan)} 个结构")
    if not plan:
        print(f"[-] 没有任何位点找到 O 桥连伙伴（cutoff={cutoff} Å）；"
              f"可加大 cutoff 或换桥接元素。")
        return

    # 6) 判重：先用对称性（母体的群，含纯平移/旋转）比，再在建目录后用 POSCAR 逐字节比
    ops, used_sp = _pick_symmetry_ops(atoms)
    frac = [[float(x) for x in f] for f in atoms.get_scaled_positions()]
    unique, sym_dups = [], []
    if ops:
        keys = [_decoration_key(item[3], frac, ops) for item in plan]
        counts = {}
        for k in keys:
            if k is not None:
                counts[k] = counts.get(k, 0) + 1
        seen_keys = {}
        for item, k in zip(plan, keys):
            if k is not None and k in seen_keys:
                sym_dups.append((item, seen_keys[k]))
                continue
            if k is not None:
                seen_keys[k] = item
            unique.append((item, counts.get(k, 1) if k is not None else 1))
        print(f"   剔除 {len(sym_dups)} 个对称等价构型，剩 {len(unique)} 个")
        for item, keeper in sym_dups[:8]:
            print(f"   [=] {_assign_desc(item[3])} 与 {_assign_desc(keeper[3])} 等价")
        if len(sym_dups) > 8:
            print(f"   [=] ...（另有 {len(sym_dups) - 8} 个等价结构）")
    else:
        unique = [(item, 1) for item in plan]

    total_writings = sum(size for _item, size in unique)
    print(f"\n7. 候选 {len(plan)} 个 -> 不等价 {len(unique)} 个"
          + (f"；每个不等价类的等价写法：{sorted({s for _i, s in unique})}"
             if len({s for _i, s in unique}) > 1 else f"（每类 {total_writings // max(1, len(unique))} 种写法）"))
    for i, (item, size) in enumerate(unique, 1):
        print(f"   [{i:2d}] {_assign_desc(item[3])}"
              + (f"   （另 {size - 1} 种等价写法）" if size > 1 else ""))

    # 7) 混合参数 + 确认
    amix_val, amix_mag_val = _ask_mixing()
    confirm = input(f"\n[?] 确认创建上述 {len(unique)} 个子目录到 ./{master_folder_name}/ ? "
                    f"(y/n, 回车默认 y): ").strip().lower()
    if confirm in ['n', 'no']:
        print("[-] 操作已取消。")
        return

    parent_dir.mkdir(parents=True, exist_ok=True)
    parent_ispin, parent_ldauu_vals = _read_parent_spin_and_u(base_incar)

    built = []
    seen_poscar = {}
    byte_dups = []
    for i, ((_ci, _seed, _chain, assignment), _orbit) in enumerate(unique, 1):
        sub_folder_name = f"p{i:02d}_{pattern_label(assignment)}"
        tp = parent_dir / sub_folder_name
        tp.mkdir(exist_ok=True)

        atoms_mod = atoms.copy()
        for idx, el in assignment.items():
            atoms_mod[idx].symbol = el
        _write_ordered_poscar(atoms, atoms_mod, tp)
        _stage_common_files(base_dir, tp)
        _inherit_incar_child(base_dir, base_incar, tp, poscar_path,
                             parent_ispin, parent_ldauu_vals,
                             amix_val, amix_mag_val,
                             context_name=f"共掺杂-{sub_folder_name}")
        _run_vaspkit_potcar(tp)

        # POSCAR 逐字节判重：内容完全一致的就是同一个结构，删掉后建的那个
        poscar_text = (tp / "POSCAR").read_text(encoding="utf-8", errors="ignore")
        h = hashlib.sha256(poscar_text.encode("utf-8")).hexdigest()
        if h in seen_poscar:
            byte_dups.append((sub_folder_name, seen_poscar[h]))
            shutil.rmtree(tp, ignore_errors=True)
            print(f"  [=] {sub_folder_name}/ 与 {seen_poscar[h]} 的 POSCAR 完全相同，已剔除")
            continue
        seen_poscar[h] = sub_folder_name

        print(f"  [√] {sub_folder_name}/  "
              f"({' + '.join(f'{el}@{idx + 1}' for idx, el in sorted(assignment.items()))})")
        built.append((sub_folder_name, tp))

    print(f"\n[√] 🎉 共 {len(built)} 个共掺杂构型已收纳至 `./{master_folder_name}/` 目录下！")
    if sym_dups or byte_dups:
        print(f"    [·] 判重汇总: 候选 {len(plan)} 个 -> 对称性剔除 {len(sym_dups)} 个 "
              f"-> POSCAR 重复剔除 {len(byte_dups)} 个 -> 最终 {len(built)} 个")
    return _prompt_batch_submit(built, master_folder_name)


def _assign_desc(assignment):
    """`{17: 'Al', 18: 'Gd'}` -> `Al@17 + Gd@18`"""
    return " + ".join(f"{el}@{idx + 1}" for idx, el in sorted(assignment.items()))


def _run_cluster_codoping(atoms, dataset, base_dir, parent_dir, master_folder_name,
                          poscar_path, base_incar):
    """近距离不等价原子团 · 多元共掺杂枚举。

    流程：选母体元素 → 列出各自的不等价位点与等价原子 → 按「团内两两距离之和最小」
    给出 Top-N 候选团（每类取一个代表原子）→ 你选一个团 → 输入置换元素
    （元素个数 = 要置换的原子数）→ **完全枚举**「选位点 × 元素落位」→ 每个方式一个子目录。
    """
    symbols = atoms.get_chemical_symbols()
    cell_mat = [[float(x) for x in row] for row in atoms.get_cell()]
    cart = [[float(x) for x in p] for p in atoms.get_positions()]

    # 1) 母体元素（要被置换掉的那些原子的元素）
    present = sorted(set(symbols))
    while True:
        raw = input(f"\n1. 请输入要参与置换的母体元素 (可多个, 逗号分隔; 结构里有: {', '.join(present)}): ").strip()
        candidates = [el.strip() for el in re.split(r'[,\s]+', raw) if el.strip()]
        bad = [el for el in candidates if el not in present]
        if candidates and not bad:
            break
        print(f"[-] 错误: 元素 {bad or '(未输入)'} 不在当前结构中，请重新输入。")

    # 2) 列出不等价位点（含全部等价原子）
    classes_by_el, classes = _print_classes(atoms, dataset, candidates)
    n_classes = len(classes)
    if n_classes < 2:
        print("[-] 只有 1 个不等价位点，没有可枚举的团，流程结束。")
        return

    # 2b) 桥接连通性约束：共掺的位点必须由 O（或你指定的元素）相连
    bridge_symbol, bridge_cutoff, bridge_mode, bridges = _ask_bridging(
        atoms, symbols, cart, cell_mat, candidates)

    # 3) 团大小 k
    default_k = min(3, n_classes)
    while True:
        raw = input(f"\n3. 团内位点数 k (2-{n_classes}, 回车默认 {default_k})"
                    f"  [也可以直接在这里输入原子编号，如 18,22,26 自选团]: ").strip()
        if not raw:
            k = default_k
            break
        if raw.isdigit() and 2 <= int(raw) <= n_classes:
            k = int(raw)
            break
        ids = [x for x in re.split(r'[,\s]+', raw) if x]
        if ids and all(x.isdigit() for x in ids):
            picked = [int(x) - 1 for x in ids]
            if len(picked) == 1:
                picked = _expand_single_seed(atoms, dataset, candidates, picked[0], bridges,
                                             cart, cell_mat, bridge_mode, bridge_symbol)
            chosen, err = _cluster_from_atom_ids(atoms, candidates, picked, cart, cell_mat,
                                                 bridges, bridge_mode, bridge_symbol)
            if chosen is not None:
                chosen["bridge_note"] = describe_bridges(picked, bridges)
                _show_chosen_cluster(chosen, classes, dataset, symbols, from_ids=True)
                return _continue_with_dopants(atoms, classes, chosen["reps"], dataset, symbols,
                                              base_dir, parent_dir, master_folder_name,
                                              poscar_path, base_incar, cart, cell_mat,
                                              bridges, bridge_mode, bridge_symbol)
            print(f"[-] {err}")
            continue
        print("[-] 输入无效：请输入 2 以上的整数，或逗号分隔的原子编号（只给一个也可）。")

    # 4) Top-N 候选团（先按距离多取一些，再按桥接约束筛）
    ranked = rank_clusters([c["members"] for c in classes], cart, cell_mat, k=k, top_n=30)
    if not ranked:
        print("[-] 未能构造候选团（等价类不足或晶胞异常），流程结束。")
        return
    if bridges:
        kept = [c for c in ranked if is_bridged(c["reps"], bridges, bridge_mode)]
        dropped = len(ranked) - len(kept)
        ranked = kept[:5]
        if dropped:
            print(f"[*] 桥接约束（{bridge_symbol}，{bridge_mode}）筛掉了 {dropped} 个候选团。")
        if not ranked:
            print(f"[-] 没有任何候选团满足「由 {bridge_symbol} 桥接」的约束。")
            relaxed = input("    是否忽略桥接约束、继续按距离给候选团？ (y/n, 回车默认 n): "
                            ).strip().lower()
            if relaxed not in ('y', 'yes'):
                return
            bridges, bridge_mode = {}, "chain"
            ranked = rank_clusters([c["members"] for c in classes], cart, cell_mat,
                                   k=k, top_n=5)
    else:
        ranked = ranked[:5]

    print(f"\n4. 距离最近的 {len(ranked)} 个候选团（k={k}，按团内两两距离之和升序）:")
    for i, cand in enumerate(ranked, 1):
        reps = cand["reps"]
        ids = ", ".join(str(r + 1) for r in reps)
        wl = "/".join(dataset.wyckoffs[r] for r in reps)
        bdesc = describe_bridges(reps, bridges) if bridges else "（未启用桥接约束）"
        print(f"   [{i}] 代表原子 {ids:<18s} | Wyckoff={wl:<20s} "
              f"| 总距离 {cand['total']:.3f} Å | 最远 {cand['max']:.3f} Å")
        print(f"        桥接: {bdesc}")
        for r in reps:
            cls = next(c for c in classes if r in c["members"])
            members = ", ".join(str(m + 1) for m in cls["members"])
            print(f"        · 原子 {r + 1:<3d}({symbols[r]}): 等价原子 {members}")
    while True:
        raw = input(f"   -> 选择要操作的团 (1-{len(ranked)}, 回车默认 1；"
                    f"也可直接输入原子编号如 18,22,26 自选): ").strip() or "1"
        if raw.isdigit() and 1 <= int(raw) <= len(ranked):
            chosen = ranked[int(raw) - 1]
            print(f"   [√] 已选候选团 [{raw}]")
            break
        ids = [x for x in re.split(r'[,\s]+', raw) if x]
        if ids and all(x.isdigit() for x in ids):
            picked = [int(x) - 1 for x in ids]
            if len(picked) == 1:
                picked = _expand_single_seed(atoms, dataset, candidates, picked[0], bridges,
                                             cart, cell_mat, bridge_mode, bridge_symbol)
            chosen, err = _cluster_from_atom_ids(atoms, candidates, picked, cart, cell_mat,
                                                 bridges, bridge_mode, bridge_symbol)
            if chosen is not None:
                chosen["bridge_note"] = describe_bridges(picked, bridges)
                _show_chosen_cluster(chosen, classes, dataset, symbols, from_ids=True)
                break
            print(f"[-] {err}")
            continue
        print("[-] 输入无效：请输入团序号，或逗号分隔的原子编号（只给一个也可）。")

    sites = chosen["reps"]
    return _continue_with_dopants(atoms, classes, sites, dataset, symbols,
                                  base_dir, parent_dir, master_folder_name,
                                  poscar_path, base_incar, cart, cell_mat,
                                  bridges, bridge_mode, bridge_symbol)


def _show_chosen_cluster(chosen, classes, dataset, symbols, from_ids=False):
    """打印（自选或候选的）团的信息"""
    reps = chosen["reps"]
    ids = ", ".join(str(r + 1) for r in reps)
    wl = "/".join(dataset.wyckoffs[r] for r in reps)
    tag = "按原子编号自选" if from_ids else "候选团"
    print(f"\n   [√] 已选定{tag}: {ids} | Wyckoff={wl} "
          f"| 总距离 {chosen['total']:.3f} Å | 最远 {chosen['max']:.3f} Å")
    if chosen.get("bridge_note"):
        print(f"        桥接: {chosen['bridge_note']}")
    for r in reps:
        cls = next(c for c in classes if r in c["members"])
        members = ", ".join(str(m + 1) for m in cls["members"])
        print(f"        · 原子 {r + 1:<3d}({symbols[r]}): 等价原子 {members}")


def _continue_with_dopants(atoms, classes, sites, dataset, symbols,
                           base_dir, parent_dir, master_folder_name,
                           poscar_path, base_incar, cart, cell_mat,
                           bridges=None, bridge_mode="chain", bridge_symbol="O"):
    """团确定之后的流程：选置换元素 → 完全枚举（按桥接约束筛）→ 建目录 → 可选批量提交"""
    # 5) 置换元素（个数 = 置换的原子数）
    while True:
        raw = input(f"\n5. 请输入置换元素 (1-{len(sites)} 个, 逗号分隔, 如 Al,Gd): ").strip()
        dopants = [el.strip() for el in re.split(r'[,\s]+', raw) if el.strip()]
        if 1 <= len(dopants) <= len(sites):
            break
        print(f"[-] 需要 1-{len(sites)} 个元素（元素个数就是要置换的原子数）。")

    # 6) 完全枚举：选位点 × 元素落位
    patterns = enumerate_patterns(sites, dopants)
    no_bridge = []
    effective = []
    for p in patterns:
        p["noop_sites"] = [idx for idx, el in p["assignment"].items() if atoms[idx].symbol == el]
        p["bridged"] = is_bridged(p["assignment"].keys(), bridges, bridge_mode)
        if len(p["noop_sites"]) == len(p["assignment"]):
            continue                       # 全是原元素，等于没改
        if bridges and not p["bridged"]:
            no_bridge.append(p)            # 不满足"由 X 桥接"的约束
            continue
        effective.append(p)

    print(f"\n6. 置换方式完全枚举（选位点 × 元素落位）共 {len(patterns)} 种，"
          f"其中 {len(effective)} 种可生成:")
    if no_bridge:
        print(f"   [!] 因不满足「由 {bridge_symbol} 桥接」被剔除 {len(no_bridge)} 种："
              + ", ".join("+".join(f"{el}@{i + 1}" for i, el in sorted(p["assignment"].items()))
                          for p in no_bridge[:5])
              + (" ..." if len(no_bridge) > 5 else ""))
    for i, p in enumerate(patterns, 1):
        desc = " + ".join(f"{el}@{idx + 1}" for idx, el in sorted(p["assignment"].items()))
        if len(p["noop_sites"]) == len(p["assignment"]):
            tag = "   [=] 全部位点都是原元素，跳过"
        elif bridges and not p["bridged"]:
            tag = f"   [×] 无 {bridge_symbol} 桥接，跳过"
        elif p["noop_sites"]:
            tag = f"   [!] 其中 {len(p['noop_sites'])} 个位点与原元素相同"
        else:
            tag = ""
        print(f"   [{i:2d}] {desc}{tag}")

    if not effective:
        print("\n[-] 输入的元素与原位点元素完全相同，所有方式都不会改变结构，流程结束。")
        return

    # 6b) 对称性判重：同一装饰可能由不同位点对/不同元素顺序生成多次
    ops, _used_sp = _pick_symmetry_ops(atoms)
    if ops:
        frac = [[float(x) for x in f] for f in atoms.get_scaled_positions()]
        keys = [_decoration_key(p["assignment"], frac, ops) for p in effective]
        counts = {}
        for k in keys:
            if k is not None:
                counts[k] = counts.get(k, 0) + 1
        seen_keys, kept, merges = {}, [], []
        for p, k in zip(effective, keys):
            if k is not None and k in seen_keys:
                merges.append((p, seen_keys[k]))
                continue
            if k is not None:
                seen_keys[k] = p
            kept.append((p, counts.get(k, 1) if k is not None else 1))
        print(f"   对称性判重: 剔除 {len(merges)} 个等价构型，剩 {len(kept)} 个")
        for p, keeper in merges[:8]:
            print(f"   [=] {_assign_desc(p['assignment'])} 与 "
                  f"{_assign_desc(keeper['assignment'])} 等价")
        if len(merges) > 8:
            print(f"   [=] ...（另有 {len(merges) - 8} 个）")
        effective = kept
    else:
        effective = [(p, 1) for p in effective]

    # 7) 混合参数 + 确认
    amix_val, amix_mag_val = _ask_mixing()
    confirm = input(f"\n[?] 确认创建上述 {len(effective)} 个子目录到 ./{master_folder_name}/ ? "
                    f"(y/n, 回车默认 y): ").strip().lower()
    if confirm in ['n', 'no']:
        print("[-] 操作已取消。")
        return

    parent_dir.mkdir(parents=True, exist_ok=True)
    parent_ispin, parent_ldauu_vals = _read_parent_spin_and_u(base_incar)

    built = []
    for i, (p, _orbit) in enumerate(effective, 1):
        sub_folder_name = f"p{i:02d}_{pattern_label(p['assignment'])}"
        tp = parent_dir / sub_folder_name
        tp.mkdir(exist_ok=True)

        atoms_mod = atoms.copy()
        for idx, new_sym in p["assignment"].items():
            atoms_mod[idx].symbol = new_sym
        _write_ordered_poscar(atoms, atoms_mod, tp)
        _stage_common_files(base_dir, tp)
        _inherit_incar_child(base_dir, base_incar, tp, poscar_path,
                             parent_ispin, parent_ldauu_vals,
                             amix_val, amix_mag_val,
                             context_name=f"共掺杂-{sub_folder_name}")
        _run_vaspkit_potcar(tp)

        desc = " + ".join(f"{el}@{idx + 1}" for idx, el in sorted(p["assignment"].items()))
        print(f"  [√] {sub_folder_name}/  ({desc})")
        built.append((sub_folder_name, tp))

    print(f"\n[√] 🎉 共 {len(built)} 个共掺杂构型已收纳至 `./{master_folder_name}/` 目录下！")
    print(f"    👉 只处理了你选择的那个团；其余候选团没有生成任何目录。")
    return _prompt_batch_submit(built, master_folder_name)


def run_sym_workflow(args):
    print("\n======================================================================================")
    print(" 🔮 VASPFLOW SYM 模块: 晶体空间群拓扑与原子占位对称性深度解析")
    print("======================================================================================")

    base_dir = Path(".")
    # 目标收纳总文件夹：传入参数即为文件夹名，未传默认为 sym
    master_folder_name = args[0] if (args and len(args) > 0) else "sym"
    parent_dir = base_dir / master_folder_name

    # 已有 sym 结果目录：检查计算任务与报告（不要求当前目录有 POSCAR）
    if parent_dir.is_dir():
        try:
            from .sym_report import has_calc_subdirs, check_existing_sym_folder
            if has_calc_subdirs(parent_dir):
                check_existing_sym_folder(parent_dir)
                return
        except Exception as e:
            print(f"[-] 检查已有 sym 目录失败: {e!r}")
            return

    if not SPGLIB_AVAILABLE:
        print("[-] 核心错误: 对称性分析功能强依赖 spglib 和 ase 模块！")
        print("    👉 请先在超算 python 环境中执行: pip install spglib ase")
        return

    # 严格读取当前目录下的 POSCAR
    poscar_path = base_dir / "POSCAR"
    if not poscar_path.exists() or poscar_path.stat().st_size == 0:
        print("[-] VASPFLOW 错误: 当前目录下未检测到有效的 POSCAR 结构文件！")
        return

    base_incar = base_dir / "INCAR"

    try:
        print(f"[*] 正在精密流式加载结构质心并构建晶胞矩阵: POSCAR...")
        atoms = ase_read(str(poscar_path))
        cell = (atoms.get_cell(), atoms.get_scaled_positions(), atoms.get_atomic_numbers())
        
        print("-" * 102)
        symprec_input = input("[?] 请输入晶格对称性检索容忍度偏差 symprec (支持 0.02, 0.001 等, 回车默认 0.01): ").strip()
        symprec_val = float(symprec_input) if symprec_input else 0.01
        print(f"[*] 正在以精度 【{symprec_val}】 唤醒 spglib 核心群分析引擎...")
        print("-" * 102)
        
        dataset = spglib.get_symmetry_dataset(cell, symprec=symprec_val)
        if not dataset:
            print("[-] 错误: spglib 对称性矩阵变换反演失败，请检查 POSCAR 晶格几何是否规整。")
            return
            
        sg_num = dataset.number
        sg_symbol = dataset.international
        crystal_system = get_crystal_system(sg_num)
        
        print(f"\n🏛  【整体晶体群拓扑指标】")
        print(f"  -> 目标结构源 : POSCAR")
        print(f"  -> 空间群符号 : {sg_symbol}")
        print(f"  -> 空间群编号 : No. {sg_num}")
        print(f"  -> 所属晶体系统: {crystal_system}")
        print(f"  -> 输出归档域 : ./{master_folder_name}/")
        print("-" * 102)
        
        unique_elements = []
        for sym in atoms.get_chemical_symbols():
            if sym not in unique_elements:
                unique_elements.append(sym)
        
        for el in unique_elements:
            print(f"\n✨ 元素 【{el:2s}】 的原子点群占位与对称性分析:")
            print("-" * 102)
            print(f" {'Atom_ID':^9} | {'Wyckoff':^9} | {'Site Symmetry':^15} | {'Fractional Coordinates (x, y, z)':^45}")
            print("-" * 102)
            for idx, atom in enumerate(atoms):
                if atom.symbol == el:
                    wyckoff_letter = dataset.wyckoffs[idx]
                    site_sym = dataset.site_symmetry_symbols[idx]
                    coord = atoms.get_scaled_positions()[idx]
                    coord_str = f"{coord[0]:12.6f} {coord[1]:12.6f} {coord[2]:12.6f}"
                    print(f" {idx+1:^9d} | {wyckoff_letter:^9} | {site_sym:^15} | {coord_str:^45}")
            print("-" * 102)
            
        print("\n" + "=" * 102)
        print(" 造样模式:")
        print("  [1] 单点位：空位 / 替换（原有逻辑，每个不等价位点各造一个）")
        print("  [2] 近距离不等价原子团 · 多元共掺杂枚举（新增，可选团、可选置换数）")
        mode = input("[?] 请选择 (1/2, 回车默认 n 只看对称性): ").strip().lower()
        if mode == '2':
            print("\n[*] 枚举方式:")
            print("  [1] 分步取代：元素1 铺满每个不等价位点，元素2..n 放到与前者 O 桥连的原子上"
                  "（默认）")
            print("  [2] 团内全排列：在近邻团的 k 个位点里做「选位点 × 元素落位」的完全枚举")
            kind = input("[?] 请选择 (1/2, 回车默认 1): ").strip()
            if kind == '2':
                _run_cluster_codoping(atoms, dataset, base_dir, parent_dir,
                                      master_folder_name, poscar_path, base_incar)
            else:
                _run_stepwise_codoping(atoms, dataset, base_dir, parent_dir,
                                       master_folder_name, poscar_path, base_incar)
            try:
                from .sym_report import announce_after_creation
                if parent_dir.is_dir():
                    announce_after_creation(parent_dir)
            except Exception as e:
                print(f"  [!] 生成 sym 报告失败: {e!r}")
            return
        if mode != '1':
            print("[*] SYM 分析流程正常结束。")
            return

        while True:
            target_el_input = input("\n1. 请输入准备进行造样操作的靶向元素群 (如 Fe,Na): ").strip()
            target_elements = [el.strip() for el in re.split(r'[,\s]+', target_el_input) if el.strip()]
            
            invalid_elements = [el for el in target_elements if not any(atom.symbol == el for atom in atoms)]
            if not invalid_elements and target_elements: 
                break
            print(f"[-] 错误: 元素 {invalid_elements} 并不存在于当前晶格结构中，请重新输入。")

        eq_atoms = dataset.equivalent_atoms
        wyckoffs = dataset.wyckoffs
        site_symmetries = dataset.site_symmetry_symbols
        
        all_ineq_sites = {}
        total_folder_count = 0
        
        print(f"\n[+] 💡 正在对目标元素群进行多维对称性扫描...")
        for target_el in target_elements:
            ineq_sites = {}
            for idx, atom in enumerate(atoms):
                if atom.symbol == target_el:
                    eq_id = eq_atoms[idx]
                    if eq_id not in ineq_sites:
                        ineq_sites[eq_id] = {
                            'rep_idx': idx,
                            'wyckoff': wyckoffs[idx],
                            'site_sym': site_symmetries[idx],
                            'all_indices': []  
                        }
                    ineq_sites[eq_id]['all_indices'].append(idx)
            all_ineq_sites[target_el] = ineq_sites
            total_folder_count += len(ineq_sites)
            
            print(f"  -> 元素 【{target_el:2s}】: 包含 {len(ineq_sites)} 组不等价对称性点位")
            site_counter = 1
            for eq_id, info in ineq_sites.items():
                print(f"     └─ 点位 [{target_el}{site_counter}]: 组内等价原子数={len(info['all_indices'])} | 代表原子 ID={info['rep_idx']+1:<3d} | Wyckoff位置={info['wyckoff']} | 点群对称性={info['site_sym']:<6s}")
                site_counter += 1

        print("\n2. 请选择造样操作类型:")
        print("  [1] 删除 (Vacancy 缺陷造样 - 移除对应点位的目标原子，构造单空位)")
        print("  [2] 替换 (Doping  掺杂造样 - 将对应点位的目标原子替换为新元素)")
        action_choice = input("  请输入选项序号 (1/2): ").strip()
        
        if action_choice == '1':
            action_type = 'vacancy'
            new_el = None
        elif action_choice == '2':
            action_type = 'replace'
            new_el = input("   -> 请输入要替换引入的新元素种类 (如 Sc): ").strip()
        else:
            print("[-] 输入无效，智能化造样流终止。")
            return

        max_eq_len = max(len(info['all_indices']) for target_el in target_elements for info in all_ineq_sites[target_el].values())
        target_eq_idx = 0
        if max_eq_len > 1:
            print(f"\n   -> [等价位点控件] 检测到所选元素组内存在多个等价原子 (最大组内原子数: {max_eq_len})。")
            eq_idx_input = input(f"   -> 请指定操作每个不等价组内的第几个原子 (1-{max_eq_len}, 回车默认 1): ").strip()
            if eq_idx_input.isdigit() and 1 <= int(eq_idx_input) <= max_eq_len:
                target_eq_idx = int(eq_idx_input) - 1
                print(f"      [√] 已锁定: 将操作各个等价组内的第 {target_eq_idx + 1} 个原子。")
            else:
                print(f"      [!] 输入非预期或越界，自动回退操作组内的第 1 个代表原子。")

        amix_val, amix_mag_val = _ask_mixing()

        # 创建指定的收纳总目录
        parent_dir.mkdir(parents=True, exist_ok=True)

        parent_ispin, parent_ldauu_vals = _read_parent_spin_and_u(base_incar)

        print(f"\n>>> 正在向 ./{master_folder_name}/ 统一收纳域中并行派发 {total_folder_count} 个独立计算子目录...")
        
        created = []
        for target_el in target_elements:
            ineq_sites = all_ineq_sites[target_el]
            site_counter = 1
            
            for eq_id, info in ineq_sites.items():
                eq_list = info['all_indices']
                safe_idx = target_eq_idx if target_eq_idx < len(eq_list) else len(eq_list) - 1
                op_idx = eq_list[safe_idx]
                
                sub_folder_name = f"{target_el}{site_counter}_vacancy" if action_type == 'vacancy' else f"{target_el}{site_counter}"
                tp = parent_dir / sub_folder_name
                tp.mkdir(exist_ok=True)
                
                atoms_mod = atoms.copy()
                if action_type == 'vacancy':
                    del atoms_mod[op_idx]
                else:
                    atoms_mod[op_idx].symbol = new_el
                _write_ordered_poscar(atoms, atoms_mod, tp)
                _stage_common_files(base_dir, tp)
                _inherit_incar_child(base_dir, base_incar, tp, poscar_path,
                                     parent_ispin, parent_ldauu_vals,
                                     amix_val, amix_mag_val,
                                     context_name=f"缺陷/掺杂体系-{sub_folder_name}")
                if (tp / "POSCAR").exists():
                    _run_vaspkit_potcar(tp)
                    
                print(f"  [√] 子计算域构建完成: ./{master_folder_name}/{sub_folder_name}/ (操作全局第 {op_idx+1} 号原子)")
                created.append((sub_folder_name, tp))
                site_counter += 1
            
        print(f"\n[√] 🎉 所有不等价占位文件夹已成功收纳至 `./{master_folder_name}/` 目录下！")
        _prompt_batch_submit(created, master_folder_name)
        try:
            from .sym_report import announce_after_creation
            if parent_dir.is_dir():
                announce_after_creation(parent_dir)
        except Exception as e:
            print(f"  [!] 生成 sym 报告失败: {e!r}")
        
    except Exception as e:
        print(f"[-] 解析过程中发生未知异常: {e}")
