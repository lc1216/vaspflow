# -*- coding: utf-8 -*-
"""模型构建模块（model）。

目前只有一种：**表面吸附模型**（surface_adsorption）。

用法
    python vaspflow.py model                      # 交互式，扫当前目录下各体系的 001/
    python vaspflow.py model --mol=H2O.mol2 --dist=2.0 --ref=1
    python vaspflow.py model --no-write           # 只预览不落盘

对每个 <体系>/001/CONTCAR（已优化的干净基底）：
  1. 读入指定分子（.mol2）
  2. 把选定的分子原子**旋转到分子最底部**（其余原子尽量远离基底）
  3. 让它正对基底表面**中心原子**的上方，z 距离 = 你给的值
  4. 产出 <体系>/001/<分子名>/  ：**只写 POSCAR**（结构）+ MODEL_INFO.txt（参数记录）

本模块只负责"造结构"，不生成 INCAR/KPOINTS/POTCAR/vasp_slurm.sh —— 那些属于
计算环节，由 surf / adsorb / cell 等命令按需生成。
"""
import re
import shutil
from pathlib import Path

import numpy as np

from esc.work_function.wf import read_poscar_geometry, detect_vacuum_axis

# mol2 里常见的非元素类型前缀
_SKIP_TYPES = {"Du", "LP", "Any", "Hal", "Het", "HEV", "Z", "X"}


def read_mol2(path):
    """解析 mol2，返回 dict(names, elements, coords)。

    coords 为 Å，元素取 atom type 里 '.' 之前的部分（O.3 -> O）。
    """
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"找不到分子文件: {path}")
    text = path.read_text(encoding="utf-8", errors="ignore").splitlines()

    names, elements, coords = [], [], []
    in_atom = False
    for ln in text:
        s = ln.strip()
        if s.upper().startswith("@<TRIPOS>ATOM"):
            in_atom = True
            continue
        if s.startswith("@<TRIPOS>"):
            in_atom = False
            continue
        if not in_atom or not s:
            continue
        parts = s.split()
        if len(parts) < 6:
            continue
        name = parts[1]
        try:
            x, y, z = float(parts[2]), float(parts[3]), float(parts[4])
        except ValueError:
            continue
        atype = parts[5]
        el = atype.split(".")[0]
        if not el or el in _SKIP_TYPES:
            el = re.sub(r"[^A-Za-z]", "", name)[:2] or "X"
        el = el[0].upper() + el[1:].lower() if len(el) > 1 else el.upper()
        names.append(name)
        elements.append(el)
        coords.append([x, y, z])

    if not coords:
        raise ValueError(f"{path} 里没有解析到 @<TRIPOS>ATOM 记录")
    return {"names": names, "elements": elements,
            "coords": np.array(coords, dtype=float)}


def _rotation_to_axis(vec, axis_idx=2):
    """构造把 vec 旋转到 +axis 方向的正交矩阵（Rodrigues 公式）。"""
    v = np.asarray(vec, dtype=float)
    n = np.linalg.norm(v)
    if n < 1e-12:
        return np.eye(3)
    v = v / n
    target = np.zeros(3)
    target[axis_idx] = 1.0
    if np.allclose(v, target):
        return np.eye(3)
    if np.allclose(v, -target):
        # 反向：绕任意垂直轴转 180°
        perp = np.zeros(3)
        perp[0 if axis_idx != 0 else 1] = 1.0
        return 2.0 * np.outer(perp, perp) - np.eye(3)
    w = np.cross(v, target)
    s = np.linalg.norm(w)
    c = float(np.dot(v, target))
    K = np.array([[0, -w[2], w[1]],
                  [w[2], 0, -w[0]],
                  [-w[1], w[0], 0]], dtype=float)
    return np.eye(3) + K + K @ K * ((1.0 - c) / (s * s))


def orient_molecule(coords, ref_idx, axis_idx=2, up=True):
    """以 ref_idx 为原点，把分子质心摆到 +axis（up=True）方向。

    效果：ref 原子成为分子里沿 axis **最低**的那个，其余原子尽量远离基底。
    """
    xyz = np.asarray(coords, dtype=float)
    ref = xyz[ref_idx].copy()
    shifted = xyz - ref
    centroid = shifted.mean(axis=0)
    vec = centroid if up else -centroid
    R = _rotation_to_axis(vec, axis_idx)
    return shifted @ R.T


