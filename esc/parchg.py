# -*- coding: utf-8 -*-
import os
import sys
import re
import time
import shutil
import subprocess
from pathlib import Path
from core import get_fft_grid_from_outcar, smart_modify_incar, get_inherited_algo
from ui import TaskSubmitter, job_is_running
from errors import VaspflowError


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
    """解析 EIGENVAL 文件，计算并提取单轨道（VBM/CBM）的积分能量上下界"""
    is_spin, up_bands, dn_bands = _parse_eigenval_structure()
    if not up_bands:
        return None

    ab = [{'e': b['e'], 'o': b['occ'], 's': 'u'} for b in up_bands]
    if is_spin:
        ab.extend({'e': b['e'], 'o': b['occ'], 's': 'd'} for b in dn_bands)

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
    # 用身份定位而不是 list.index()：ab 里是普通 dict，index() 走的是值相等，
    # 遇到简并能级（同能量同占据）会定位到更早的那条带，EINT 窗口随之偏移。
    te, idx = t['e'], next(i for i, b in enumerate(ab) if b is t)
    le = ab[idx - 1]['e'] if idx > 0 else te - 0.1
    ue = ab[idx + 1]['e'] if idx < len(ab) - 1 else te + 0.1
    return {'bounds': ((te + le) / 2, (te + ue) / 2)}

def _parse_eigenval_structure():
    """解析 EIGENVAL，返回 (is_spin, up_bands, dn_bands)。

    刻意不依赖表头的绝对行号与列序：不同 VASP 版本 / 自旋设置下，EIGENVAL
    表头的行数与各列含义并不统一（旧实现把 ISPIN 当成了能带数、还写死了
    起始行号），因此这里改为定位第一个 k 点的能带区块来解析：
      k 点行 : 4 个浮点数 (kx, ky, kz, weight)
      能带行 : 升序整数序号 + 能量 + 占据数
               非自旋  3 列 : idx  E  occ
               自旋极化 5 列 : idx  E_up  E_dn  occ_up  occ_dn
    """
    if not Path("EIGENVAL").exists():
        return False, [], []

    with open("EIGENVAL", 'r', encoding='utf-8', errors='ignore') as f:
        lines = [l.strip() for l in f if l.strip()]

    def _is_float(tok):
        try:
            float(tok)
            return True
        except ValueError:
            return False

    # 1. 定位第一个能带区块：k 点行之后紧跟着序号为 1 的能带行
    start_line = None
    for i in range(len(lines) - 1):
        k_parts = lines[i].split()
        first_band = lines[i + 1].split()
        if (len(k_parts) == 4 and all(_is_float(p) for p in k_parts)
                and len(first_band) in (3, 5)
                and first_band[0] == '1'
                and _is_float(first_band[1])):
            start_line = i + 1
            break

    if start_line is None:
        return False, [], []

    # 2. 逐个 k 点解析所有能带区块（不能只取第一个 k 点：
    #    间接带隙体系的 VBM/CBM 往往不在同一个 k 点）
    up_bands = []
    dn_bands = []
    is_spin = False
    def _consume_block(pos):
        nonlocal is_spin
        expected_idx = 1
        while pos < len(lines):
            parts = lines[pos].split()
            if len(parts) not in (3, 5):
                break
            if not parts[0].isdigit() or int(parts[0]) != expected_idx:
                break
            if not _is_float(parts[1]):
                break
            if len(parts) == 5:
                is_spin = True
                up_bands.append({'idx': expected_idx, 'e': float(parts[1]), 'occ': float(parts[3]), 's': 'u'})
                dn_bands.append({'idx': expected_idx, 'e': float(parts[2]), 'occ': float(parts[4]), 's': 'd'})
            else:
                up_bands.append({'idx': expected_idx, 'e': float(parts[1]), 'occ': float(parts[2]), 's': 'u'})
            expected_idx += 1
            pos += 1
        return pos

    # 先消费第一个 k 点区块，再继续查找后续 k 点
    i = _consume_block(start_line)
    while i < len(lines):
        if i + 1 < len(lines):
            k_parts = lines[i].split()
            first_band = lines[i + 1].split()
            if (len(k_parts) == 4 and all(_is_float(p) for p in k_parts)
                    and len(first_band) in (3, 5)
                    and first_band[0] == '1' and _is_float(first_band[1])):
                i = _consume_block(i + 1)
                continue
        i += 1
    if not up_bands:
        return False, [], []

    return is_spin, up_bands, dn_bands

