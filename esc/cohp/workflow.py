# -*- coding: utf-8 -*-
import glob
import os
import sys
import shutil
import re
import subprocess
import numpy as np
from pathlib import Path

from core import parse_poscar, TM_DATA, smart_modify_incar
from ..pdos_common import read_poscar_geometry
from ui import TaskSubmitter
from ..esc_core import get_inherited_algo

LOBSTER_PATH_FALLBACK = "/home/user/conda3/lobster-6.0.0/lobster-6.0.0"


def parse_lobster_curve_to_plot_dat(lobster_car_path: Path, output_dat_path: Path, bond_mapping_file: Path = None):
    """
    将原生 COHPCAR.lobster / COOPCAR.lobster / COBICAR.lobster 转成可直接绘制曲线的精炼数据表：
    - X 轴对齐至费米能级 (E - E_Fermi)
    - 仅提取各成键的主曲线（剔除冗余积分列）
    - 自动识别自旋极化 (UP / DOWN)
    - 依据 COHP_BONDS_LIST.txt 替换为直观的键名称 (如 Fe1-O4)
    """
    if not lobster_car_path.exists() or lobster_car_path.stat().st_size == 0:
        return False

    bond_labels = {}
    if bond_mapping_file and bond_mapping_file.exists():
        try:
            with open(bond_mapping_file, 'r', encoding='utf-8') as f:
                for line in f:
                    parts = line.strip().split('|')
                    if len(parts) >= 3 and parts[0].strip().isdigit():
                        idx = int(parts[0].strip())
                        b_label = parts[1].strip()
                        bond_labels[idx] = b_label
        except Exception:
            pass

    with open(lobster_car_path, 'r', encoding='utf-8', errors='ignore') as f:
        lines = [l.strip() for l in f if l.strip()]

    is_spin = False
    data_start_idx = 0
    num_interactions = 0

    for idx, line in enumerate(lines[:100]):
        if "No. of interactions" in line:
            m = re.search(r'(\d+)', line)
            if m:
                num_interactions = int(m.group(1))
        if "spin 1" in line.lower() and "spin 2" in line.lower():
            is_spin = True
        parts = line.split()
        if len(parts) >= 3:
            try:
                float(parts[0])
                float(parts[1])
                data_start_idx = idx
                break
            except ValueError:
                continue

    if data_start_idx == 0:
        return False

    energies = []
    data_columns = []

    for line in lines[data_start_idx:]:
        parts = line.split()
        try:
            e_val = float(parts[0])  # LOBSTER 中能量默认已相对于费米能级对齐
            row_vals = [float(x) for x in parts[1:]]
            energies.append(e_val)
            data_columns.append(row_vals)
        except ValueError:
            continue

    if not energies:
        return False

    data_matrix = np.array(data_columns)

    header_names = ["# Energy(E-Ef)(eV)"]
    selected_col_indices = []

    step = 4 if is_spin else 2

    # 提取平均项
    if is_spin:
        header_names.extend(["Average_UP", "Average_DOWN"])
        selected_col_indices.extend([0, 2])
    else:
        header_names.append("Average")
        selected_col_indices.append(0)

    # 提取各指定化学键项
    for b_idx in range(1, num_interactions + 1):
        b_name = bond_labels.get(b_idx, f"Bond{b_idx}")
        base_col = b_idx * step
        if is_spin:
            header_names.append(f"{b_name}_UP")
            header_names.append(f"{b_name}_DOWN")
            selected_col_indices.extend([base_col, base_col + 2])
        else:
            header_names.append(f"{b_name}")
            selected_col_indices.append(base_col)

    with open(output_dat_path, 'w', encoding='utf-8') as out_f:
        out_f.write("  ".join([f"{h:<16s}" for h in header_names]) + "\n")
        for r_idx in range(len(energies)):
            row_str = f"{energies[r_idx]:16.6f}  "
            for col_i in selected_col_indices:
                if col_i < data_matrix.shape[1]:
                    row_str += f"{data_matrix[r_idx, col_i]:16.6f}  "
                else:
                    row_str += f"{0.0:16.6f}  "
            out_f.write(row_str + "\n")

    return True


LOBSTER_CANDIDATE_GLOBS = (
    # 官方 zip 解压后：外层 lobster-6.0.0/，里面直接是名为 lobster-6.0.0 的可执行文件
    "~/vasp/lobster-*/lobster-*",
    "~/lobster-*/lobster-*",
    "~/vasp/lobster-*/lobster-*/bin/lobster",
    "~/vasp/lobster-*/lobster-*/lobster",
    "~/vasp/lobster-*/lobster-*/bin/lobster-*",
    "~/vasp/lobster-*/lobster-*/lobster.x",
    "~/vasp/lobster-*/bin/lobster",
    "~/vasp/lobster-*/lobster",
    "~/lobster-*/lobster-*/bin/lobster",
    "~/lobster-*/lobster-*/lobster",
    "~/lobster-*/bin/lobster",
    "~/opt/lobster*/bin/lobster",
    "~/opt/lobster*/lobster",
    "~/software/lobster*/bin/lobster",
)