def surface_center_atom(cart, cell, axis_idx=2, tol=1.0):
    """找基底"顶层里最靠近晶胞横向中心"的原子，返回 (索引, z_surface)。

    横向中心 = 晶胞中心在垂直于 axis 的两个方向上的投影（分数坐标 0.5, 0.5）。
    """
    cart = np.asarray(cart, dtype=float)
    cell = np.asarray(cell, dtype=float)
    lat = [i for i in range(3) if i != axis_idx]
    z = cart[:, axis_idx]
    top_z = float(np.max(z))
    top = [i for i in range(len(cart)) if z[i] >= top_z - tol]
    # 晶胞中心（笛卡尔）
    center = cell.sum(axis=0) * 0.5
    best = min(top, key=lambda i: float(np.hypot(*(cart[i, lat] - center[lat]))))
    z_surf = float(np.mean(z[top]))
    return int(best), z_surf


def build_adsorption(slab, mol, ref_idx, distance, axis_idx=2, mol_name="ads"):
    """把分子摆到基底中心原子正上方，返回 (cell, elements, counts, cart, info)。"""
    cell = np.asarray(slab["cell"], dtype=float)
    slab_cart = np.asarray(slab["cart"], dtype=float)
    slab_el = list(slab["elements"])
    slab_ct = list(slab["counts"])

    center_idx, z_surf = surface_center_atom(slab_cart, cell, axis_idx)
    mol_xyz = orient_molecule(mol["coords"], ref_idx, axis_idx, up=True)

    place = slab_cart[center_idx].copy()
    place[axis_idx] = z_surf + float(distance)
    mol_xyz = mol_xyz + place

    # 组分合并：同元素合并计数，保持 POSCAR 的元素顺序（基底元素在前）
    new_el, new_ct, new_cart = [], [], []
    for el, ct in zip(slab_el, slab_ct):
        new_el.append(el)
        new_ct.append(int(ct))
    new_cart.extend(slab_cart.tolist())

    for el, pos in zip(mol["elements"], mol_xyz):
        if el in new_el:
            new_ct[new_el.index(el)] += 1
        else:
            new_el.append(el)
            new_ct.append(1)
        new_cart.append(pos.tolist())

    # POSCAR 要求同元素连续 -> 重排
    per_atom = []
    for el, ct in zip(slab_el, slab_ct):
        per_atom.extend([el] * int(ct))
    mol_atoms = list(zip(mol["elements"], [tuple(p) for p in mol_xyz]))
    per_atom.extend([el for el, _ in mol_atoms])

    order = sorted(range(len(per_atom)), key=lambda i: new_el.index(per_atom[i]))
    final_cart = np.array([new_cart[i] for i in order], dtype=float)

    dist = float(final_cart[order.index(len(slab_cart) + ref_idx), axis_idx]) - z_surf
    info = {
        "center_idx": center_idx,
        "center_xyz": slab_cart[center_idx],
        "z_surface": z_surf,
        "ref_idx_global": order.index(len(slab_cart) + ref_idx),
        "distance": dist,
        "target_distance": float(distance),
        "n_slab": len(slab_cart),
        "n_mol": len(mol_xyz),
    }
    return cell, new_el, new_ct, final_cart, info


def write_poscar(path, cell, elements, counts, cart, comment="adsorption model"):
    """写一个普通 POSCAR（分数坐标，无 Selective dynamics）。"""
    frac = np.asarray(cart, dtype=float) @ np.linalg.inv(np.asarray(cell, dtype=float))
    frac = frac % 1.0
    lines = [comment, "1.0"]
    for row in np.asarray(cell, dtype=float):
        lines.append("  " + "  ".join(f"{v:.10f}" for v in row))
    lines.append("  " + "  ".join(elements))
    lines.append("  " + "  ".join(str(int(c)) for c in counts))
    lines.append("Direct")
    for f in frac:
        lines.append("  " + "  ".join(f"{v:.10f}" for v in f))
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")


def _find_systems(root: Path):
    """找 root/*/001/ 这样的体系目录。"""
    out = []
    try:
        subs = sorted([p for p in root.iterdir() if p.is_dir()])
    except OSError:
        return out
    for d in subs:
        if d.name.startswith("."):
            continue
        d001 = d / "001"
        if not d001.is_dir():
            continue
        for name in ("CONTCAR", "POSCAR"):
            p = d001 / name
            if p.exists() and p.stat().st_size > 0:
                out.append((d.name, d001, p))
                break
    return out


def _default_ref(mol):
    """默认参考原子：最重的那个（同重取第一个）。"""
    mass = {"H": 1, "C": 12, "N": 14, "O": 16, "F": 19, "S": 32, "Cl": 35, "Br": 80, "P": 31}
    best = max(range(len(mol["elements"])),
               key=lambda i: (mass.get(mol["elements"][i], 1), -i))
    return best