def scan_forbidden_bands_joint(e_min, e_max, sigma_threshold=0.05, use_sigma=True):
    """
    严谨物理判据：在给定能量窗内搜索真禁带。
    根据高斯展宽半高宽关系，相邻能级间隔必须 >= 2*SIGMA，两端展宽翼完全退离后，中间才形成真正的物理真禁带。
    每个禁带输出 4 个电子态（上下禁带边缘 x 上下自旋）。
    """
    is_spin, up_bands, dn_bands = _parse_eigenval_structure()
    if not up_bands:
        print("[-] 错误: 未检测到 EIGENVAL 本征值文件！")
        return []

    # 严谨物理带隙阈值：两倍 SIGMA 展宽
    threshold = (2.0 * sigma_threshold) if use_sigma else 1e-4

    def get_channel_intervals(band_list):
        """提取单个通道所有相邻能级间距大于阈值的开区间 [low_e, high_e]"""
        intervals = []
        for i in range(len(band_list) - 1):
            b_l = band_list[i]
            b_h = band_list[i + 1]
            gap_size = b_h['e'] - b_l['e']
            if gap_size > threshold:
                intervals.append({
                    'low': b_l['e'],
                    'high': b_h['e'],
                    'b_low': b_l,
                    'b_high': b_h,
                    'size': gap_size
                })
        return intervals

    up_intervals = get_channel_intervals(up_bands)
    dn_intervals = get_channel_intervals(dn_bands) if is_spin else up_intervals

    # 计算自旋向上与自旋向下禁带区间的“严格重叠交集” (Joint Gap)
    joint_gaps = []
    for u in up_intervals:
        for d in dn_intervals:
            inter_low = max(u['low'], d['low'])
            inter_high = min(u['high'], d['high'])
            inter_size = inter_high - inter_low

            # 两个通道在该区间内均无态，且交集宽度依然大于阈值，且与用户设定能量窗存在重合
            if inter_size > threshold:
                if not (inter_high < e_min or inter_low > e_max):
                    # 严密交叉核验：确保在求交集窗口内，没有另一自旋通道的能带跨越穿透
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
                            'u_low': u['b_low'],
                            'u_high': u['b_high'],
                            'd_low': d['b_low'],
                            'd_high': d['b_high'],
                            'type': 'Common_Real_Gap'
                        })

    # 半金属容错策略：如果双自旋未发现共同真禁带，但在能窗内存在单通道显著能隙 (如 Spin-Down 存在大能隙)
    if not joint_gaps and is_spin:
        print("  💡 [半金属/单通道能隙侦测] 未检测到全自旋共同真空禁带，正在提取单通道独立能隙...")
        for d in dn_intervals:
            if d['size'] >= 1.0 and not (d['high'] < e_min or d['low'] > e_max):
                u_l = min(up_bands, key=lambda x: abs(x['e'] - d['low']))
                u_h = min(up_bands, key=lambda x: abs(x['e'] - d['high']))
                joint_gaps.append({
                    'gap_low': d['low'],
                    'gap_high': d['high'],
                    'gap_size': d['size'],
                    'center': (d['low'] + d['high']) / 2.0,
                    'u_low': u_l,
                    'u_high': u_h,
                    'd_low': d['b_low'],
                    'd_high': d['b_high'],
                    'type': 'Half_Metal (Spin-Down Gap)'
                })

    # 按中心能量排序
    joint_gaps.sort(key=lambda x: x['center'])

    def calc_bounds(b_target, all_bands):
        """计算单个特定物理能态的积分能窗 EINT [min, max]"""
        t_idx = b_target['idx'] - 1
        te = b_target['e']
        le = all_bands[t_idx - 1]['e'] if t_idx > 0 else te - 0.1
        ue = all_bands[t_idx + 1]['e'] if t_idx < len(all_bands) - 1 else te + 0.1
        return ((te + le) / 2.0, (te + ue) / 2.0)

    final_results = []
    for g_id, g in enumerate(joint_gaps, 1):
        gap_info = {
            'id': g_id,
            'gap_low': g['gap_low'],
            'gap_high': g['gap_high'],
            'gap_size': g['gap_size'],
            'center': g['center'],
            'type': g.get('type', 'Common_Real_Gap'),
            'states': []
        }

        # 1. 禁带下界 - 自旋向上 (Lower Edge, Spin-Up)
        gap_info['states'].append({
            'name': f"gap{g_id}_lower_spin-up",
            'spin': 'u', 'pos': 'lower',
            'band': g['u_low']['idx'],
            'e': g['u_low']['e'],
            'bounds': calc_bounds(g['u_low'], up_bands)
        })

        # 2. 禁带下界 - 自旋向下 (Lower Edge, Spin-Dn)
        #    仅自旋极化体系才有独立的向下通道；非自旋时 dn 与 up 是同一套能带，
        #    再追加会退化成重复状态，并让下游的 'd' 查找落空（StopIteration）。
        if is_spin:
            gap_info['states'].append({
                'name': f"gap{g_id}_lower_spin-dn",
                'spin': 'd', 'pos': 'lower',
                'band': g['d_low']['idx'],
                'e': g['d_low']['e'],
                'bounds': calc_bounds(g['d_low'], dn_bands)
            })

        # 3. 禁带上界 - 自旋向上 (Upper Edge, Spin-Up)
        gap_info['states'].append({
            'name': f"gap{g_id}_upper_spin-up",
            'spin': 'u', 'pos': 'upper',
            'band': g['u_high']['idx'],
            'e': g['u_high']['e'],
            'bounds': calc_bounds(g['u_high'], up_bands)
        })

        # 4. 禁带上界 - 自旋向下 (Upper Edge, Spin-Dn) —— 同上，仅自旋极化体系
        if is_spin:
            gap_info['states'].append({
                'name': f"gap{g_id}_upper_spin-dn",
                'spin': 'd', 'pos': 'upper',
                'band': g['d_high']['idx'],
                'e': g['d_high']['e'],
                'bounds': calc_bounds(g['d_high'], dn_bands)
            })

        final_results.append(gap_info)

    return final_results