def _lobster_candidates():
    """按优先级列出可能的 lobster 可执行文件。"""
    out = []
    env_bin = os.environ.get("LOBSTER_BIN")
    if env_bin:
        out.append(Path(env_bin).expanduser())
    for pat in LOBSTER_CANDIDATE_GLOBS:
        try:
            out.extend(sorted(Path(p).expanduser() for p in glob.glob(pat)))
        except Exception:
            continue
    out.append(Path(LOBSTER_PATH_FALLBACK))
    return out


def ensure_lobster_available():
    """确保 lobster 可执行：setup 配置 -> PATH -> $LOBSTER_BIN -> 常见解压位置。"""
    try:
        from config import resolve as _resolve
        got = _resolve("lobster")
        if got and got != "lobster":
            return got
    except Exception:
        pass
    if shutil.which("lobster"):
        return shutil.which("lobster")

    for cand in _lobster_candidates():
        if not cand.is_file():
            continue
        try:
            if not os.access(cand, os.X_OK):
                cand.chmod(0o755)
            return str(cand.resolve())
        except OSError:
            continue

    # 一个也没找到：把常见路径打出来，省得用户瞎猜
    print("  [!] 没找到 lobster 可执行文件。已尝试：")
    print("        PATH 里的 lobster")
    print("        $LOBSTER_BIN")
    for pat in LOBSTER_CANDIDATE_GLOBS[:5]:
        print(f"        {pat}")
    print("      解压后请 chmod +x，并 export PATH=.../bin:$PATH 或设 LOBSTER_BIN")
    return "lobster"


class LobsterinGenerator:
    """自动化生成符合 LOBSTER 规范的控制输入文件"""

    BASIS_PRESETS = {
        '0': 'bunge',
        '1': 'koga',
        '2': 'pbeVaspFit2015'
    }

    ORBITAL_PRESETS = {
        'H': '1s', 'Li': '2s', 'Be': '2s', 'B': '2s 2p', 'C': '2s 2p',
        'N': '2s 2p', 'O': '2s 2p', 'F': '2s 2p', 'Na': '3s', 'Mg': '3s',
        'Al': '3s 3p', 'Si': '3s 3p', 'P': '3s 3p', 'S': '3s 3p', 'Cl': '3s 3p',
        'K': '4s', 'Ca': '4s', 'Sc': '4s 3d', 'Ti': '4s 3d', 'V': '4s 3d',
        'Cr': '4s 3d', 'Mn': '4s 3d', 'Fe': '4s 3d', 'Co': '4s 3d', 'Ni': '4s 3d',
        'Cu': '4s 3d', 'Zn': '4s 3d', 'Ga': '4s 4p', 'Ge': '4s 4p', 'As': '4s 4p',
        'Se': '4s 4p', 'Br': '4s 4p', 'Rb': '5s', 'Sr': '5s', 'Y': '5s 4d',
        'Zr': '5s 4d', 'Nb': '5s 4d', 'Mo': '5s 4d', 'Ru': '5s 4d', 'Rh': '5s 4d',
        'Pd': '5s 4d', 'Ag': '5s 4d', 'Cd': '5s 4d', 'In': '5s 5p', 'Sn': '5s 5p',
        'Sb': '5s 5p', 'Te': '5s 5p', 'I': '5s 5p', 'Cs': '6s', 'Ba': '6s',
        'W': '6s 5d', 'Pt': '6s 5d', 'Au': '6s 5d',
        # 镧系/锕系：加入 f 轨道投影
        'La': '6s 5d 4f', 'Ce': '6s 5d 4f', 'Pr': '6s 5d 4f', 'Nd': '6s 5d 4f',
        'Pm': '6s 5d 4f', 'Sm': '6s 5d 4f', 'Eu': '6s 5d 4f', 'Gd': '6s 5d 4f',
        'Tb': '6s 5d 4f', 'Dy': '6s 5d 4f', 'Ho': '6s 5d 4f', 'Er': '6s 5d 4f',
        'Tm': '6s 5d 4f', 'Yb': '6s 5d 4f', 'Lu': '6s 5d 4f',
        'Ac': '7s 6d 5f', 'Th': '7s 6d 5f', 'Pa': '7s 6d 5f', 'U': '7s 6d 5f',
        'Np': '7s 6d 5f', 'Pu': '7s 6d 5f', 'Am': '7s 6d 5f', 'Cm': '7s 6d 5f',
        'Bk': '7s 6d 5f', 'Cf': '7s 6d 5f', 'Es': '7s 6d 5f', 'Fm': '7s 6d 5f',
        'Md': '7s 6d 5f', 'No': '7s 6d 5f', 'Lr': '7s 6d 5f'
    }

    def __init__(self, elements, threads=16):
        self.elements = elements
        self.threads = threads
        self.basis_type = 'pbeVaspFit2015'
        self.energy_range = (-12.0, 6.0)
        self.cohp_steps = 2001
        self.gaussian_smearing = 0.05

        # 核心曲线控制状态
        self.calc_cohp = True
        self.calc_coop = True
        self.calc_cobi = False

        self.skip_dos = False
        self.skip_pop = False
        # 这三个开关默认全关：
        #   saveProjectionToFile / createFatband 会写巨量投影文件，实测某些体系
        #   会让 LOBSTER 直接 SKIPPING writing COHPCAR/COOPCAR/COBICAR；
        #   skipCar 只影响 CAR 电荷文件，没必要默认加。
        self.save_proj = False
        self.fatband = False
        self.skip_car = False
        self.write_real_space_hamiltonian = False
        self.use_cohp_generator = False
        self.bonds = []

    def set_curve_mode(self, curve_input: str):
        """
        一个参数解析并锁定 COHP / COOP / COBI 输出模式：
        - '0': 无曲线 (纯布居分析，写入 skipCOHP 和 skipCOOP)
        - '1': 全量三合一 (COHP + COOP + COBI)
        - '2': 经典双曲线 (COHP + COOP) [默认推荐]
        - '3': 仅 COHP (写入 skipCOOP)
        - 支持自定义文本: 如 'cohp,cobi' 或 'coop' 等
        """
        c_in = curve_input.strip().lower()
        if c_in == '0' or c_in in ['none', 'no', 'n', 'skip']:
            self.calc_cohp = False
            self.calc_coop = False
            self.calc_cobi = False
        elif c_in == '1' or c_in in ['all', 'full', 'cohp+coop+cobi']:
            self.calc_cohp = True
            self.calc_coop = True
            self.calc_cobi = True
        elif c_in == '2' or c_in in ['std', 'cohp+coop', '']:
            self.calc_cohp = True
            self.calc_coop = True
            self.calc_cobi = False
        elif c_in == '3' or c_in in ['cohp', 'only_cohp']:
            self.calc_cohp = True
            self.calc_coop = False
            self.calc_cobi = False
        else:
            self.calc_cohp = ('cohp' in c_in or 'hp' in c_in)
            self.calc_coop = ('coop' in c_in or 'op' in c_in)
            self.calc_cobi = ('cobi' in c_in or 'bi' in c_in)

    def add_bond(self, atom1_idx, atom2_idx):
        self.bonds.append((atom1_idx, atom2_idx))

    def write(self, filepath="lobsterin"):
        lines = []
        lines.append(f"threads              {self.threads}")
        lines.append(f"COHPstartEnergy      {self.energy_range[0]:.2f}")
        lines.append(f"COHPendEnergy        {self.energy_range[1]:.2f}")
        lines.append(f"COHPSteps            {self.cohp_steps}")
        lines.append(f"gaussianSmearingWidth {self.gaussian_smearing:.4f}")
        lines.append(f"basisSet             {self.basis_type}")
        lines.append("")

        # 曲线输出与抑制指令写入
        if not self.calc_cohp:
            lines.append("skipCOHP")
        if not self.calc_coop:
            lines.append("skipCOOP")
        if self.calc_cobi:
            lines.append(f"COBIstartEnergy      {self.energy_range[0]:.2f}")
            lines.append(f"COBIendEnergy        {self.energy_range[1]:.2f}")

        if self.skip_dos:
            lines.append("skipDOS")
        if self.skip_pop:
            lines.append("skipPopulationAnalysis")
        if self.save_proj:
            lines.append("saveProjectionToFile")
        if self.fatband:
            lines.append("createFatband")
        if self.skip_car:
            lines.append("skipCar")
        if self.write_real_space_hamiltonian:
            lines.append("writeRealSpaceHamiltonian")
        lines.append("")

        for el in self.elements:
            orb = self.ORBITAL_PRESETS.get(el, 'default')
            if orb != 'default':
                lines.append(f"basisfunctions {el} {orb}")
            else:
                lines.append(f"basisfunctions {el}")
        lines.append("")

        # 成键指令写入：必须有成键才会有曲线输出
        if self.bonds:
            for a1, a2 in self.bonds:
                lines.append(f"cohpbetween atom {a1} and atom {a2}")
        elif self.use_cohp_generator and (self.calc_cohp or self.calc_coop or self.calc_cobi):
            lines.append("cohpGenerator from 0.8 to 3.5")

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("\n".join(lines) + "\n")


