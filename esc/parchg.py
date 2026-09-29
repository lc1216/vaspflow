# -*- coding: utf-8 -*-
import os
import sys
import re
import time
import shutil
import subprocess
import numpy as np
from pathlib import Path
from core import get_fft_grid_from_outcar, smart_modify_incar

# =========================================================================
# 1. 公共基础与参数读取函数 (保持完全不变)
# =========================================================================

def get_inherited_algo():
    """继承当前工作目录下 INCAR 中的 ALGO 设置"""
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

def get_sigma_from_incar(incar_path="INCAR"):
    """从 INCAR 提取展宽参数 SIGMA，默认返回 0.05"""
    sigma = 0.05
    if not Path(incar_path).exists():
        return sigma
    try:
        with open(incar_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                line_clean = line.split('#')[0].split('!')[0].strip()
                if '=' in line_clean:
                    k, v = map(str.strip, line_clean.split('=', 1))
                    if k.upper() == 'SIGMA':
                        sigma = float(v.split()[0])
                        break
    except Exception:
        pass
    return sigma

def parse_parchg_bands(st, bt):
    """解析 EIGENVAL 文件，计算并提取单轨道（VBM/CBM）的积分能量上下界 (传统 parchg 专属)"""
    if not Path("EIGENVAL").exists():
        return None
    with open("EIGENVAL", 'r', encoding='utf-8', errors='ignore') as f:
        lines = f.readlines()
    nb = int(lines[5].split()[2])
    ab = []
    for i in range(nb):
        d = lines[8 + i].split()
        ab.append({'e': float(d[1]), 'o': float(d[3]), 's': 'u'})
        if len(d) > 4:
            ab.append({'e': float(d[2]), 'o': float(d[4]), 's': 'd'})
    ab.sort(key=lambda x: x['e'])
    fl = [b for b in ab if st == 't' or b['s'] == st]
    t = None
    if bt == 'vbm':
        for b in reversed(fl):
            if b['o'] > 0.5:
                t = b
                break
    elif bt == 'cbm':
        for b in fl:
            if b['o'] <= 0.5:
                t = b
                break
    if not t:
        return None
    te, idx = t['e'], ab.index(t)
    le = ab[idx - 1]['e'] if idx > 0 else te - 0.1
    ue = ab[idx + 1]['e'] if idx < len(ab) - 1 else te + 0.1
    return {'bounds': ((te + le) / 2, (te + ue) / 2)}

# =========================================================================
# 2. 重构版 F-BAND 禁带搜索引擎 (支持多带隙识别、半金属与共同真禁带)
# =========================================================================

def _parse_eigenval_structure():
    """解析 EIGENVAL，返回所有能带信息、自旋状态以及各通道有序数组"""
    if not Path("EIGENVAL").exists():
        return False, [], []

    with open("EIGENVAL", 'r', encoding='utf-8', errors='ignore') as f:
        lines = [l.strip() for l in f if l.strip()]

    header_parts = lines[0].split()
    is_spin = (int(header_parts[-1]) == 2)
    total_bands = int(lines[5].split()[2])

    up_bands = []
    dn_bands = []

    # 取第 1 个 K 点（常规 Γ 点或高对称参考点）
    start_line = 7
    for i in range(total_bands):
        parts = lines[start_line + i].split()
        b_idx = int(parts[0])
        e_up = float(parts[1])
        occ_up = float(parts[3])
        up_bands.append({'idx': b_idx, 'e': e_up, 'occ': occ_up, 'spin': 'u'})

        if is_spin and len(parts) >= 5:
            e_dn = float(parts[2])
            occ_dn = float(parts[4])
            dn_bands.append({'idx': b_idx, 'e': e_dn, 'occ': occ_dn, 'spin': 'd'})

    return is_spin, up_bands, dn_bands


def scan_forbidden_bands_joint(e_min, e_max, sigma_threshold=0.05, use_sigma=True):
    """
    重构版核心物理算法：
    1. 扫描各个自旋通道相邻能级的能量跃迁（可识别芯级/深层断层与费米面主能隙）；
    2. 计算自旋向上与自旋向下的共同真禁带，严格核验在交集区间内没有任何其他能带穿越；
    3. 若属于半金属（Half-Metal），给出独立通道能隙作为候选备选；
    4. 输出对应的 4 通道边缘态与 EINT 积分区间。
    """
    is_spin, up_bands, dn_bands = _parse_eigenval_structure()
    if not up_bands:
        print("[-] 错误: 未检测到有效的 EIGENVAL 能级数据！")
        return []

    threshold = sigma_threshold if use_sigma else 1e-4

    def _calc_bounds(target_b, all_b):
        """计算单个特定物理能态的积分能窗 EINT [min, max]"""
        t_idx = target_b['idx'] - 1
        te = target_b['e']
        le = all_b[t_idx - 1]['e'] if t_idx > 0 else te - 0.1
        ue = all_b[t_idx + 1]['e'] if t_idx < len(all_b) - 1 else te + 0.1
        return ((te + le) / 2.0, (te + ue) / 2.0)

    def _get_channel_gaps(band_list):
        gaps = []
        for i in range(len(band_list) - 1):
            b_l = band_list[i]
            b_h = band_list[i + 1]
            gap_size = b_h['e'] - b_l['e']
            if gap_size > threshold:
                is_fund = (b_l['occ'] > 0.8) and (b_h['occ'] < 0.2)
                gaps.append({
                    'low': b_l['e'],
                    'high': b_h['e'],
                    'b_low': b_l,
                    'b_high': b_h,
                    'size': gap_size,
                    'is_fundamental': is_fund
                })
        return gaps

    up_gaps = _get_channel_gaps(up_bands)
    dn_gaps = _get_channel_gaps(dn_bands) if is_spin else up_gaps

    joint_gaps = []

    # 1. 尝试搜索全自旋共同真禁带
    for u in up_gaps:
        for d in dn_gaps:
            inter_low = max(u['low'], d['low'])
            inter_high = min(u['high'], d['high'])
            inter_size = inter_high - inter_low

            if inter_size > threshold:
                if not (inter_high < e_min or inter_low > e_max):
                    # 严谨交叉检验：确认两通道在该重叠能量窗口内均无态
                    has_crossing = False
                    for b in up_bands:
                        if inter_low < b['e'] < inter_high:
                            has_crossing = True
                            break
                    if not has_crossing and is_spin:
                        for b in dn_bands:
                            if inter_low < b['e'] < inter_high:
                                has_crossing = True
                                break

                    if not has_crossing:
                        joint_gaps.append({
                            'gap_low': inter_low,
                            'gap_high': inter_high,
                            'gap_size': inter_size,
                            'center': (inter_low + inter_high) / 2.0,
                            'u_low': u['b_low'], 'u_high': u['b_high'],
                            'd_low': d['b_low'], 'd_high': d['b_high'],
                            'is_fundamental': u['is_fundamental'] and d['is_fundamental'],
                            'type': 'Common_Real_Gap'
                        })

    # 2. 半金属容错策略：如果双自旋未发现共同真禁带，但在能窗内存在单通道显著能隙
    if not joint_gaps and is_spin:
        print("  💡 [半金属/单通道能隙侦测] 未检测到全自旋共同真空禁带，正在提取单通道独立能隙...")
        # 优先提取 Spin-Down 能隙
        for d in dn_gaps:
            if not (d['high'] < e_min or d['low'] > e_max):
                # 寻找在对应能量处最接近该能级的 Spin-Up 能带作为配对参考
                u_l = min(up_bands, key=lambda x: abs(x['e'] - d['low']))
                u_h = min(up_bands, key=lambda x: abs(x['e'] - d['high']))
                joint_gaps.append({
                    'gap_low': d['low'],
                    'gap_high': d['high'],
                    'gap_size': d['size'],
                    'center': (d['low'] + d['high']) / 2.0,
                    'u_low': u_l, 'u_high': u_h,
                    'd_low': d['b_low'], 'd_high': d['b_high'],
                    'is_fundamental': d['is_fundamental'],
                    'type': 'SpinDown_Channel_Gap'
                })
        # 其次提取 Spin-Up 能隙
        for u in up_gaps:
            if not (u['high'] < e_min or u['low'] > e_max):
                d_l = min(dn_bands, key=lambda x: abs(x['e'] - u['low']))
                d_h = min(dn_bands, key=lambda x: abs(x['e'] - u['high']))
                joint_gaps.append({
                    'gap_low': u['low'],
                    'gap_high': u['high'],
                    'gap_size': u['size'],
                    'center': (u['low'] + u['high']) / 2.0,
                    'u_low': u['b_low'], 'u_high': u['b_high'],
                    'd_low': d_l, 'd_high': d_h,
                    'is_fundamental': u['is_fundamental'],
                    'type': 'SpinUp_Channel_Gap'
                })

    joint_gaps.sort(key=lambda x: x['center'])

    final_results = []
    for g_id, g in enumerate(joint_gaps, 1):
        gap_info = {
            'id': g_id,
            'gap_low': g['gap_low'],
            'gap_high': g['gap_high'],
            'gap_size': g['gap_size'],
            'center': g['center'],
            'is_fundamental': g['is_fundamental'],
            'type': g['type'],
            'states': []
        }

        # 1. 禁带下界 - 自旋向上 (Lower Edge, Spin-Up)
        gap_info['states'].append({
            'name': f"gap{g_id}_lower_spin-up",
            'spin': 'u', 'pos': 'lower',
            'band': g['u_low']['idx'],
            'e': g['u_low']['e'],
            'bounds': _calc_bounds(g['u_low'], up_bands)
        })

        # 2. 禁带下界 - 自旋向下 (Lower Edge, Spin-Dn)
        gap_info['states'].append({
            'name': f"gap{g_id}_lower_spin-dn",
            'spin': 'd' if is_spin else 'u', 'pos': 'lower',
            'band': g['d_low']['idx'],
            'e': g['d_low']['e'],
            'bounds': _calc_bounds(g['d_low'], dn_bands if is_spin else up_bands)
        })

        # 3. 禁带上界 - 自旋向上 (Upper Edge, Spin-Up)
        gap_info['states'].append({
            'name': f"gap{g_id}_upper_spin-up",
            'spin': 'u', 'pos': 'upper',
            'band': g['u_high']['idx'],
            'e': g['u_high']['e'],
            'bounds': _calc_bounds(g['u_high'], up_bands)
        })

        # 4. 禁带上界 - 自旋向下 (Upper Edge, Spin-Dn)
        gap_info['states'].append({
            'name': f"gap{g_id}_upper_spin-dn",
            'spin': 'd' if is_spin else 'u', 'pos': 'upper',
            'band': g['d_high']['idx'],
            'e': g['d_high']['e'],
            'bounds': _calc_bounds(g['d_high'], dn_bands if is_spin else up_bands)
        })

        final_results.append(gap_info)

    return final_results

# =========================================================================
# 3. 归档与后台守护监听 (pigz 多核并行加速)
# =========================================================================

def safe_fast_pack_parchg(master_dir, collected_files, tar_name="PARCHG_all_orbitals.tar.gz", log=None):
    """多核并行 (pigz) 或标准 tar 归档所有生成的 PARCHG 数据文件"""
    tar_path = master_dir / tar_name
    filenames = [cf.name for cf in collected_files]
    total_size_mb = sum(cf.stat().st_size for cf in collected_files) / (1024 * 1024)
    msg = f"[*] 待归档数据总体积: {total_size_mb:.2f} MB\n"
    if log: log.write(msg); log.flush()
    else: print(f"  {msg.strip()}")

    has_pigz = shutil.which("pigz") is not None
    try:
        if has_pigz:
            msg = "[*] 检测到系统级并行压缩引擎 [pigz]，正在启动全速多核压缩...\n"
            if log: log.write(msg); log.flush()
            else: print(f"  {msg.strip()}")
            tar_cmd = ["tar", "-I", "pigz", "-cf", str(tar_path.name)] + filenames
        else:
            msg = "[*] 正在调用系统优化级原生 tar 管道进行压缩...\n"
            if log: log.write(msg); log.flush()
            else: print(f"  {msg.strip()}")
            tar_cmd = ["tar", "-czf", str(tar_path.name)] + filenames

        res = subprocess.run(tar_cmd, cwd=master_dir, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"系统 tar 命令执行失败: {res.stderr.strip()}")

        msg = f"[√] 压缩归档圆满完成: {tar_path.name}\n"
        if log: log.write(msg); log.flush()
        else: print(f"  {msg.strip()}")
        return True
    except Exception as e:
        msg = f"[-] 提示: 调用系统压缩工具异常 ({e})，自动降级为非压缩纯归档模式...\n"
        if log: log.write(msg); log.flush()
        else: print(f"  {msg.strip()}")
        plain_tar = master_dir / tar_name.replace(".tar.gz", ".tar")
        fallback_cmd = ["tar", "-cf", str(plain_tar.name)] + filenames
        subprocess.run(fallback_cmd, cwd=master_dir, check=True)
        msg = f"[√] 快速纯归档打包完成: {plain_tar.name}\n"
        if log: log.write(msg); log.flush()
        else: print(f"  {msg.strip()}")
        return True

def _daemon_parchg_listener(master_dir, target_names, job_records, log_file_path, archive_name="PARCHG_archive.tar.gz"):
    """后台静默守护进程：轮询监听 Slurm 队列并在全部完成后收集打包"""
    with open(log_file_path, "a", encoding="utf-8") as log:
        log.write(f"\n{'='*75}\n")
        log.write(f"⏱️  [PARCHG 守护进程已就绪] PID: {os.getpid()}\n")
        log.write(f"    监听目标任务清单: {', '.join([f'{name} (Job {jid})' for name, _, jid in job_records])}\n")
        log.write(f"{'='*75}\n")
        log.flush()

        while job_records:
            time.sleep(15)
            active_jobs = []
            for sub_name, tp, jid in job_records:
                sq = subprocess.run(["squeue", "-j", str(jid)], capture_output=True, text=True)
                if str(jid) in sq.stdout:
                    active_jobs.append((sub_name, tp, jid))
                else:
                    log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [√] 任务 [{sub_name}] (Job ID: {jid}) 已计算完成离开队列！\n")
                    log.flush()
            job_records = active_jobs

        log.write(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] [*] 所有禁带边缘态计算全部结束！开始收集资产...\n")
        log.flush()

        collected_files = []
        for state_name in target_names:
            tp = master_dir / state_name
            parchg_src = tp / "PARCHG"

            if parchg_src.exists() and parchg_src.stat().st_size > 0:
                target_renamed = master_dir / f"PARCHG_{state_name}"
                shutil.copy2(parchg_src, target_renamed)
                collected_files.append(target_renamed)
                log.write(f"    [+] 提取成功: {target_renamed.name}\n")
            else:
                log.write(f"    [-] 警告: {state_name}/PARCHG 不存在或为空！\n")
            log.flush()

        if collected_files:
            safe_fast_pack_parchg(master_dir, collected_files, tar_name=archive_name, log=log)
            for cf in collected_files:
                try:
                    cf.unlink()
                except Exception:
                    pass
            log.write(f"[√] 中间独立过渡文件已清理，各子目录原版 PARCHG 完好保留。\n")

        log.write(f"\n{'='*75}\n")
        log.write(f"🎉 禁带边 PARCHG 提取流水线圆满完结！守护进程安全退出。\n")
        log.write(f"{'='*75}\n")
        log.flush()

# =========================================================================
# 4. F-BAND 全流程调度接口 (升级禁带展示与派发)
# =========================================================================

def run_fband_workflow(args):
    """🚀 VASPFLOW F-BAND: 重构版指定能量窗搜索双自旋真禁带，并批量派发 4 通道电子密度提取"""
    target_dir = args[0] if len(args) > 0 else 'forbidden_band'
    print("\n" + "=" * 95)
    print(f" 🧭 VASPFLOW MODE: F-BAND 全自旋禁带边扫描与电子态密度流水线 -> [ ./{target_dir}/ ]")
    print("=" * 95)

    base_dir = Path(".")
    master_dir = base_dir / target_dir
    master_dir.mkdir(exist_ok=True)
    log_file_path = base_dir / "fband_daemon.log"

    # 1. 展宽设置交互
    incar_sigma = get_sigma_from_incar("INCAR")
    print(f"\n[1/3] 连续性能级展宽判据 (Smearing) 配置:")
    print(f"      自洽 INCAR 侦测到 SIGMA = {incar_sigma:.4f} eV")
    use_sig_in = input("  [?] 是否采用 SIGMA 作为两能级连续性判据? (两通道能级跃变均需 > SIGMA) [Y/n]: ").strip().lower()
    use_sigma = use_sig_in not in ['n', 'no']

    if use_sigma:
        sig_val_in = input(f"  [?] 请输入判定阈值 SIGMA (eV) [默认: {incar_sigma}]: ").strip()
        sigma_val = float(sig_val_in) if sig_val_in else incar_sigma
    else:
        sigma_val = 1e-4
        print("  [*] 已关闭 SIGMA 展宽判定，将仅以极微小能隙区分绝对能级断开。")

    # 2. 能量窗口交互
    print(f"\n[2/3] 指定拟搜索禁带的能量窗口 (eV):")
    e_win_in = input("  [?] 请输入能量区间 E_min E_max (例如 '-5.0 6.0', 回车默认全能区 '-50.0 20.0'): ").strip()
    if e_win_in:
        parts = e_win_in.split()
        e_min, e_max = float(parts[0]), float(parts[1])
    else:
        e_min, e_max = -50.0, 20.0

    if e_min > e_max:
        e_min, e_max = e_max, e_min

    # 3. 扫描并判定真禁带
    print(f"\n[*] 正在以新物理内核严格扫描在区间 [{e_min:.3f}, {e_max:.3f}] eV 内的禁带结构...")
    gaps = scan_forbidden_bands_joint(e_min, e_max, sigma_threshold=sigma_val, use_sigma=use_sigma)

    if not gaps:
        print(f"[-] 提示: 在区间 [{e_min}, {e_max}] eV 内未发现满足判据的禁带结构。")
        return

    # 输出清单表并核验对齐状态
    info_file = master_dir / "FORBIDDEN_BANDS_INFO.txt"
    all_target_states = []
    with open(info_file, 'w', encoding='utf-8') as f_info:
        f_info.write(f"=== 能量区间 [{e_min}, {e_max}] eV 双自旋禁带及四通道边缘态解析表 ===\n")
        f_info.write(f"判定阈值: {sigma_val} eV | 启用 SIGMA 判据: {use_sigma}\n\n")

        for g in gaps:
            type_tag = "⭐ [全自旋共同真禁带]" if g['type'] == 'Common_Real_Gap' else f"[{g['type']}]"
            fund_tag = "(基态主能隙)" if g['is_fundamental'] else "(子能带/芯级断层)"
            f_info.write(f"【禁带 #{g['id']}】 范围: [{g['gap_low']:.4f}, {g['gap_high']:.4f}] eV | 带隙宽度: {g['gap_size']:.4f} eV {type_tag} {fund_tag}\n")
            print(f"\n  🎯 识别到【禁带 #{g['id']}】: {type_tag} {fund_tag}")
            print(f"      带隙能量区间 : [{g['gap_low']:.4f}, {g['gap_high']:.4f}] eV (带隙宽度: {g['gap_size']:.4f} eV)")

            s_u_low = next(s for s in g['states'] if s['pos'] == 'lower' and s['spin'] == 'u')
            s_d_low = next(s for s in g['states'] if s['pos'] == 'lower' and s['spin'] == 'd')
            s_u_high = next(s for s in g['states'] if s['pos'] == 'upper' and s['spin'] == 'u')
            s_d_high = next(s for s in g['states'] if s['pos'] == 'upper' and s['spin'] == 'd')

            lower_aligned = abs(s_u_low['e'] - s_d_low['e']) <= sigma_val
            upper_aligned = abs(s_u_high['e'] - s_d_high['e']) <= sigma_val

            print(f"      禁带下界自旋对齐 : {'[√] 已对齐 (ΔE ≤ SIGMA)' if lower_aligned else '[-] 未对齐 (自旋分裂明显)'}")
            print(f"      禁带上界自旋对齐 : {'[√] 已对齐 (ΔE ≤ SIGMA)' if upper_aligned else '[-] 未对齐 (自旋分裂明显)'}")

            for s in g['states']:
                bnd = s['bounds']
                f_info.write(f"  • {s['name']:<26s} | 能带 #{s['band']:3d} | 能级: {s['e']:8.4f} eV | 积分能窗: [{bnd[0]:.4f}, {bnd[1]:.4f}]\n")
                print(f"      -> {s['name']:<26s} | Band #{s['band']:3d} | E={s['e']:7.4f} eV | EINT=[{bnd[0]:.4f}, {bnd[1]:.4f}]")
                all_target_states.append(s)
            f_info.write("-" * 85 + "\n")

    print(f"\n  [+] 禁带边缘能级清单大表已生成: {info_file.resolve()}")

    # 4. 批量生成子目录并派发 Slurm 作业
    print(f"\n[3/3] 正在组装计算环境并向 Slurm 派发计算作业...")
    job_records = []
    target_names = []

    for s in all_target_states:
        sub_name = s['name']
        target_names.append(sub_name)
        tp = master_dir / sub_name
        tp.mkdir(exist_ok=True)

        for f in ["KPOINTS", "WAVECAR", "CHGCAR", "INCAR", "vasp_slurm.sh", "POTCAR"]:
            if (base_dir / f).exists() and (base_dir / f).stat().st_size > 0:
                shutil.copy2(base_dir / f, tp / f)

        if (base_dir / "CONTCAR").exists() and (base_dir / "CONTCAR").stat().st_size > 0:
            shutil.copy2("CONTCAR", tp / "POSCAR")
        elif (base_dir / "POSCAR").exists() and (base_dir / "POSCAR").stat().st_size > 0:
            shutil.copy2("POSCAR", tp / "POSCAR")

        grid = get_fft_grid_from_outcar(".")
        inherited_algo = get_inherited_algo()
        incar_targets = {"LWAVE": ".FALSE.", "LCHARG": ".FALSE.", "ALGO": inherited_algo, "ICHARG": "10"}
        if grid:
            incar_targets.update(grid)

        smart_modify_incar(tp / "INCAR", incar_targets, ["NSW", "ISIF", "IBRION", "EDIFFG"])

        eb = s['bounds']
        with open(tp / "INCAR", 'a', encoding='utf-8') as f:
            f.write(f"\nLPARD = .TRUE.\nNBMOD = -2\nEINT = {eb[0]:.6f} {eb[1]:.6f}\n")

        slurm_script = tp / "vasp_slurm.sh"
        if slurm_script.exists():
            res = subprocess.run(["sbatch", "vasp_slurm.sh"], cwd=tp, capture_output=True, text=True)
            if res.returncode == 0:
                m = re.search(r'Submitted\s+batch\s+job\s+(\d+)', res.stdout.strip(), re.IGNORECASE)
                if m:
                    jid = m.group(1)
                    job_records.append((sub_name, tp, jid))
                    print(f"      [+] 派发成功: {sub_name:<26s} -> Job ID: {jid}")
            else:
                print(f"      [-] 派发失败: {sub_name}: {res.stderr.strip()}")

    if not job_records:
        print("[-] 错误: 未能成功提交任何计算任务。")
        return

    with open(log_file_path, "w", encoding="utf-8") as log:
        log.write(f"=== F-BAND 全自旋禁带监听初始化 ({time.strftime('%Y-%m-%d %H:%M:%S')}) ===\n")
        for s_name, _, jid in job_records:
            log.write(f"已提交: {s_name:<26s} -> Job ID: {jid}\n")

    print("\n" + "-" * 90)
    print("  🚀 所有四通道态密度任务已全量派发！正在注入后台守护监听进程...")
    print(f"  📄 实时运行日志: ./{log_file_path.name}")
    print(f"  📦 计算全部结束时将自动打包为: {target_dir}/PARCHG_forbidden_bands.tar.gz")
    print("-" * 90)

    try:
        pid = os.fork()
        if pid > 0:
            print(f"[√] 守护进程注入成功 (PID: {pid})！控制权已安全交还终端。\n")
            return
    except OSError:
        _daemon_parchg_listener(master_dir, target_names, job_records, log_file_path, "PARCHG_forbidden_bands.tar.gz")
        return

    os.setsid()
    try:
        pid2 = os.fork()
        if pid2 > 0:
            sys.exit(0)
    except OSError:
        pass

    sys.stdout.flush()
    sys.stderr.flush()
    with open(os.devnull, 'r') as devnull_r, open(log_file_path, 'a') as devnull_w:
        os.dup2(devnull_r.fileno(), sys.stdin.fileno())
        os.dup2(devnull_w.fileno(), sys.stdout.fileno())
        os.dup2(devnull_w.fileno(), sys.stderr.fileno())

    _daemon_parchg_listener(master_dir, target_names, job_records, log_file_path, "PARCHG_forbidden_bands.tar.gz")
    sys.exit(0)

# =========================================================================
# 5. 传统 PARCHG 批处理与单轨处理函数 (完全保持原版逻辑)
# =========================================================================

def run_batch_parchg_workflow():
    """并发提交 6 个传统前线轨道 (t/u/d x vbm/cbm) 并注入后台守护监听"""
    print("\n" + "=" * 90)
    print(" 🧭 VASPFLOW PARCHG 批量全自动多轨道流水线 (t/u/d x vbm/cbm)")
    print("=" * 90)

    base_dir = Path(".")
    master_dir = base_dir / "parchg"
    master_dir.mkdir(exist_ok=True)
    log_file_path = base_dir / "parchg_daemon.log"

    targets = [
        ('t', 'vbm'), ('t', 'cbm'),
        ('u', 'vbm'), ('u', 'cbm'),
        ('d', 'vbm'), ('d', 'cbm')
    ]
    job_records = []
    target_names = []

    for spin_t, band_t in targets:
        sub_name = f"{spin_t}_{band_t}"
        target_names.append(sub_name)
        tp = master_dir / sub_name
        tp.mkdir(exist_ok=True)

        ex_data = parse_parchg_bands(spin_t, band_t)
        if not ex_data:
            print(f"[-] 警告: 无法解析轨道 {sub_name} 的能量区间，跳过该项。")
            continue

        for f in ["KPOINTS", "WAVECAR", "CHGCAR", "INCAR", "vasp_slurm.sh", "POTCAR"]:
            if (base_dir / f).exists() and (base_dir / f).stat().st_size > 0:
                shutil.copy2(base_dir / f, tp / f)

        if (base_dir / "CONTCAR").exists() and (base_dir / "CONTCAR").stat().st_size > 0:
            shutil.copy2("CONTCAR", tp / "POSCAR")
        elif (base_dir / "POSCAR").exists() and (base_dir / "POSCAR").stat().st_size > 0:
            shutil.copy2("POSCAR", tp / "POSCAR")

        grid = get_fft_grid_from_outcar(".")
        inherited_algo = get_inherited_algo()
        incar_targets = {"LWAVE": ".FALSE.", "LCHARG": ".FALSE.", "ALGO": inherited_algo, "ICHARG": "10"}
        if grid:
            incar_targets.update(grid)

        smart_modify_incar(tp / "INCAR", incar_targets, ["NSW", "ISIF", "IBRION", "EDIFFG"])
        eb = ex_data['bounds']
        with open(tp / "INCAR", 'a', encoding='utf-8') as f:
            f.write(f"\nLPARD = .TRUE.\nNBMOD = -2\nEINT = {eb[0]:.6f} {eb[1]:.6f}\n")

        slurm_script = tp / "vasp_slurm.sh"
        if slurm_script.exists():
            print(f"  🚀 正在派发任务 [{sub_name}] -> sbatch vasp_slurm.sh")
            res = subprocess.run(["sbatch", "vasp_slurm.sh"], cwd=tp, capture_output=True, text=True)
            if res.returncode == 0:
                out = res.stdout.strip()
                m = re.search(r'Submitted\s+batch\s+job\s+(\d+)', out, re.IGNORECASE)
                if m:
                    jid = m.group(1)
                    job_records.append((sub_name, tp, jid))
                    print(f"      [+] 提交成功！Job ID: {jid}")
            else:
                print(f"      [-] 提交失败: {res.stderr.strip()}")

    if not job_records:
        print("[-] 错误: 没有成功提交任何批量 PARCHG 任务。")
        return

    with open(log_file_path, "w", encoding="utf-8") as log:
        log.write(f"=== PARCHG 批量监听初始化 ({time.strftime('%Y-%m-%d %H:%M:%S')}) ===\n")
        for s_name, _, jid in job_records:
            log.write(f"已提交: {s_name:<8s} -> Job ID: {jid}\n")

    print("\n" + "-" * 90)
    print("  🚀 所有任务已全部派发完毕！正在将监听与极速归档任务注入后台守护进程...")
    print(f"  📄 实时守护日志文件保存在: ./{log_file_path.name}")
    print("-" * 90)

    try:
        pid = os.fork()
        if pid > 0:
            print(f"[√] 后台守护进程注入成功 (Daemon PID: {pid})！正在退出前台主程序。\n")
            return
    except OSError as e:
        _daemon_parchg_listener(master_dir, target_names, job_records, log_file_path, "PARCHG_all_orbitals.tar.gz")
        return

    os.setsid()
    try:
        pid2 = os.fork()
        if pid2 > 0:
            sys.exit(0)
    except OSError:
        pass

    sys.stdout.flush()
    sys.stderr.flush()
    with open(os.devnull, 'r') as devnull_r, open(log_file_path, 'a') as devnull_w:
        os.dup2(devnull_r.fileno(), sys.stdin.fileno())
        os.dup2(devnull_w.fileno(), sys.stdout.fileno())
        os.dup2(devnull_w.fileno(), sys.stderr.fileno())

    _daemon_parchg_listener(master_dir, target_names, job_records, log_file_path, "PARCHG_all_orbitals.tar.gz")
    sys.exit(0)

def run_single_parchg_workflow(args):
    """构建单个指定轨道的 PARCHG 静态计算环境并提交 sbatch (完全保持原版)"""
    spin_t = args[0].lower()
    band_t = args[1].lower()
    target_dir = args[2] if len(args) > 2 else f"parchg_{spin_t}_{band_t}"

    ex_data = parse_parchg_bands(spin_t, band_t)
    if not ex_data:
        print(f"[-] 错误：无法解析轨道 ({spin_t}, {band_t}) 的能带区间。请确认当前目录下存在有效的 EIGENVAL！")
        sys.exit(1)

    tp = Path(target_dir)
    tp.mkdir(exist_ok=True)

    for f in ["KPOINTS", "WAVECAR", "CHGCAR", "INCAR", "vasp_slurm.sh", "POTCAR"]:
        if Path(f).exists() and Path(f).stat().st_size > 0:
            shutil.copy2(f, tp / f)

    if Path("CONTCAR").exists() and Path("CONTCAR").stat().st_size > 0:
        shutil.copy2("CONTCAR", tp / "POSCAR")
    elif Path("POSCAR").exists() and Path("POSCAR").stat().st_size > 0:
        shutil.copy2("POSCAR", tp / "POSCAR")

    grid = get_fft_grid_from_outcar(".")
    inherited_algo = get_inherited_algo()
    targets = {
        "LWAVE": ".FALSE.",
        "LCHARG": ".FALSE.",
        "ALGO": inherited_algo,
        "ICHARG": "10"
    }
    if grid:
        targets.update(grid)

    smart_modify_incar(tp / "INCAR", targets, ["NSW", "ISIF", "IBRION", "EDIFFG"])

    eb = ex_data['bounds']
    with open(tp / "INCAR", 'a', encoding='utf-8') as f:
        f.write(f"\nLPARD = .TRUE.\nNBMOD = -2\nEINT = {eb[0]:.6f} {eb[1]:.6f}\n")

    print(f"[√] PARCHG ({spin_t}, {band_t}) 静态计算环境配置就绪（继承 ALGO = {inherited_algo}，区间 EINT = [{eb[0]:.4f}, {eb[1]:.4f}]）。")

    slurm_script = tp / "vasp_slurm.sh"
    if slurm_script.exists():
        print(f"  🚀 正在向 Slurm 调度器自动派发作业: cd ./{target_dir} && sbatch vasp_slurm.sh ...")
        submit_res = subprocess.run(["sbatch", "vasp_slurm.sh"], cwd=tp, capture_output=True, text=True)
        if submit_res.returncode == 0:
            print(f"  [√] 提交成功！调度器反馈: {submit_res.stdout.strip()}")
        else:
            print(f"  [-] 自动提交失败，请进入目录手动检查: {submit_res.stderr.strip()}")
    else:
        print("  [-] 提示: 未检测到 vasp_slurm.sh 脚本，跳过自动提交。")

def run_parchg_workflow(args):
    """PARCHG 总调度接口：自动识别 batch 模式或单轨道模式"""
    if len(args) > 0 and args[0].lower() == 'batch':
        run_batch_parchg_workflow()
    elif len(args) < 2:
        print("[-] VASPFLOW 错误: PARCHG 参数不完整！")
        print("    单轨示例: python vaspflow.py parchg t vbm [输出文件夹名]")
        print("    批量示例: python vaspflow.py parchg batch")
        sys.exit(1)
    else:
        run_single_parchg_workflow(args)