def safe_fast_pack_parchg(master_dir, collected_files, tar_name="PARCHG_all_orbitals.tar.gz", log=None):
    """多核并行 (pigz) 或标准 tar 归档所有生成的 PARCHG 数据文件"""
    tar_path = master_dir / tar_name
    filenames = [cf.name for cf in collected_files]
    total_size_mb = sum(cf.stat().st_size for cf in collected_files) / (1024 * 1024)
    msg = f"[*] 待归档数据总体积: {total_size_mb:.2f} MB\n"
    if log:
        log.write(msg)
        log.flush()
    else:
        print(f"  {msg.strip()}")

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
                if job_is_running(jid):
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

def run_fband_workflow(args):
    """🚀 VASPFLOW F-BAND: 指定能量窗搜索双自旋共同禁带边，并批量派发 4 通道电子密度提取"""
    target_dir = args[0] if len(args) > 0 else 'forbidden_band'
    print("\n" + "=" * 90)
    print(f" 🧭 VASPFLOW MODE: F-BAND 全自旋禁带边扫描与电子态密度流水线 -> [ ./{target_dir}/ ]")
    print("=" * 90)

    base_dir = Path(".")
    master_dir = base_dir / target_dir
    master_dir.mkdir(exist_ok=True)
    log_file_path = base_dir / "fband_daemon.log"

    # 1. 展宽设置交互
    incar_sigma = get_sigma_from_incar("INCAR")
    print(f"\n[1/3] 连续性能级展宽判据 (Smearing) 配置:")
    print(f"      自洽 INCAR 侦测到 SIGMA = {incar_sigma:.4f} eV")
    print(f"      💡 [物理真带隙判据]: 根据高斯展宽半高宽原理，两能级间距需满足 ΔE ≥ 2*SIGMA ({2.0*incar_sigma:.4f} eV) 才能认定为真带隙。")
    use_sig_in = input(f"  [?] 是否采用 SIGMA 作为两能级连续性判据? (两通道间隔均需 ≥ 2*SIGMA) [Y/n]: ").strip().lower()
    use_sigma = use_sig_in not in ['n', 'no']

    if use_sigma:
        sig_val_in = input(f"  [?] 请输入判定阈值 SIGMA (eV) [默认: {incar_sigma}]: ").strip()
        sigma_val = float(sig_val_in) if sig_val_in else incar_sigma
    else:
        sigma_val = 1e-4
        print("  [*] 已关闭 SIGMA 展宽判定，将仅以极微小能隙区分绝对能级断开。")

    min_gap_rule = 2.0 * sigma_val if use_sigma else 1e-4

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

    # 3. 扫描共同真禁带
    print(f"\n[*] 正在严格扫描双自旋通道在区间 [{e_min:.3f}, {e_max:.3f}] eV 内的共同真禁带 (ΔE ≥ {min_gap_rule:.4f} eV)...")
    gaps = scan_forbidden_bands_joint(e_min, e_max, sigma_threshold=sigma_val, use_sigma=use_sigma)

    if not gaps:
        print(f"[-] 提示: 在区间 [{e_min}, {e_max}] eV 内未发现满足判据 (ΔE ≥ {min_gap_rule:.4f} eV) 的真禁带。")
        return

    # 输出清单表并核验对齐状态
    info_file = master_dir / "FORBIDDEN_BANDS_INFO.txt"
    all_target_states = []
    with open(info_file, 'w', encoding='utf-8') as f_info:
        f_info.write(f"=== 能量区间 [{e_min}, {e_max}] eV 双自旋共同禁带及四通道边缘态解析表 ===\n")
        f_info.write(f"判定展宽 SIGMA: {sigma_val} eV | 判定断开阈值 (2*SIGMA): {min_gap_rule:.4f} eV | 启用 SIGMA 判据: {use_sigma}\n\n")

        for g in gaps:
            type_tag = "⭐ [全自旋共同真禁带]" if g.get('type') == 'Common_Real_Gap' else f"⚡ [{g.get('type')}]"
            f_info.write(f"【禁带 #{g['id']}】 共同禁带范围: [{g['gap_low']:.4f}, {g['gap_high']:.4f}] eV | 带隙宽度: {g['gap_size']:.4f} eV {type_tag}\n")
            print(f"\n  🎯 识别到【禁带 #{g['id']}】: {type_tag}")
            print(f"      共同能量带隙区间 : [{g['gap_low']:.4f}, {g['gap_high']:.4f}] eV (带隙宽度: {g['gap_size']:.4f} eV)")

            # 判断上下自旋在边缘是否对齐（非自旋体系没有向下通道，不做对齐核验）
            s_u_low = next((s for s in g['states'] if s['pos'] == 'lower' and s['spin'] == 'u'), None)
            s_d_low = next((s for s in g['states'] if s['pos'] == 'lower' and s['spin'] == 'd'), None)
            s_u_high = next((s for s in g['states'] if s['pos'] == 'upper' and s['spin'] == 'u'), None)
            s_d_high = next((s for s in g['states'] if s['pos'] == 'upper' and s['spin'] == 'd'), None)

            if s_u_low and s_d_low and s_u_high and s_d_high:
                lower_aligned = abs(s_u_low['e'] - s_d_low['e']) <= min_gap_rule
                upper_aligned = abs(s_u_high['e'] - s_d_high['e']) <= min_gap_rule

                print(f"      禁带下界自旋对齐 : {'[√] 已对齐 (ΔE ≤ 2*SIGMA)' if lower_aligned else '[-] 未对齐 (自旋分裂明显)'}")
                print(f"      禁带上界自旋对齐 : {'[√] 已对齐 (ΔE ≤ 2*SIGMA)' if upper_aligned else '[-] 未对齐 (自旋分裂明显)'}")
            else:
                print(f"      非自旋极化体系 : 无向下自旋通道，跳过自旋对齐核验")

            for s in g['states']:
                bnd = s['bounds']
                f_info.write(f"  • {s['name']:<26s} | 能带 #{s['band']:3d} | 能级: {s['e']:8.4f} eV | 积分能窗: [{bnd[0]:.4f}, {bnd[1]:.4f}]\n")
                print(f"      -> {s['name']:<26s} | Band #{s['band']:3d} | E={s['e']:7.4f} eV | EINT=[{bnd[0]:.4f}, {bnd[1]:.4f}]")
                all_target_states.append(s)
            f_info.write("-" * 85 + "\n")

    print(f"\n  [+] 禁带边缘能级详细对齐清单已导出至: {info_file.resolve()}")

    # 4. 批量生成子目录并派发 Slurm 作业 (统一收归至 TaskSubmitter)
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
            shutil.copy2(base_dir / "CONTCAR", tp / "POSCAR")
        elif (base_dir / "POSCAR").exists() and (base_dir / "POSCAR").stat().st_size > 0:
            shutil.copy2(base_dir / "POSCAR", tp / "POSCAR")

        grid = get_fft_grid_from_outcar(".")
        inherited_algo = get_inherited_algo()
        incar_targets = {"LWAVE": ".FALSE.", "LCHARG": ".FALSE.", "ALGO": inherited_algo, "ICHARG": "10"}
        if grid:
            incar_targets.update(grid)

        smart_modify_incar(tp / "INCAR", incar_targets, ["NSW", "ISIF", "IBRION", "EDIFFG"])

        eb = s['bounds']
        with open(tp / "INCAR", 'a', encoding='utf-8') as f:
            f.write(f"\nLPARD = .TRUE.\nNBMOD = -2\nEINT = {eb[0]:.6f} {eb[1]:.6f}\n")

        # 统一使用 TaskSubmitter 提交任务
        jid = TaskSubmitter.submit_job(tp, "vasp_slurm.sh", desc=sub_name)
        if jid:
            job_records.append((sub_name, tp, jid))

    if not job_records:
        if not TaskSubmitter.SUBMIT_ENABLED:
            print("[~] [--no-submit] 环境已生成，未提交任何 PARCHG 任务。")
            return 0
        print("[-] 错误: 未能成功提交任何计算任务。")
        return 1

    with open(log_file_path, "w", encoding="utf-8") as log:
        log.write(f"=== F-BAND 全自旋禁带监听初始化 ({time.strftime('%Y-%m-%d %H:%M:%S')}) ===\n")
        for s_name, _, jid in job_records:
            log.write(f"已提交: {s_name:<26s} -> Job ID: {jid}\n")

    print("\n" + "-" * 90)
    print("  🚀 所有四通道态密度任务已全量派发！正在注入后台守护监听进程...")
    print(f"  📄 实时运行日志: ./{log_file_path.name}")
    print(f"  📦 计算全部结束时将自动打包为: {target_dir}/PARCHG_forbidden_bands.tar.gz")
    print("-" * 90)

    # 统一使用 TaskSubmitter 注入守护
    TaskSubmitter.daemonize(
        _daemon_parchg_listener,
        master_dir,
        target_names,
        job_records,
        log_file=log_file_path,
        archive_name="PARCHG_forbidden_bands.tar.gz"
    )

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

        ex_data = parse_parchg_bands(spin_t, band_t)
        if not ex_data:
            print(f"[-] 警告: 无法解析轨道 {sub_name} 的能量区间，跳过该项。")
            continue

        # 解析成功后才登记并建目录：避免跳过项留下空目录、
        # 并让守护进程去收集一个从未提交过的任务
        target_names.append(sub_name)
        tp = master_dir / sub_name
        tp.mkdir(exist_ok=True)

        for f in ["KPOINTS", "WAVECAR", "CHGCAR", "INCAR", "vasp_slurm.sh", "POTCAR"]:
            if (base_dir / f).exists() and (base_dir / f).stat().st_size > 0:
                shutil.copy2(base_dir / f, tp / f)

        if (base_dir / "CONTCAR").exists() and (base_dir / "CONTCAR").stat().st_size > 0:
            shutil.copy2(base_dir / "CONTCAR", tp / "POSCAR")
        elif (base_dir / "POSCAR").exists() and (base_dir / "POSCAR").stat().st_size > 0:
            shutil.copy2(base_dir / "POSCAR", tp / "POSCAR")

        grid = get_fft_grid_from_outcar(".")
        inherited_algo = get_inherited_algo()
        incar_targets = {"LWAVE": ".FALSE.", "LCHARG": ".FALSE.", "ALGO": inherited_algo, "ICHARG": "10"}
        if grid:
            incar_targets.update(grid)

        smart_modify_incar(tp / "INCAR", incar_targets, ["NSW", "ISIF", "IBRION", "EDIFFG"])
        eb = ex_data['bounds']
        with open(tp / "INCAR", 'a', encoding='utf-8') as f:
            f.write(f"\nLPARD = .TRUE.\nNBMOD = -2\nEINT = {eb[0]:.6f} {eb[1]:.6f}\n")

        # 统一使用 TaskSubmitter 提交任务
        jid = TaskSubmitter.submit_job(tp, "vasp_slurm.sh", desc=sub_name)
        if jid:
            job_records.append((sub_name, tp, jid))

    if not job_records:
        if not TaskSubmitter.SUBMIT_ENABLED:
            print("[~] [--no-submit] 环境已生成，未提交任何批量 PARCHG 任务。")
            return 0
        print("[-] 错误: 没有成功提交任何批量 PARCHG 任务。")
        return 1

    with open(log_file_path, "w", encoding="utf-8") as log:
        log.write(f"=== PARCHG 批量监听初始化 ({time.strftime('%Y-%m-%d %H:%M:%S')}) ===\n")
        for s_name, _, jid in job_records:
            log.write(f"已提交: {s_name:<8s} -> Job ID: {jid}\n")

    print("\n" + "-" * 90)
    print("  🚀 所有任务已全部派发完毕！正在将监听与极速归档任务注入后台守护进程...")
    print(f"  📄 实时守护日志文件保存在: ./{log_file_path.name}")
    print("-" * 90)

    # 统一使用 TaskSubmitter 注入守护
    TaskSubmitter.daemonize(
        _daemon_parchg_listener,
        master_dir,
        target_names,
        job_records,
        log_file=log_file_path,
        archive_name="PARCHG_all_orbitals.tar.gz"
    )