def _ask_ref_and_build(mol, mol_path, slab_path, out_dir: Path, dist_arg, ref_arg,
                       no_write, title):
    """公共流程：选贴面原子 -> 选距离 -> 构建 -> 写 POSCAR + MODEL_INFO。返回 True 表示成功。"""
    print(f"\n[*] 分子: {mol_path}   原子数 {len(mol['elements'])}   "
          f"元素 {' '.join(mol['elements'])}")
    for i, (nm, el) in enumerate(zip(mol["names"], mol["elements"]), 1):
        mark = "  <-- 默认" if i - 1 == _default_ref(mol) else ""
        print(f"      [{i}] {nm:<6s} {el}{mark}")

    if ref_arg is not None:
        ref_idx = ref_arg
        if not (0 <= ref_idx < len(mol["elements"])):
            print("[-] --ref 超出范围")
            return False
    else:
        dft = _default_ref(mol)
        sel = input(f"  [?] 选哪个原子作为贴面原子/距离基准 (1-{len(mol['coords'])}, "
                    f"回车默认 {dft+1}): ").strip() or str(dft + 1)
        ref_idx = int(sel) - 1 if sel.isdigit() else dft
    ref_name = mol["names"][ref_idx]
    print(f"      [√] 基准原子: {ref_name}（{mol['elements'][ref_idx]}）")

    if dist_arg is None:
        raw = input("  [?] 基准原子到基底表面的距离 (Å, 回车默认 2.0): ").strip() or "2.0"
        try:
            dist = float(raw)
        except ValueError:
            dist = 2.0
    else:
        dist = dist_arg
    print(f"      [√] 距离 = {dist:.2f} Å")

    try:
        cell, el, ct, cart = read_poscar_geometry(slab_path)
    except SystemExit:
        print(f"  [-] {slab_path}: 结构解析失败")
        return False
    if cell is None:
        print(f"  [-] {slab_path}: 结构解析失败")
        return False

    slab = {"cell": cell, "elements": el, "counts": ct, "cart": cart}
    axis_idx, axis_name, _gap = detect_vacuum_axis(cell, cart)
    try:
        new_cell, new_el, new_ct, new_cart, info = build_adsorption(
            slab, mol, ref_idx, dist, axis_idx, mol_path.stem)
    except Exception as exc:
        print(f"  [-] 构建失败: {exc}")
        return False

    mol_min_z = float(new_cart[info["n_slab"]:, axis_idx].min())
    ref_z = float(new_cart[info["ref_idx_global"], axis_idx])
    is_lowest = abs(mol_min_z - ref_z) < 1e-6
    dist_real = ref_z - info["z_surface"]

    print(f"\n  [·] {title}: 中心原子 #{info['center_idx']+1}  "
          f"表面 {info['z_surface']:.3f} Å  基准原子 z={ref_z:.3f}  "
          f"实际距离 {dist_real:.3f} Å")
    print(f"      基准原子{'是' if is_lowest else '不是'}分子中最低的"
          f"{'' if is_lowest else '  <-- 警告'}")

    if no_write:
        print("      （--no-write：未写文件）")
        return True

    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "POSCAR"
    if target.exists():
        backup = out_dir / "POSCAR.before_model"
        try:
            shutil.copy2(target, backup)
            print(f"      [!] 已存在的 POSCAR 备份为 {backup.name}")
        except OSError as exc:
            print(f"      [!] 备份失败: {exc}")
    write_poscar(target, new_cell, new_el, new_ct, new_cart,
                 comment=f"{title} d={dist:.2f} A")
    (out_dir / "MODEL_INFO.txt").write_text(
        f"分子文件   : {mol_path}\n"
        f"基底文件   : {slab_path}\n"
        f"分子原子数 : {len(mol['elements'])}\n"
        f"基准原子   : {ref_name}（{mol['elements'][ref_idx]}）\n"
        f"设定距离   : {dist:.3f} Å\n"
        f"实际距离   : {dist_real:.3f} Å（基准原子到基底顶层平均面）\n"
        f"基准原子最低: {'是' if is_lowest else '否'}\n"
        f"基底中心原子: 第 {info['center_idx']+1} 号（{slab['elements'][0]}）\n"
        f"真空轴     : {axis_name.upper()}\n"
        f"组件       : {', '.join(f'{e}{c}' for e, c in zip(new_el, new_ct))}\n",
        encoding="utf-8")
    print(f"      [√] 已生成 {target}")
    return True