def parse_structure_geometry(poscar_path="POSCAR"):
    """读 POSCAR 的晶胞 / 元素 / 计数 / 笛卡尔坐标，外加本模块用的原子标签。

    几何解析走共享内核（原先这里自写了一份同样逻辑的读取器）。
    返回 (cell, elements, counts, coords, atom_labels, atom_symbols)；
    解析失败时各字段为 None。
    """
    cell, elements, counts, coords = read_poscar_geometry(poscar_path)
    if cell is None:
        return None, None, None, None, None, None

    atom_labels, atom_symbols = [], []
    for el, c in zip(elements, counts):
        for idx in range(1, c + 1):
            atom_labels.append(f"{el}{idx}")
            atom_symbols.append(el)

    return cell, elements, counts, coords, atom_labels, atom_symbols


def find_bonds_by_center(center_idx, coords, cell, atom_symbols, r_max, ligand_elements=None):
    bonds = []
    c_pos = coords[center_idx]
    n_atoms = len(coords)

    shifts = np.array([[i, j, k] for i in [-1, 0, 1] for j in [-1, 0, 1] for k in [-1, 0, 1]])
    cart_shifts = np.dot(shifts, cell)

    for i in range(n_atoms):
        if i == center_idx:
            continue
        tgt_sym = atom_symbols[i]
        if ligand_elements and (tgt_sym not in ligand_elements):
            continue

        diff = coords[i] + cart_shifts - c_pos
        dists = np.linalg.norm(diff, axis=1)
        min_dist = np.min(dists)

        if min_dist <= r_max:
            bonds.append((center_idx, i, min_dist))

    bonds.sort(key=lambda x: x[2])
    return bonds


