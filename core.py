# -*- coding: utf-8 -*-
import os
import sys
import re
import math
from pathlib import Path

try:
    from ase.io import read as ase_read
    from ase.io import write as ase_write
    from ase.geometry import find_mic
    try:
        from ase.mep import NEB
    except ImportError:
        from ase.neb import NEB
    ASE_AVAILABLE = True
except ImportError:
    ase_read = ase_write = find_mic = NEB = None
    ASE_AVAILABLE = False

# 非金属元素（含类金属与惰性气体），用于"纯金属体系"判定。
# 放在模块级：parse_poscar 与 surf 的"基底金属"判定共用同一份定义。
NON_METALS = {'H', 'He', 'B', 'C', 'N', 'O', 'F', 'Ne', 'Si', 'P', 'S', 'Cl', 'Ar',
              'As', 'Se', 'Br', 'Kr', 'Te', 'I', 'Xe', 'At', 'Rn'}

# 含 4f/5f 电子的元素 —— 它们需要 LMAXMIX = 6（d 元素只要 4）
F_BLOCK_ELEMENTS = {
    "La", "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb", "Dy", "Ho", "Er",
    "Tm", "Yb", "Lu",
    "Ac", "Th", "Pa", "U", "Np", "Pu", "Am", "Cm", "Bk", "Cf", "Es", "Fm",
}


def has_f_block(elements) -> bool:
    """结构里是否有 f 区元素。"""
    return any(str(e).strip().capitalize() in F_BLOCK_ELEMENTS for e in (elements or []))


def apply_f_block_lmaxmix(incar_path, elements=None):
    """含 f 元素时把 LMAXMIX 提到 6。

    LMAXMIX 决定电荷混合时保留到多高阶的赝势分量：d 电子 4、f 电子 6。
    f 体系若只给 4，SCF 常常收敛很慢甚至发散。只在当前值 < 6 时才改，
    已经 ≥6 的保持用户设置。返回 True 表示做过修改。
    """
    from pathlib import Path as _Path

    if not has_f_block(elements):
        return False
    path = _Path(incar_path)
    if not path.exists():
        return False
    cur = None
    try:
        for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw.split("#")[0].split("!")[0]
            if "=" not in line:
                continue
            k, v = line.split("=", 1)
            if k.strip().upper() == "LMAXMIX":
                cur = v.strip()
    except OSError:
        return False
    try:
        cur_val = int(float(cur)) if cur else 0
    except (TypeError, ValueError):
        cur_val = 0
    if cur_val >= 6:
        return False
    try:
        smart_modify_incar(path, {"LMAXMIX": 6})
        return True
    except Exception:
        return False


