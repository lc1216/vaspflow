# -*- coding: utf-8 -*-
import os
import sys
import re
import time
import shlex
import shutil
import subprocess
from pathlib import Path
from core import parse_poscar, smart_modify_incar, get_fft_grid_from_outcar
from ui import TaskSubmitter, job_is_running
from .batch import is_batch_args, run_bader_batch, run_bader_vtst_batch

# =====================================================================
# 🛠️ VTST Scripts 路径配置中心
# =====================================================================
VTST_SCRIPTS_DIR = "/home/user/vasp/vtstscripts-1040"


def get_inherited_algo():
    """反演当前母版 INCAR 中的 ALGO 设置"""
    algo_val = "Normal"
    incar_path = Path("INCAR")
    if incar_path.exists():
        try:
            with open(incar_path, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    line_clean = line.split('#')[0].split('!')[0].strip()
                    if '=' in line_clean:
                        k, v = map(str.strip, line_clean.split('=', 1))
                        if k.upper() == 'ALGO':
                            algo_val = v
                            break
        except Exception:
            pass
    return algo_val


def get_bader_cmd():
    """解析 bader 执行程序：setup 配置 -> ~/.bashrc 别名 -> PATH。"""
    try:
        from tools.setup import resolve as _resolve
        got = _resolve("bader")
        if got and got != "bader":
            return got
    except Exception:
        pass
    bader_cmd = 'bader'
    bashrc_path = Path.home() / ".bashrc"
    if bashrc_path.exists():
        try:
            with open(bashrc_path, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    line_clean = line.strip()
                    if line_clean.startswith("alias bader="):
                        match = re.search(r"alias bader=['\"](.*?)['\"]", line_clean)
                        if match:
                            bader_cmd = match.group(1)
                            break
        except Exception:
            pass
    return bader_cmd


def get_chgsum_script():
    """动态检索 chgsum.pl 路径"""
    custom_path = Path(VTST_SCRIPTS_DIR) / "chgsum.pl"
    if custom_path.exists():
        return str(custom_path)
    which_path = shutil.which("chgsum.pl")
    if which_path:
        return which_path
    return str(custom_path)


def generate_bader_summary(tp, base_dir=None):
    """解析 ACF.dat 并联动 POTCAR 与结构生成 9 列精细对齐的 bader.out 报告"""
    if base_dir is None:
        base_dir = Path(".")
        
    src_structure = base_dir / "CONTCAR" if (base_dir / "CONTCAR").exists() and (base_dir / "CONTCAR").stat().st_size > 0 else base_dir / "POSCAR"
    if (not src_structure.exists() or src_structure.stat().st_size == 0) and (tp / "POSCAR").exists():
        src_structure = tp / "POSCAR"

    atom_element_list = []
    p_elements = []
    if src_structure.exists() and src_structure.stat().st_size > 0:
        try:
            p_elements, p_counts, _, _, _ = parse_poscar(src_structure)
            for el, count in zip(p_elements, p_counts):
                atom_element_list.extend([el] * count)
        except Exception as e:
            print(f"  [-] 提示: 结构骨架解析失败 ({e})，取消多维大表对齐。")

    zval_dict = {}
    potcar_path = base_dir / "POTCAR" if (base_dir / "POTCAR").exists() else tp / "POTCAR"
    if potcar_path.exists() and atom_element_list:
        try:
            with open(potcar_path, 'r', encoding='utf-8', errors='ignore') as f:
                pot_lines = f.readlines()
            zval_vals = []
            for pline in pot_lines:
                if "ZVAL" in pline:
                    match_zval = re.search(r"ZVAL\s*=\s*([\d\.]+)", pline)
                    if match_zval:
                        zval_vals.append(float(match_zval.group(1)))
            for el, zv in zip(p_elements, zval_vals):
                zval_dict[el] = zv
        except Exception as e:
            print(f"  [-] 提示: POTCAR 价电子反演解析中断 ({e})。")

    acf_path = tp / "ACF.dat"
    if acf_path.exists() and atom_element_list:
        try:
            with open(acf_path, 'r', encoding='utf-8') as f:
                acf_lines = f.readlines()

            bader_out_path = tp / "bader.out"
            with open(bader_out_path, 'w', encoding='utf-8') as out_f:
                out_f.write(f"{'ELEMENT':<8s} {'X':^12s} {'Y':^12s} {'Z':^12s} {'CHARGE':^12s} {'ZVAL':^10s} {'ZVAL-CHARGE':^13s} {'MIN DIST':^11s} {'ATOMIC VOL':^12s}\n")
                out_f.write("-" * 110 + "\n")

                atom_idx = 0
                for aline in acf_lines:
                    line_s = aline.strip().split()
                    if not line_s or len(line_s) < 7 or not line_s[0].isdigit():
                        continue

                    x = float(line_s[1])
                    y = float(line_s[2])
                    z = float(line_s[3])
                    charge = float(line_s[4])
                    min_dist = float(line_s[5])
                    atom_vol = float(line_s[6])

                    if atom_idx < len(atom_element_list):
                        el = atom_element_list[atom_idx]
                        zval = zval_dict.get(el, 0.0)
                        net_charge = zval - charge
                        out_f.write(f"{el:<8s} {x:12.6f} {y:12.6f} {z:12.6f} {charge:12.6f} {zval:10.3f} {net_charge:13.6f} {min_dist:11.6f} {atom_vol:12.6f}\n")
                        atom_idx += 1
                out_f.write("-" * 110 + "\n")
            print(f"  [√] 成功熔炼并衍生出多维交叉透视表: ./{tp.name}/bader.out")
        except Exception as e:
            print(f"  [-] 错误: 组装写入 bader.out 期间触发异常 ({e})")


def run_bader_workflow(args):
    """🚀 VASPFLOW BADER: 常规价电子 Bader 电荷拓扑拆解

    子模式: `python vaspflow.py bader batch`
      —— 以当前目录为容器（如 defect/），批量分析其下所有子目录。
    """
    if is_batch_args(args):
        run_bader_batch(args[1:])
        return
    target_dir = args[0] if len(args) > 0 else 'bader'
    print(f"\n=== [VASPFLOW MODE: BADER] 建立常规 Bader 电荷分析子目录: {target_dir} ===")
    base_dir = Path(".")
    tp = base_dir / target_dir
    tp.mkdir(exist_ok=True)

    src_chgcar = base_dir / "CHGCAR"
    if not src_chgcar.exists() or src_chgcar.stat().st_size == 0:
        print("[-] VASPFLOW 错误: 当前执行目录下未检测到关键的电荷密度资产 CHGCAR！")
        sys.exit(1)

    print(f"[*] 正在复制电荷密度资产至隔离执行空间...")
    shutil.copy2(src_chgcar, tp / "CHGCAR")
    for extra_f in ["AECCAR0", "AECCAR2"]:
        if (base_dir / extra_f).exists() and (base_dir / extra_f).stat().st_size > 0:
            shutil.copy2(base_dir / extra_f, tp / extra_f)

    bader_cmd = get_bader_cmd()
    print(f"[*] 正在子计算域 [./{target_dir}] 中唤醒 Bader 核心计算引擎...")
    try:
        cmd_tokens = shlex.split(bader_cmd) + ['CHGCAR']
        subprocess.run(cmd_tokens, cwd=tp, check=True)
        print(f"\n[√] 🎉 Bader 基础网格拓扑计算完成，正在执行结构与价电子多维对齐...")
        generate_bader_summary(tp, base_dir)
        print(f"\n[√] 🎉 Bader 分析执行完毕！全量数据已导出至 ./{target_dir}/ 目录下。\n")
    except subprocess.CalledProcessError as e:
        print(f"[-] 核心错误: Bader 计算引擎在执行过程中发生异常崩溃 ({e})。")
    except FileNotFoundError:
        print("[-] 核心错误: 未能在系统环境或 ~/.bashrc 中解析到可用的 'bader' 命令！")


def finalize_vtst_bader(tp, base_dir, target_dir=None):
    """AECCAR0 + AECCAR2 -> chgsum.pl -> bader -ref CHGCAR_sum -> bader.out

    从 run_bader_vtst_workflow 抽出，供单目录流程与批量守护进程共用。
    返回是否完整走完。
    """
    tp, base_dir = Path(tp), Path(base_dir)
    if target_dir is None:
        target_dir = tp.name

    if not ((tp / "AECCAR0").exists() and (tp / "AECCAR2").exists() and (tp / "AECCAR0").stat().st_size > 0):
        print(f"[-] 致命异常: 在 ./{target_dir}/ 中未检测到有效的 AECCAR0/AECCAR2 文件！")
        return False

    print(f"\n  [√] 核心全电子电荷资产 (AECCAR0, AECCAR2) 锁定成功！")

    if tp.resolve() != base_dir.resolve():
        for f in ["CHGCAR", "AECCAR0", "AECCAR2", "POTCAR", "CONTCAR", "POSCAR"]:
            if (base_dir / f).exists() and (base_dir / f).stat().st_size > 0 and not (tp / f).exists():
                shutil.copy2(base_dir / f, tp / f)

    chgsum_script = get_chgsum_script()
    if not Path(chgsum_script).exists():
        print(f"[-] 严重错误: 未能在以下路径定位到 chgsum.pl: {chgsum_script}")
        return False

    print(f"  [*] 正在调用 chgsum.pl 融合全电子网格 (AECCAR0 + AECCAR2 -> CHGCAR_sum)...")
    try:
        perl_cmd = ["perl", chgsum_script, "AECCAR0", "AECCAR2"]
        subprocess.run(perl_cmd, cwd=tp, check=True)
        print(f"  [√] 融合完成: ./{target_dir}/CHGCAR_sum 已生成！")
    except subprocess.CalledProcessError as e:
        print(f"[-] 错误: 执行 chgsum.pl 失败: {e}")
        return False
    except FileNotFoundError:
        print(f"[-] 错误: 系统未找到 perl 执行器。")
        return False

    bader_cmd = get_bader_cmd()
    print(f"  [*] 正在唤醒 Bader 核心引擎执行高精零通量面分割 (参考网格: CHGCAR_sum)...")
    try:
        cmd_tokens = shlex.split(bader_cmd) + ['CHGCAR', '-ref', 'CHGCAR_sum']
        subprocess.run(cmd_tokens, cwd=tp, check=True)
        print(f"  [√] Bader 计算成功，正在融合 POTCAR 价电子数进行报告对齐...")
        generate_bader_summary(tp, base_dir)
        print("\n" + "=" * 90)
        print(f"[√] 🎉 VTST-Bader 全流程自动化执行圆满大功告成！")
        print(f"    👉 最终精细对齐报告文件: ./{target_dir}/bader.out")
        print("=" * 90 + "\n")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[-] 核心错误: Bader 计算引擎执行崩溃: {e}")
    except FileNotFoundError:
        print("[-] 核心错误: 未能在系统环境中找到可用的 'bader' 命令！")
    return False


def run_bader_vtst_workflow(args, deploy_only=False):
    """🚀 VASPFLOW BADER_VTST: 自动部署环境、提交 sbatch、实时监听收敛并自动完成 Bader 全电荷求解

    deploy_only=True 时只做"部署 + 提交"并返回 Job ID，不做等待与后处理，
    供 `python vaspflow.py bader_vtst batch` 的并发提交阶段使用。
    """
    if not deploy_only and is_batch_args(args):
        run_bader_vtst_batch(args[1:])
        return None
    target_dir = args[0] if len(args) > 0 else 'bader_vtst'
    print(f"\n" + "=" * 90)
    print(f" 🧭 VASPFLOW VTST-BADER 全自动无人值守流水线 ➡️ [ 目标域: ./{target_dir}/ ]")
    print("=" * 90)

    base_dir = Path(".")
    tp = base_dir if base_dir.resolve().name == target_dir else (base_dir / target_dir)
    tp.mkdir(exist_ok=True)

    job_id = None

    # 1. 检查是否存在 AECCAR0 和 AECCAR2 资产
    has_aeccar_in_base = (base_dir / "AECCAR0").exists() and (base_dir / "AECCAR2").exists() and (base_dir / "AECCAR0").stat().st_size > 0
    has_aeccar_in_tp = (tp / "AECCAR0").exists() and (tp / "AECCAR2").exists() and (tp / "AECCAR0").stat().st_size > 0

    # 2. 若缺少资产，自动部署并提交任务
    if not has_aeccar_in_base and not has_aeccar_in_tp:
        print(f"  [-] [前置检测] 当前目录下未检测到 AECCAR0 和 AECCAR2 资产！")
        print(f"  [*] 正在自动化构建生成全电子资产的高精自洽计算环境...")

        src_structure = base_dir / "CONTCAR" if (base_dir / "CONTCAR").exists() and (base_dir / "CONTCAR").stat().st_size > 0 else base_dir / "POSCAR"
        if not src_structure.exists() or src_structure.stat().st_size == 0:
            print(f"[-] 错误: 当前目录下未检测到任何有效的 POSCAR 或 CONTCAR 资产！")
            return
        # tp 与 base_dir 可能是同一个目录（例如在名为 bader_vtst 的目录里运行 bader_vtst），
        # 那时 copy2 会变成"复制到自身"，在 POSIX 上抛 SameFileError。
        if tp.resolve() != base_dir.resolve():
            shutil.copy2(src_structure, tp / "POSCAR")

            for f in ["POTCAR", "KPOINTS", "vasp_slurm.sh", "WAVECAR", "CHGCAR"]:
                if (base_dir / f).exists() and (base_dir / f).stat().st_size > 0:
                    shutil.copy2(base_dir / f, tp / f)

        if (base_dir / "INCAR").exists():
            shutil.copy2(base_dir / "INCAR", tp / "INCAR")

        inherited_algo = get_inherited_algo()
        overrides = {
            'LAECHG': ".TRUE.",
            'LCHARG': ".TRUE.",
            'LWAVE': ".FALSE.",
            'NSW': 0,
            'IBRION': -1,
            'ALGO': inherited_algo
        }
        if (tp / "WAVECAR").exists():
            overrides['ISTART'] = 1
        if (tp / "CHGCAR").exists():
            overrides['ICHARG'] = 1

        grid = get_fft_grid_from_outcar(".")
        if grid:
            overrides.update(grid)

        smart_modify_incar(tp / "INCAR", overrides, to_disable=["ISIF", "EDIFFG"])
        print(f"  [√] 续算环境组装完毕 (LAECHG=.TRUE., NSW=0, 锁定原网格及波函数热启动)")

        # 统一使用 TaskSubmitter 提交
        job_id = TaskSubmitter.submit_job(tp, "vasp_slurm.sh", desc="VTST AECCAR Gen")
        if not job_id:
            return None
        if deploy_only:
            return job_id          # 批量模式：等待与后处理交由守护进程完成

        print(f"\n  ⏱️  [自动监听守护已启动] 正在追踪 Job ID: {job_id} 的自洽进程...")
        print("      (系统每 10 秒轮询一次作业状态，完成后将无缝衔接执行 Bader 分析)")
        
        while True:
            time.sleep(10)
            if not job_is_running(job_id):
                print(f"\n  [√] Job ID {job_id} 已运行完毕离开队列！开始检验资产完整度...")
                break

    # 3. 资产齐备：调用 chgsum.pl 与 bader -ref
    finalize_vtst_bader(tp, base_dir, target_dir)
    return job_id