def _vaspflow_root() -> Path:
    """vaspflow 包的根目录（esc/cohp.py -> 上两级）。"""
    return Path(__file__).resolve().parents[1]


POST_SCRIPT = """# -*- coding: utf-8 -*-
# LOBSTER 跑完后的曲线数据转换（由 lobster_slurm.sh 调用）。
import sys
from pathlib import Path

ROOT = r"{root}"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

try:
    from esc.cohp.report import build_plot_dat
except Exception as exc:      # 环境里没有 vaspflow 时不算失败，只提示
    print("[!] 无法导入 esc.cohp.report（%s），跳过曲线转换" % exc)
    raise SystemExit(0)

BONDS = Path("COHP_BONDS_LIST.txt")
for src, dst in (("COHPCAR.lobster", "COHP_PLOT_DATA.dat"),
                 ("COOPCAR.lobster", "COOP_PLOT_DATA.dat"),
                 ("COBICAR.lobster", "COBI_PLOT_DATA.dat")):
    p = Path(src)
    if not p.is_file() or p.stat().st_size == 0:
        print("[i] 跳过 %s（不存在或为空）" % src)
        continue
    try:
        build_plot_dat(p, Path(dst))
        print("[OK] %s -> %s" % (src, dst))
    except Exception as exc:
        print("[!] %s 解析失败: %s" % (src, exc))

# 顺手把曲线画成图片（COHP / COOP / COBI 各一张）
try:
    from esc.cohp.plot import ensure_curve_plots, plot_integrals, plot_panels
    ensure_curve_plots(Path("."))
    if Path("COHP_PLOT_DATA.dat").is_file():
        plot_panels(Path("COHP_PLOT_DATA.dat"), Path("cohp_panels.png"),
                    target_dir=Path("."), n_panels=8, flip=True)
    if Path("cohp_pairs.csv").is_file():
        plot_integrals(Path("cohp_pairs.csv"), Path("cohp_integrals.png"))
except Exception as exc:
    print("[!] 绘图跳过: %s" % exc)
"""


def _potcar_variants(potcar: Path):
    """返回 POTCAR 里带变体后缀的物种（Na_pv / Sc_sv / Fe_pv …）。"""
    out = []
    try:
        for line in Path(potcar).read_text(encoding="utf-8", errors="ignore").splitlines():
            if "TITEL" not in line:
                continue
            body = line.split("=", 1)[-1].split()
            if len(body) >= 2:
                name = body[1]
                if "_" in name:
                    out.append(name)
    except OSError:
        pass
    return out


def _kmesh_from_cell(cell, spacing=0.25):
    """按 KSPACING 习惯（Å⁻¹）从晶胞算一个 k 网格。"""
    import math
    try:
        import numpy as np
        cell = np.asarray(cell, dtype=float)
        # 倒格矢长度 |b_i| = 2π * |a_j × a_k| / V
        vol = abs(float(np.linalg.det(cell)))
        if vol < 1e-8:
            return (1, 1, 1)
        rec = [2.0 * math.pi * np.linalg.norm(np.cross(cell[(i + 1) % 3], cell[(i + 2) % 3])) / vol
               for i in range(3)]
        return tuple(max(1, int(math.ceil(r / spacing - 1e-9))) for r in rec)
    except Exception:
        return None


def _is_single_kpoint(kpoints_path) -> bool:
    """KPOINTS 是否只有一个 k 点（Gamma 1x1x1 之类）。"""
    try:
        lines = [l.split("#")[0].strip() for l in
                 Path(kpoints_path).read_text(encoding="utf-8", errors="ignore").splitlines()]
        lines = [l for l in lines if l]
    except OSError:
        return False
    if not lines:
        return False
    # 传统格式：第 2 行是 0（自动生成），第 4 行是网格
    try:
        nk = int(lines[1].split()[0])
        if nk == 0 and len(lines) >= 4:
            grid = [int(float(x)) for x in lines[3].split()[:3]]
            return all(g <= 1 for g in grid)
    except (ValueError, IndexError):
        pass
    return False


def required_bands(lobsterin_path, elements, counts):
    """按 lobsterin 里的 basisfunctions 行，算 LOBSTER 重建 Hamilton 矩阵所需的能带数。

    LOBSTER 要求 NBANDS ≥ Σ(每个元素每原子的基函数个数)，少了就直接禁用 pCOHP
    （lobsterout 里会写 "you need to use at least N bands"）。
    """
    per_el = {}
    try:
        for raw in Path(lobsterin_path).read_text(encoding="utf-8", errors="ignore").splitlines():
            s = raw.strip()
            if not s or s.startswith("#"):
                continue
            toks = s.split()
            if toks and toks[0].lower() == "basisfunctions" and len(toks) >= 3:
                el = toks[1]
                orbs = [x for x in toks[2:] if not x.startswith("#")]
                # 每个轨道符号代表 1/3/5/7 个基函数：s/p/d/f
                deg = {"s": 1, "p": 3, "d": 5, "f": 7}
                nb = sum(deg.get(o.strip()[-1].lower(), 1) for o in orbs if o.strip())
                per_el[el] = max(per_el.get(el, 0), nb)
    except OSError:
        return None
    if not per_el:
        return None
    total = 0
    for el, cnt in zip(elements, counts):
        if el not in per_el:
            return None          # 有元素没写 basisfunctions，无法估算
        total += per_el[el] * int(cnt)
    return total