def _run_single_model(mol_path, slab_path, dist_arg, ref_arg, no_write):
    """单对模式：model <分子.mol2> <结构文件> -> 当前目录的 POSCAR。"""
    print("\n" + "=" * 92)
    print(" 🧩 VASPFLOW MODEL: 表面吸附模型构建（单个）")
    print("=" * 92)
    print(f"[*] 分子文件: {mol_path}")
    print(f"[*] 基底结构: {slab_path}")
    if not mol_path.exists():
        print(f"[-] 分子文件不存在: {mol_path}")
        return 1
    if not slab_path.exists():
        print(f"[-] 结构文件不存在: {slab_path}")
        return 1
    try:
        mol = read_mol2(mol_path)
    except Exception as exc:
        print(f"[-] 解析分子失败: {exc}")
        return 1
    ok = _ask_ref_and_build(mol, mol_path, slab_path, Path("."), dist_arg, ref_arg,
                            no_write, title=slab_path.stem)
    print("=" * 92)
    return 0 if ok else 1


def run_model_workflow(args=None):
    """model —— 构建表面吸附模型。

    model                                批量：扫 <体系>/001/CONTCAR
    model <目录>                          批量：扫指定目录
    model <分子.mol2> <结构文件>           单个：在当前目录生成 POSCAR
    """
    args = list(args or [])
    root = Path(".")
    mol_arg = None
    dist_arg = None
    ref_arg = None
    no_write = False
    positionals = []
    for a in args:
        if a.startswith("--mol="):
            mol_arg = a.split("=", 1)[1]
        elif a.startswith("--dist="):
            dist_arg = float(a.split("=", 1)[1])
        elif a.startswith("--ref="):
            ref_arg = int(a.split("=", 1)[1]) - 1
        elif a in ("--no-write", "--dry-run"):
            no_write = True
        elif not a.startswith("-"):
            positionals.append(a)

    # 单个模式：两个位置参数、且第一个是分子文件（.mol2）-> 在当前目录生成 POSCAR。
    # 不要求文件已存在，这样路径写错时能给出"分子文件不存在"而不是"目录里没有 mol2"。
    if len(positionals) == 2 and positionals[0].lower().endswith(".mol2"):
        return _run_single_model(Path(positionals[0]), Path(positionals[1]),
                                 dist_arg, ref_arg, no_write)
    if len(positionals) > 2 and all(Path(p).is_file() for p in positionals[:2]):
        print(f"[-] 单个模式只接受两个文件参数（分子 + 结构），多出来的: {positionals[2:]}")
        print("    贴面原子和距离请在交互里回答，或用 --ref= / --dist= 指定。")
        return 1

    if len(positionals) >= 1:
        root = Path(positionals[0])

    print("\n" + "=" * 92)
    print(" 🧩 VASPFLOW MODEL: 表面吸附模型构建")
    print("=" * 92)

    # 1) 分子文件
    if mol_arg:
        mol_path = (root / mol_arg) if not Path(mol_arg).is_absolute() else Path(mol_arg)
    else:
        cands = sorted(root.glob("*.mol2"))
        if not cands:
            print(f"[-] {root} 下没有 .mol2 文件；请用 --mol=xxx.mol2 指定")
            return 1
        if len(cands) > 1:
            print("[*] 发现多个分子文件：")
            for i, p in enumerate(cands, 1):
                print(f"      [{i}] {p.name}")
            sel = input(f"  [?] 选择 (1-{len(cands)}, 回车默认 1): ").strip() or "1"
            mol_path = cands[int(sel) - 1] if sel.isdigit() else cands[0]
        else:
            mol_path = cands[0]
    if not mol_path.exists():
        print(f"[-] 分子文件不存在: {mol_path}")
        return 1
    mol = read_mol2(mol_path)
    mol_name = mol_path.stem
    print(f"[*] 分子: {mol_path.name}   原子数 {len(mol['elements'])}   "
          f"元素 {' '.join(mol['elements'])}")
    for i, (nm, el) in enumerate(zip(mol["names"], mol["elements"]), 1):
        mark = "  <-- 默认" if i - 1 == _default_ref(mol) else ""
        print(f"      [{i}] {nm:<6s} {el}{mark}")

    # 2) 参考原子
    if ref_arg is not None:
        ref_idx = ref_arg
        if not (0 <= ref_idx < len(mol["elements"])):
            print(f"[-] --ref 超出范围")
            return 1
    else:
        dft = _default_ref(mol)
        sel = input(f"  [?] 选哪个原子作为贴面原子/距离基准 (1-{len(mol['coords'])}, "
                    f"回车默认 {dft+1}): ").strip() or str(dft + 1)
        ref_idx = int(sel) - 1 if sel.isdigit() else dft
    ref_name = mol["names"][ref_idx]
    print(f"      [√] 基准原子: {ref_name}（{mol['elements'][ref_idx]}）")

    # 3) 距离
    if dist_arg is None:
        raw = input("  [?] 基准原子到基底表面的距离 (Å, 回车默认 2.0): ").strip() or "2.0"
        try:
            dist = float(raw)
        except ValueError:
            dist = 2.0
    else:
        dist = dist_arg
    print(f"      [√] 距离 = {dist:.2f} Å")

    # 4) 扫描体系
    systems = _find_systems(root)
    if not systems:
        print(f"[-] {root} 下没有 <体系>/001/CONTCAR 这样的结构")
        return 1
    print(f"\n[*] 发现 {len(systems)} 个体系:")
    for name, d001, src in systems:
        print(f"      {name:<10s} 基底={src.name}")

    ok, failed = [], []
    for name, d001, src in systems:
        try:
            cell, el, ct, cart = read_poscar_geometry(src)
        except SystemExit:
            failed.append((name, "结构解析失败"))
            print(f"  [-] {name}: 结构解析失败")
            continue
        slab = {"cell": cell, "elements": el, "counts": ct, "cart": cart}
        axis_idx, axis_name, _gap = detect_vacuum_axis(cell, cart)
        try:
            new_cell, new_el, new_ct, new_cart, info = build_adsorption(
                slab, mol, ref_idx, dist, axis_idx, mol_name)
        except Exception as exc:
            failed.append((name, str(exc)))
            print(f"  [-] {name}: 构建失败 {exc}")
            continue

        # 校验：基准原子必须是最靠近基底的分子原子
        mol_min_z = float(new_cart[info["n_slab"]:, axis_idx].min())
        ref_z = float(new_cart[info["ref_idx_global"], axis_idx])
        is_lowest = abs(mol_min_z - ref_z) < 1e-6
        dist_real = ref_z - info["z_surface"]

        out_dir = d001 / mol_name
        print(f"\n  [·] {name}: 中心原子 #{info['center_idx']+1}  "
              f"表面 {info['z_surface']:.3f} Å  基准原子 z={ref_z:.3f}  "
              f"实际距离 {dist_real:.3f} Å")
        print(f"      基准原子{'是' if is_lowest else '不是'}分子中最低的"
              f"{'' if is_lowest else '  <-- 警告'}")

        if no_write:
            ok.append(name)
            continue

        out_dir.mkdir(parents=True, exist_ok=True)
        # 只产出结构文件。INCAR/KPOINTS/POTCAR/vasp_slurm.sh 属于计算环节，
        # 由后续的 surf / adsorb / cell 等命令按需生成，这里一概不碰。
        write_poscar(out_dir / "POSCAR", new_cell, new_el, new_ct, new_cart,
                     comment=f"{name} + {mol_name} d={dist:.2f} A")
        (out_dir / "MODEL_INFO.txt").write_text(
            f"分子文件   : {mol_path.name}\n"
            f"分子原子数 : {len(mol['elements'])}\n"
            f"基准原子   : {ref_name}（{mol['elements'][ref_idx]}）\n"
            f"设定距离   : {dist:.3f} Å\n"
            f"实际距离   : {dist_real:.3f} Å（基准原子到基底顶层平均面）\n"
            f"基准原子最低: {'是' if is_lowest else '否'}\n"
            f"基底中心原子: 第 {info['center_idx']+1} 号（{slab['elements'][0]}）\n"
            f"真空轴     : {axis_name.upper()}\n"
            f"组件       : {', '.join(f'{e}{c}' for e, c in zip(new_el, new_ct))}\n",
            encoding="utf-8")
        print(f"      [√] 已生成 {out_dir.relative_to(root)}/")
        ok.append(name)

    print("\n" + "-" * 92)
    print(f"  成功 {len(ok)} / {len(systems)}")
    if failed:
        for n, why in failed:
            print(f"      ✗ {n}: {why}")
    if ok and not no_write:
        print("\n  产出仅为结构文件（各自只有 POSCAR + MODEL_INFO.txt）。")
        print("  要计算时再进目录，由计算类命令生成 INCAR/KPOINTS/POTCAR/脚本:")
        print(f"      cd {root / ok[0] / '001' / mol_name}")
        print(f"      python ~/vasp/vaspflow-ui/vaspflow.py surf     # 固定底层 + 生成计算文件")
        print(f"      python ~/vasp/vaspflow-ui/vaspflow.py adsorb   # 或做吸附距离扫描")
    print("=" * 92)
    return 0 if not failed else 1