def run_single_parchg_workflow(args):
    """构建单个指定轨道的 PARCHG 静态计算环境并提交 sbatch (完全保持原版)"""
    spin_t = args[0].lower()
    band_t = args[1].lower()
    target_dir = args[2] if len(args) > 2 else f"parchg_{spin_t}_{band_t}"

    ex_data = parse_parchg_bands(spin_t, band_t)
    if not ex_data:
        raise VaspflowError(f"错误：无法解析轨道 ({spin_t}, {band_t}) 的能带区间。请确认当前目录下存在有效的 EIGENVAL！")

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

    # 统一使用 TaskSubmitter 提交任务
    TaskSubmitter.submit_job(tp, "vasp_slurm.sh", desc=f"PARCHG {spin_t} {band_t}")

def run_parchg_workflow(args):
    """PARCHG 总调度接口：自动识别 batch 模式或单轨道模式"""
    if len(args) > 0 and args[0].lower() == 'batch':
        run_batch_parchg_workflow()
    elif len(args) < 2:
        print("[-] VASPFLOW 错误: PARCHG 参数不完整！")
        print("    单轨示例: python vaspflow.py parchg t vbm [输出文件夹名]")
        print("    批量示例: python vaspflow.py parchg batch")
        raise VaspflowError()
    else:
        run_single_parchg_workflow(args)