TM_DATA = {
    'Sc': {'mag': 1.0, 'u_default': 0.0, 'u_range': '0.0 - 3.0'},
    'Ti': {'mag': 2.0, 'u_default': 3.0, 'u_range': '2.5 - 4.0'},
    'V':  {'mag': 3.0, 'u_default': 3.1, 'u_range': '3.0 - 4.0'},
    'Cr': {'mag': 4.0, 'u_default': 3.5, 'u_range': '3.0 - 4.0'},
    'Mn': {'mag': 5.0, 'u_default': 4.0, 'u_range': '3.9 - 5.0'},
    'Fe': {'mag': 4.0, 'u_default': 4.5, 'u_range': '4.0 - 5.3'},
    'Co': {'mag': 3.0, 'u_default': 3.3, 'u_range': '3.0 - 5.0'},
    'Ni': {'mag': 2.0, 'u_default': 6.2, 'u_range': '5.0 - 6.5'},
    'Cu': {'mag': 1.0, 'u_default': 4.0, 'u_range': '4.0 - 5.0'},
    'Zn': {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Y':  {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Zr': {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Nb': {'mag': 1.0, 'u_default': 0.0, 'u_range': '0.0 - 2.0'},
    'Mo': {'mag': 3.0, 'u_default': 4.38,'u_range': '2.0 - 4.5'},
    'Tc': {'mag': 1.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Ru': {'mag': 1.0, 'u_default': 0.0, 'u_range': '0.0 - 3.0'},
    'Rh': {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Pd': {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Ag': {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Cd': {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Hf': {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Ta': {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0 - 2.0'},
    'W':  {'mag': 3.0, 'u_default': 0.0, 'u_range': '0.0 - 4.0'},
    'Re': {'mag': 1.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Os': {'mag': 1.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Ir': {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Pt': {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Au': {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Hg': {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0'},
    # 镧系：4f 电子，LDAUL 必须是 3（d 电子才是 2），否则 U 加到错误的轨道上
    'La': {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0', 'l': 3},
    'Ce': {'mag': 0.0, 'u_default': 4.5, 'u_range': '4.0 - 5.0', 'l': 3},
}
TRANSITION_METALS = set(TM_DATA.keys())

def parse_poscar(poscar_path="POSCAR"):
    """
    稳健解析 POSCAR 结构：
    修复点：
    1. 增加非空有效行长度检查；
    2. 基于游标顺序逐段定位（注释 -> 标度 -> 3行点阵 -> 元素名称行/原子计数行），不受额外空行干扰。
    """
    path = Path(poscar_path)
    if not path.exists() or path.stat().st_size == 0:
        print(f"[-] V-MATE 错误: 未找到有效结构文件 {poscar_path}！")
        sys.exit(1)
        
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        raw_lines = f.readlines()

    def _is_float(tok):
        try:
            float(tok)
            return True
        except ValueError:
            return False

    def _is_number_line(text):
        parts = text.split()
        return bool(parts) and all(_is_float(p) for p in parts)

    # POSCAR 前 5 行位置固定: 0:Title, 1:Scale, 2/3/4:Lattice。
    # 旧实现先过滤掉所有空行、再用固定下标 5 取元素行: 一旦标题行本身为空,
    # 整体会上移一位, 原子计数行被当成元素行 -> 判为 VASP4 -> 元素名退化成
    # X1/X2 -> has_tm 恒为 False, 从而静默关闭 MAGMOM/DFT+U。
    if len(raw_lines) >= 5 and all(_is_number_line(raw_lines[i]) for i in (1, 2, 3, 4)):
        body = [l.strip() for l in raw_lines[5:] if l.strip()]
    else:
        # 表头内混入空行等异常格式: 退回"过滤空行"的稳健路径
        body = [l.strip() for l in raw_lines if l.strip()][5:]

    if len(body) < 1:
        print(f"[-] V-MATE 错误: {poscar_path} 文件行数不足，不是有效的 POSCAR！")
        sys.exit(1)

    tokens = body[0].split()

    # 判断是否为 VASP5 包含元素符号的格式
    if tokens and tokens[0].isalpha():
        elements = tokens
        if len(body) < 2:
            print(f"[-] V-MATE 错误: {poscar_path} 缺失原子计数行！")
            sys.exit(1)
        try:
            counts = [int(x) for x in body[1].split()]
        except ValueError:
            print(f"[-] V-MATE 错误: {poscar_path} 原子计数行格式异常: {body[1]}")
            sys.exit(1)
    else:
        # VASP4 格式（无元素行，直接为计数行）
        try:
            counts = [int(x) for x in tokens]
            elements = [f"X{i+1}" for i in range(len(counts))]
        except ValueError:
            print(f"[-] V-MATE 错误: 无法解析 {poscar_path} 的元素或原子数: {body[0]}")
            sys.exit(1)
        
    total_atoms = sum(counts)
    has_tm = any(el in TRANSITION_METALS for el in elements)
    only_metals = all(el not in NON_METALS for el in elements)
    return elements, counts, has_tm, total_atoms, only_metals

def setup_magmom_and_u(elements, counts, has_tm, context_name="体系", u_dict=None):
    if not has_tm: 
        return "", "", "", ""
    magmom_list, ldaul, ldauu, ldauj = [], [], [], []
    for el, count in zip(elements, counts):
        if el in TRANSITION_METALS:
            data = TM_DATA[el]
            magmom_list.append(f"{count}*{data['mag']}")
            if u_dict is not None and el in u_dict:
                u_val = u_dict[el]
            else:
                print(f"\n[*] V-MATE 检测到 [{context_name}] 存在过渡金属，准备配置磁矩与 DFT+U...")
                prompt = f"  [?] 请输入 {context_name} 中 {el} 的 U值 (范围: {data['u_range']}, 回车默认: {data['u_default']}): "
                u_input = input(prompt).strip()
                try:
                    u_val = float(u_input) if u_input else data['u_default']
                except ValueError:
                    u_val = data['u_default']
                if u_dict is not None:
                    u_dict[el] = u_val
            _l = int(data.get('l', 2))      # d 电子填 2，f 电子（镧系/锕系）填 3
            ldaul.append("-1" if abs(u_val) < 0.01 else str(_l))
            ldauu.append(str(u_val))
            ldauj.append("0")
        else:
            magmom_list.append(f"{count}*0")
            ldaul.append("-1")
            ldauu.append("0")
            ldauj.append("0")
    return " ".join(magmom_list), " ".join(ldaul), " ".join(ldauu), " ".join(ldauj)

def get_fft_grid_from_outcar(source_dir="."):
    outcar_path = Path(source_dir) / "OUTCAR"
    if not outcar_path.exists(): 
        return None
    with open(outcar_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            if "dimension" in line.lower() and "ngxf" in line.lower() and "support" not in line.lower():
                mx = re.search(r"NGXF\s*=\s*(\d+)", line, re.IGNORECASE)
                my = re.search(r"NGYF\s*=\s*(\d+)", line, re.IGNORECASE)
                mz = re.search(r"NGZF\s*=\s*(\d+)", line, re.IGNORECASE)
                if mx and my and mz:
                    return {"NGXF": mx.group(1), "NGYF": my.group(1), "NGZF": mz.group(1)}
    return None

def get_kspacing_from_kpoints(kpoints_path="KPOINTS"):
    p = Path(kpoints_path)
    if p.exists():
        with open(p, 'r', encoding='utf-8', errors='ignore') as f:
            first_line = f.readline()
            match = re.search(r"K-Spacing(?:.*?):\s*([\d\.]+)", first_line, re.IGNORECASE)
            if match:
                return match.group(1).strip()
    return None

def expand_magmom(value, nions):
    """把 "18*0 4*3.0" 这类缩写展开成 nions 个显式值。

    起因：VASP 对 MAGMOM 缩写（`N*value`）的解析在不同版本/写法下会数错个数，
    报 "You have set 69 value(s) for MAGMOM; however ... NIONS=65"。
    写 INCAR 时直接展开成逐个数值，个数与 POSCAR 的 NIONS 严格对齐就不会再犯。
    """
    if not isinstance(value, str) or '*' not in value:
        return value
    vals = []
    for tok in value.replace(',', ' ').split():
        m = re.fullmatch(r'(\d+)\*([-+]?\d*\.?\d+)', tok)
        if m:
            vals.extend([m.group(2)] * int(m.group(1)))
        elif re.fullmatch(r'[-+]?\d*\.?\d+', tok):
            vals.append(tok)
    if not vals:
        return value
    nions = int(nions or 0)
    if nions > 0 and len(vals) != nions:
        vals = vals[:nions] if len(vals) > nions else vals + ['0'] * (nions - len(vals))
    return ' '.join(vals)


LIST_KEYS = {'MAGMOM', 'LDAUL', 'LDAUU', 'LDAUJ', 'LDAUQ'}


def magmom_for_incar(value, nions):
    """MAGMOM 写成紧凑的 N*value 形式；个数不符时展开并提示。

    VASP 解析 MAGMOM 时会把**整行**的 token 都数一遍，所以这一行绝不能带
    行尾描述（"(Set this parameters manually)" 里的 4 个单词会让它多数 4 个值，
    报 "You have set 69 value(s) for MAGMOM; however ... NIONS=65"）。
    """
    if not isinstance(value, str):
        return value
    n = 0
    for tok in value.replace(',', ' ').split():
        m = re.fullmatch(r'(\d+)\*([-+]?\d*\.?\d+)', tok)
        if m:
            n += int(m.group(1))
        elif re.fullmatch(r'[-+]?\d*\.?\d+', tok):
            n += 1
    nions = int(nions or 0)
    if nions and n != nions:
        print(f"  [!] MAGMOM 展开后是 {n} 个值，NIONS = {nions}，已自动对齐（展开成逐个数值）")
        return expand_magmom(value, nions)
    return value


def _nions_beside(incar_path):
    """读 INCAR 同目录 POSCAR/CONTCAR 的 NIONS；读不到返回 0。"""
    base = Path(incar_path).parent
    for name in ('POSCAR', 'CONTCAR'):
        p = base / name
        if not p.exists():
            continue
        try:
            lines = p.read_text(encoding='utf-8', errors='ignore').splitlines()
            return sum(int(x) for x in lines[6].split())
        except Exception:
            continue
    return 0


def smart_modify_incar(filepath, overrides, to_disable=None):
    """
    智能重构与覆写 INCAR 参数：
    修复点：
    1. 深度复制 overrides 字典副本，禁止原地 pop 破坏调用方字典；
    2. 当 algo_override 为 None 时，严格保留并继承原 INCAR 中已有的 ALGO 参数，绝不强制抹杀改写为 Fast；
    3. 修复 ALGO 占位行逻辑，只在原文件确实缺少 ALGO 时才补充默认值。
    """
    if to_disable is None: 
        to_disable = []
        
    # 修复：创建字典浅拷贝，防止 pop 导致外部变量丢失键
    local_overrides = dict(overrides)
    has_algo_override = ('ALGO' in local_overrides)
    algo_override_val = local_overrides.get('ALGO', None)
    
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f: 
        raw_lines = f.readlines()
    lines = [l.replace('\xa0', ' ') for l in raw_lines]
    key_pattern = re.compile(r"^\s*#?\s*([A-Za-z0-9_]+)\s*=\s*([^#\n(]+)?(.*)?")
    
    best_occ = {}
    
    for idx, line in enumerate(lines):
        match = key_pattern.match(line)
        if match:
            key = match.group(1).upper()
            is_active = not line.strip().startswith('#')
            description = match.group(3) if match.group(3) else ""
            if key not in best_occ or is_active or not best_occ[key]['is_active']:
                best_occ[key] = {'idx': idx, 'is_active': is_active, 'desc': description.strip()}

    valid_indices = {v['idx'] for v in best_occ.values()}
    intermediate_lines = []
    
    for idx, line in enumerate(lines):
        match = key_pattern.match(line)
        if match:
            if idx in valid_indices:
                key = match.group(1).upper()
                # 剔除本工具自己留下的标记：否则被"重新启用"的标签会继续带着
                # "# Disabled by VASPFLOW" 出现在新生成的 INCAR 里
                desc = best_occ[key]['desc'].replace('# Disabled by VASPFLOW', '').strip()
                if key in to_disable:
                    val_str = match.group(2).strip() if match.group(2) else ""
                    intermediate_lines.append(f"#{key:10} = {val_str:<15} {desc} # Disabled by VASPFLOW\n")
                elif key in local_overrides:
                    new_val = local_overrides.pop(key)
                    if key == 'MAGMOM':
                        new_val = magmom_for_incar(new_val, _nions_beside(filepath))
                    if key in LIST_KEYS:
                        # 列表型标签（MAGMOM/LDAU*）行尾**不能带描述** ——
                        # VASP 会把描述里的单词也当成数值，个数就对不上了
                        intermediate_lines.append(f"{key:10} = {new_val}\n")
                    else:
                        intermediate_lines.append(f"{key:10} = {str(new_val):<15} {desc}\n")
                else:
                    intermediate_lines.append(line)
            else:
                # 同一键的"非最佳出现"。
                # 关键修复：如果是**生效的重复行**，而该键本次被改写或被禁用，
                # 就必须把它注释掉 —— 否则 INCAR 里会同时出现两个取值的同一标签。
                # 实测后果：模板头部 `ISPIN = 2` 与 VASPFLOW 写入的 `ISPIN = 1`
                # 并存，用户看到"关了自旋却没生效"；VASP 对重复标签的取舍依赖
                # 实现细节，不能指望它一定取后者。
                key_dup = match.group(1).upper()
                is_dup_active = not line.strip().startswith('#')
                if (is_dup_active and key_dup in best_occ
                        and (key_dup in to_disable or key_dup in local_overrides)):
                    val_str = match.group(2).strip() if match.group(2) else ""
                    desc_dup = (match.group(3) or "").strip()
                    intermediate_lines.append(
                        f"#{key_dup:10} = {val_str:<15} {desc_dup} # Duplicate disabled by VASPFLOW\n")
                else:
                    intermediate_lines.append(line)
        else:
            intermediate_lines.append(line)
            
    # 追加原 INCAR 中不存在的新增键
    for key, val in local_overrides.items():
        if key == 'ALGO':
            continue
        if key == 'MAGMOM':
            val = magmom_for_incar(val, _nions_beside(filepath))
        # 列表型标签不写行尾描述（原因同上）
        intermediate_lines.append(f"{key:10} = {val}\n")
        
    # 处理 ALGO 参数继承与覆盖逻辑
    lines_with_algo = []
    if has_algo_override:
        # 显式覆盖 ALGO
        algo_line = f"{'ALGO':10} = {str(algo_override_val):<15} # Set by VASPFLOW\n"
        intermediate_lines = [l for l in intermediate_lines if not re.match(r"^\s*#?\s*ALGO\s*=", l.strip(), re.IGNORECASE)]
        algo_inserted = False
        for line in intermediate_lines:
            lines_with_algo.append(line)
            if re.search(r"^\s*#?\s*NGZF\s*=", line, re.IGNORECASE) and not algo_inserted:
                lines_with_algo.append(algo_line)
                algo_inserted = True
        if not algo_inserted:
            lines_with_algo.append(algo_line)
    else:
        # 未传 ALGO 覆盖：检查中间行中是否已有原版 ALGO
        has_algo_in_file = any(re.match(r"^\s*ALGO\s*=", l.strip(), re.IGNORECASE) for l in intermediate_lines)
        if has_algo_in_file:
            # 完整保留母版原装 ALGO 设置
            lines_with_algo = intermediate_lines
        else:
            # 原版没有 ALGO，且没有传入覆盖，补充安全默认值
            algo_line = f"{'ALGO':10} = Fast            # (Normal | Fast | VeryFast)\n"
            algo_inserted = False
            for line in intermediate_lines:
                lines_with_algo.append(line)
                if re.search(r"^\s*#?\s*NGZF\s*=", line, re.IGNORECASE) and not algo_inserted:
                    lines_with_algo.append(algo_line)
                    algo_inserted = True
            if not algo_inserted:
                lines_with_algo.append(algo_line)

    final_lines = []
    headers = ["Calculation", "Parameters", "Relaxation", "Settings"] 
    i = 0
    while i < len(lines_with_algo):
        line = lines_with_algo[i]
        if "=" not in line and any(h in line for h in headers):
            has_active = False
            j = i + 1
            while j < len(lines_with_algo):
                nl = lines_with_algo[j]
                if "=" not in nl and any(h in nl for h in headers): break
                if "=" in nl and not nl.strip().startswith('#'): 
                    has_active = True
                    break
                j += 1
            if has_active: final_lines.append(line)
        else: final_lines.append(line)
        i += 1
        
    with open(filepath, 'w', encoding='utf-8') as f: 
        f.writelines(final_lines)