def create_lobster_slurm_script(target_dir, lobster_bin, lobster_cores):
    """生成 LOBSTER 专用提交脚本 + 后处理脚本 post_lobster.py。"""
    target_dir = Path(target_dir)
    post_py = target_dir / "post_lobster.py"
    post_py.write_text(
        POST_SCRIPT.replace("{root}", str(_vaspflow_root())), encoding="utf-8")

    # 用"当前这个解释器"跑后处理：集群上 /usr/bin/python3 往往没有 numpy，
    # 而 conda 环境里的 python 才有。
    import sys as _sys
    interp = _sys.executable or "python3"

    slurm_file = target_dir / "lobster_slurm.sh"
    content = f"""#!/bin/bash
#SBATCH -p debug                # 分区（队列）
#SBATCH -A slurm1               # 账户/项目名
#SBATCH -N 1                    # 节点数
#SBATCH --ntasks-per-node={lobster_cores}    # LOBSTER 最优线程数
#SBATCH --mem=350G              # 内存限制
#SBATCH -t 72:00:00             # 最大运行时间
#SBATCH -J lobster_calc         # 作业名称
#SBATCH -o lobster_%j.out       # 标准输出
#SBATCH -e lobster_%j.err       # 错误输出

cleanup() {{
    echo "Caught signal, cleaning up child processes..."
    pkill -P $$
    exit
}}
trap cleanup EXIT SIGINT SIGTERM

ulimit -s unlimited
export OMP_NUM_THREADS={lobster_cores}
export MKL_NUM_THREADS={lobster_cores}

LOBSTER_EXE="{lobster_bin}"

echo "LOBSTER Job started at: $(date)"
echo "Running on nodes: $SLURM_JOB_NODELIST"
echo "Allocated OpenMP threads: {lobster_cores}"
echo "LOBSTER binary: $LOBSTER_EXE"

if [ ! -x "$LOBSTER_EXE" ]; then
    echo "Error: LOBSTER 可执行文件不存在或不可执行: $LOBSTER_EXE"
    exit 1
fi

if [ ! -f "CONTCAR" ] && [ -f "POSCAR" ]; then
    cp POSCAR CONTCAR
fi

# LOBSTER 需要波函数：WAVECAR 或 vaspwave.h5
if [ ! -f "WAVECAR" ] && [ ! -f "vaspwave.h5" ]; then
    echo "Error: 既没有 WAVECAR 也没有 vaspwave.h5 —— LOBSTER 必须有波函数"
    exit 1
fi

for file in POSCAR POTCAR lobsterin; do
    if [ ! -f "$file" ]; then
        echo "Error: $file not found for LOBSTER calculation!"
        exit 1
    fi
done

$LOBSTER_EXE > lobsterout 2>&1
rc=$?
echo "LOBSTER exit code: $rc"
echo "LOBSTER Job finished at: $(date)"

# ==========================================
# 自动后处理：解析 COHP / COOP / COBI 绘图数据
# ==========================================
if [ -f "lobsterout" ]; then
    if grep -qi "basis set not supported\\|ERROR" lobsterout; then
        echo "[!] lobsterout 里有报错，仍尝试转换已生成的数据"
    fi
    echo "[*] 正在执行曲线数据转换..."
    {interp} post_lobster.py || echo "[!] post_lobster.py 执行失败，看上面的报错"
fi

echo "Done. 结果: COHPCAR.lobster / COOPCAR.lobster / COBI_CAR 与 *_PLOT_DATA.dat"
"""
    slurm_file.write_text(content, encoding="utf-8")
    slurm_file.chmod(0o755)
    return slurm_file


def run_cohp_workflow(args=None):
    """🚀 VASPFLOW COHP: 晶体轨道哈密顿布居环境构建、单参数曲线控制与自动级联提交"""
    base_dir = Path(".")
    target_folder = args[0] if (args and len(args) > 0) else "cohp"
    tp = base_dir / target_folder

    print("\n" + "=" * 95)
    print(f" 🧭 VASPFLOW MODE: COHP 晶体轨道哈密顿布居环境构建 ➡️ [ 目标域: ./{target_folder}/ ]")
    print("=" * 95)

    # 1. 结构与几何解析
    src_structure = base_dir / "CONTCAR" if (base_dir / "CONTCAR").exists() and (base_dir / "CONTCAR").stat().st_size > 0 else base_dir / "POSCAR"
    if not src_structure.exists() or src_structure.stat().st_size == 0:
        print("[-] 错误: 当前目录下未检测到任何有效的 CONTCAR 或 POSCAR 结构资产！")
        return

    cell, elements, counts, coords, atom_labels, atom_symbols = parse_structure_geometry(src_structure)
    label_to_idx = {label.lower(): idx for idx, label in enumerate(atom_labels)}

    # -------------------------------------------------------------
    # 单一参数控制曲线输出
    # -------------------------------------------------------------
    print("\n[1/4] 曲线输出模式参数控制 (One-Parameter Curve Control):")
    print("  [0] 无曲线   : 禁用所有曲线，仅做布居数/积分清单分析 (写入 skipCOHP 与 skipCOOP)")
    print("  [1] 全量输出 : 生成全部三类曲线 (COHP + COOP + COBI)")
    print("  [2] 经典组合 : 生成标准双曲线 (COHP + COOP) [默认推荐]")
    print("  [3] 仅 COHP  : 仅生成 -COHP 曲线 (写入 skipCOOP)")
    print("  💡 (亦支持直接输入 'cohp,cobi' 等自定义组合)")
    curve_mode_in = input(" 请输入曲线控制参数代码 [0/1/2/3, 回车默认 2]: ").strip() or "2"

    gen_probe = LobsterinGenerator(elements)
    gen_probe.set_curve_mode(curve_mode_in)
    has_any_curve = (gen_probe.calc_cohp or gen_probe.calc_coop or gen_probe.calc_cobi)

    status_tags = []
    if gen_probe.calc_cohp: status_tags.append("COHPCAR.lobster")
    if gen_probe.calc_coop: status_tags.append("COOPCAR.lobster")
    if gen_probe.calc_cobi: status_tags.append("COBICAR.lobster")

    if has_any_curve:
        print(f"      [√] 曲线输出锁定: 激活【{', '.join(status_tags)}】及其规整化画图文件")
    else:
        print(f"      [√] 纯计算模式锁定: 已跳过所有逐点扫描曲线（仅输出积分清单）")

    # -------------------------------------------------------------
    # 成键模式选择
    # -------------------------------------------------------------
    print("\n[2/4] 成键分析与投影模式选择:")
    print("  [1] 指定具体两个原子 (如 Fe1 O4 或 Fe2-O1，点对点精确计算)")
    print("  [2] 指定单个中心原子及其对应配体 (如中心 Fe1，按截断半径搜索配位键)")
    print("  [3] 指定一类或多类中心元素与对应配体 (如 'Fe, Co'，分别定制半径批量搜索)")
    print("  [4] 全局自动成键投影 (无需手动选点，由 LOBSTER 全局自动探测配位键)")
    mode = input("请选择成键模式序号 (1/2/3/4, 回车默认 1): ").strip() or "1"

    selected_bonds = []
    use_generator = (mode == '4')

    if mode == '1':
        while True:
            pair_str = input("  [?] 请输入目标成键的两个原子标签 (如 'Fe1 O4' 或 'Fe1-O4'): ").strip()
            tokens = [t.strip() for t in re.split(r'[-\s,]+', pair_str) if t.strip()]
            if len(tokens) == 2 and tokens[0].lower() in label_to_idx and tokens[1].lower() in label_to_idx:
                idx1 = label_to_idx[tokens[0].lower()]
                idx2 = label_to_idx[tokens[1].lower()]
                b_res = find_bonds_by_center(idx1, coords, cell, atom_symbols, 10.0, [atom_symbols[idx2]])
                dist = next((d for c, i, d in b_res if i == idx2), 0.0)
                selected_bonds.append((idx1, idx2, dist))
                break
            print("[-] 标签输入无效，请重新输入。")

    elif mode == '2':
        while True:
            center_str = input("  [?] 请输入中心原子标签 (如 Fe1): ").strip()
            if center_str.lower() in label_to_idx:
                c_idx = label_to_idx[center_str.lower()]
                print(f"      -> 已锁定中心原子: {atom_labels[c_idx]} (全局行号 #{c_idx + 1})")
                break
            print("[-] 标签输入无效，请重新输入。")

        r_input = input("  [?] 请输入配体最大搜索截断半径 R_max (单位 Å, 回车默认 3.0): ").strip()
        r_max = float(r_input) if r_input else 3.0

        ligands_in = input("  [?] 请输入候选配体元素种类 (空格隔开，直接回车表示全部种类): ").strip()
        ligand_list = None if (not ligands_in or ligands_in.lower() == 'all') else ligands_in.split()
        selected_bonds = find_bonds_by_center(c_idx, coords, cell, atom_symbols, r_max, ligand_list)

    elif mode == '3':
        while True:
            target_in = input("  [?] 请输入指定的一类或多类中心原子元素 (如 'Fe' 或 'Fe, Co'): ").strip()
            tokens = [t.strip() for t in re.split(r'[,;\s]+', target_in) if t.strip()]
            matched_centers = [next((e for e in elements if e.lower() == t.lower()), None) for t in tokens]
            matched_centers = [e for e in matched_centers if e]
            if matched_centers:
                break
            print("[-] 未匹配到任何有效元素，请重新输入。")

        seen_pairs = set()
        for target_el in matched_centers:
            print(f"\n  ⚙️  配置中心元素 【{target_el}】 的检索规则:")
            r_in = input(f"      [?] 请输入 【{target_el}】 的搜索半径 R_max (单位 Å, 回车默认 2.5): ").strip()
            r_max = float(r_in) if r_in else 2.5

            lig_in = input(f"      [?] 请输入 【{target_el}】 的候选配体元素 (回车默认全部): ").strip()
            lig_list = None if (not lig_in or lig_in.lower() == 'all') else [x.strip() for x in re.split(r'[,;\s]+', lig_in) if x.strip()]

            added_for_el = 0
            for idx, sym in enumerate(atom_symbols):
                if sym == target_el:
                    b_list = find_bonds_by_center(idx, coords, cell, atom_symbols, r_max, lig_list)
                    for c_i, t_i, d in b_list:
                        pair_key = tuple(sorted((c_i, t_i)))
                        if pair_key not in seen_pairs:
                            seen_pairs.add(pair_key)
                            selected_bonds.append((c_i, t_i, d))
                            added_for_el += 1
            print(f"      [√] 中心元素 【{target_el}】 检索完毕，捕获 {added_for_el} 条有效成键。")

    # 曲线兜底：若需要曲线但未捕获到任何成键，强制切换至全局生成器
    if has_any_curve and not selected_bonds and not use_generator:
        print("  [-] 提示: 未检索到有效成键。已自动切换为【全局自动成键投影 (cohpGenerator)】以保证曲线正常输出！")
        use_generator = True

    tp.mkdir(parents=True, exist_ok=True)
    list_file = tp / "COHP_BONDS_LIST.txt"
    with open(list_file, 'w', encoding='utf-8') as f:
        f.write(f"序号 | 成键化学键标识 | POSCAR 原子行号 | 键长 (Å)\n")
        f.write("-" * 65 + "\n")
        for i, (a1, a2, d) in enumerate(selected_bonds, 1):
            f.write(f"{i:4d} | {atom_labels[a1]}-{atom_labels[a2]:<12s} | atom {a1+1:3d} - atom {a2+1:3d} | {d:8.4f}\n")

    if selected_bonds:
        print("\n" + "-" * 80)
        print(f" 📋 已成功锁定 {len(selected_bonds)} 条成键分析通道 (写入 lobsterin):")
        print("-" * 80)
        for i, (a1, a2, d) in enumerate(selected_bonds, 1):
            print(f"  [{i:2d}] {atom_labels[a1]}-{atom_labels[a2]:<10s} (atom {a1+1} - atom {a2+1}) | 键长: {d:.4f} Å")
        print("-" * 80)
    elif use_generator:
        print("\n[*] 采用全局 cohpGenerator from 0.8 to 3.5 自动生成成键曲线。")

    # -------------------------------------------------------------
    # 核心参数配置
    # -------------------------------------------------------------
    print("\n[3/4] LOBSTER 核心计算参数配置:")
    threads_in = input("  [?] 请输入计算使用的 CPU 核心数 (回车默认 16): ").strip()
    lobster_cores = int(threads_in) if (threads_in.isdigit() and int(threads_in) > 0) else 16

    gen = LobsterinGenerator(elements, threads=lobster_cores)
    gen.set_curve_mode(curve_mode_in)
    gen.use_cohp_generator = use_generator

    e_range_in = input("  [?] 能量窗口 [起始, 结束] (例如 '-12 6', 回车默认 '-12 6'): ").strip()
    if e_range_in:
        vals = [float(x) for x in re.findall(r'[-\d\.]+', e_range_in)]
        if len(vals) >= 2:
            gen.energy_range = (min(vals[0], vals[1]), max(vals[0], vals[1]))

    cohp_steps_in = input("  [?] 采样点数 COHPSteps (回车默认 2001): ").strip()
    if cohp_steps_in.isdigit():
        gen.cohp_steps = int(cohp_steps_in)

    smear_in = input("  [?] 高斯展宽 (回车默认 0.05): ").strip()
    if smear_in:
        try: gen.gaussian_smearing = float(smear_in)
        except ValueError: pass

    basis_in = input("  [?] 基组选择 (0=bunge, 1=koga, 2=pbeVaspFit2015, 回车默认 2): ").strip() or "2"
    gen.basis_type = LobsterinGenerator.BASIS_PRESETS.get(basis_in, 'pbeVaspFit2015')

    h_real_in = input("  [?] 是否输出实空间哈密顿矩阵 writeRealSpaceHamiltonian? (y/n, 回车默认 n): ").strip().lower()
    gen.write_real_space_hamiltonian = (h_real_in in ['y', 'yes', '1', 'true'])

    for a1, a2, _ in selected_bonds:
        gen.add_bond(a1 + 1, a2 + 1)

    gen.write(tp / "lobsterin")

    # -------------------------------------------------------------
    # 组装 VASP 环境与级联提交
    # -------------------------------------------------------------
    print("\n[4/4] 正在装配级联计算流水线...")
    shutil.copy2(src_structure, tp / "POSCAR")
    for f in ["POTCAR", "KPOINTS", "vasp_slurm.sh", "CHGCAR", "WAVECAR"]:
        src_f = base_dir / f
        if src_f.exists() and src_f.stat().st_size > 0:
            shutil.copy2(src_f, tp / f)

    # LOBSTER 画 COHP 曲线需要四面体法（多 k 点）；Gamma 单点会退回
    # Gaussian smearing，此时它只写 ICOHPLIST、不写 COHPCAR。
    if _is_single_kpoint(tp / "KPOINTS"):
        print("\n[!] 当前 KPOINTS 只有 1 个 k 点（Gamma 单点）")
        print("    LOBSTER 会用 Gaussian smearing 代替四面体法做积分（能出 COHPCAR，但精度略低、更慢）")
        print("    想要更可靠的 COHP，建议至少 3x3x3 或按 KSPACING≈0.25 Å⁻¹ 加密")
        ans = input("  [?] 是否自动改成 k 网格？(y/n, 回车默认 n): ").strip().lower() or "n"
        if ans == "y":
            geom = _read_poscar_full(tp / "POSCAR")
            cell = geom[1] if geom else None
            mesh = _kmesh_from_cell(cell) if cell is not None else None
            if mesh:
                (tp / "KPOINTS").write_text(
                    "Automatic mesh\n0\nGamma\n{} {} {}\n0 0 0\n".format(*mesh),
                    encoding="utf-8")
                print(f"  [√] KPOINTS 已改为 {mesh[0]}x{mesh[1]}x{mesh[2]}（KSPACING≈0.25 Å⁻¹）")
            else:
                (tp / "KPOINTS").write_text(
                    "Automatic mesh\n0\nGamma\n3 3 3\n0 0 0\n", encoding="utf-8")
                print("  [√] 无法从晶胞估网格，已退回 3x3x3")

    if (base_dir / "INCAR").exists():
        shutil.copy2(base_dir / "INCAR", tp / "INCAR")
    else:
        (tp / "INCAR").touch()

    inherited_algo = get_inherited_algo()
    overrides = {
        'NSW': 0,
        'IBRION': -1,
        'ISYM': -1,
        'LWAVE': ".TRUE.",
        'LCHARG': ".TRUE.",
        'ALGO': inherited_algo
    }
    smart_modify_incar(tp / "INCAR", overrides, to_disable=['ISIF', 'EDIFFG', 'POTIM'])

    # LOBSTER 的 pCOHP 要求 NBANDS ≥ 基函数总数，少了会直接禁用 pCOHP
    # （lobsterout: "you need to use at least N bands"）。这里提前核对并抬高。
    need = required_bands(tp / "lobsterin", elements, counts)
    if need:
        cur = None
        try:
            for raw in (tp / "INCAR").read_text(encoding="utf-8", errors="ignore").splitlines():
                line = raw.split("#")[0].split("!")[0]
                if "=" in line and line.split("=", 1)[0].strip().upper() == "NBANDS":
                    cur = int(float(line.split("=", 1)[1].strip()))
        except Exception:
            cur = None
        # pCOHP 要求"能带数 = 局域基函数数"：
        #   少了 -> lobsterout 报 'too few bands' 并禁用 pCOHP；
        #   多了 -> 报 'more PAW bands than local basis'，393 以上被忽略，
        #           而且同样会把 COHPCAR 一起跳过。所以这里强制写成等值。
        if cur != need:
            smart_modify_incar(tp / "INCAR", {"NBANDS": need})
            if cur is None:
                print(f"  [i] 未指定 NBANDS -> 设为 {need}（= LOBSTER 局部基函数数）")
            elif cur < need:
                print(f"  [!] NBANDS = {cur} < 基函数数 {need} -> 改为 {need}")
                print("      少了 LOBSTER 会报 'too few bands' 并禁用 pCOHP")
            else:
                print(f"  [!] NBANDS = {cur} > 基函数数 {need} -> 改为 {need}")
                print("      多了 LOBSTER 会忽略高能带并把 COHPCAR 一起跳过")
        else:
            print(f"  [√] NBANDS = {cur} 正好等于 LOBSTER 基函数数 {need}")

    lobster_bin = ensure_lobster_available()
    print(f"  [√] LOBSTER 可执行: {lobster_bin}")

    # LOBSTER 的基组是 PAW-PBE 标准版本，_pv/_sv/_d 等半芯态版本常报
    # "basis set not supported"，提前提醒，省得排到一半才失败
    variants = _potcar_variants(tp / "POTCAR")
    if variants:
        print(f"  [!] POTCAR 里有变体赝势: {' '.join(variants)}")
        print("      LOBSTER 只支持标准 PAW_PBE 基组；若 lobsterout 报 "
              "'basis set not supported'，需要换成普通版本重算 SCF")

    create_lobster_slurm_script(tp, lobster_bin, lobster_cores)

    # 必须走 TaskSubmitter：否则 --no-submit 演练模式拦不住这里的直接 sbatch
    vasp_job_id = TaskSubmitter.submit_job(tp, "vasp_slurm.sh", desc="COHP VASP 静态自洽")

    if vasp_job_id:
        lobster_jid = TaskSubmitter.submit_dependent_job(
            tp, vasp_job_id, script_name="lobster_slurm.sh", desc="COHP LOBSTER 级联"
        )
        if lobster_jid:
            print(f"  🔗 [阶段二] 已挂接 LOBSTER 级联任务 (依赖 Job {vasp_job_id} -> Job {lobster_jid})")
        else:
            print(f"  [-] 级联提交未成功，请在一阶段完成后手动提交: cd cohp && sbatch lobster_slurm.sh")
        if has_any_curve:
            print(f"     💡 完工后将自动生成作图数据: {', '.join([s.replace('.lobster', '_PLOT_DATA.dat') for s in status_tags])}")
    else:
        print("  [-] 未能提交 VASP 作业（或处于 --no-submit 模式），请手动提交: cd cohp && sbatch vasp_slurm.sh")