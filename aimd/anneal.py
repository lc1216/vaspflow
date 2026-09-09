# -*- coding: utf-8 -*-
import os
import sys
import re
import time
import shutil
import subprocess
from pathlib import Path

from core import smart_modify_incar, parse_poscar, setup_magmom_and_u, TM_DATA


def parse_job_id(text):
    m = re.search(r'Submitted\s+batch\s+job\s+(\d+)', text, re.IGNORECASE)
    return m.group(1) if m else None


def wait_slurm_jobs(job_records, log, interval=20):
    """监听 Slurm 队列"""
    remaining = list(job_records)
    while remaining:
        time.sleep(interval)
        active = []
        for jid, folder, name in remaining:
            sq = subprocess.run(["squeue", "-j", str(jid)], capture_output=True, text=True)
            if str(jid) in sq.stdout:
                active.append((jid, folder, name))
            else:
                log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [√] {name} (Job {jid}) 已执行完毕！\n")
                log.flush()
        remaining = active


def setup_aimd_incar(src_incar, dest_incar, poscar_path, tebeg, teend, nsw, potim, mdalgo=2, nblock=1):
    """完全继承 src_incar，仅覆盖和注入 AIMD 动力学参数"""
    if src_incar.exists():
        shutil.copy2(src_incar, dest_incar)
    else:
        dest_incar.touch()

    overrides = {
        'IBRION': 0,
        'MDALGO': mdalgo,
        'ISIF': 2,
        'ISYM': 0,
        'NSW': int(nsw),
        'POTIM': float(potim),
        'TEBEG': float(tebeg),
        'TEEND': float(teend),
        'NWRITE': 0,
        'NBLOCK': int(nblock),
        'LCHARG': ".FALSE.",
        'LWAVE': ".FALSE.",
        'KBLOCK': 1
    }

    if mdalgo == 1:
        overrides['ANDERSEN_PROB'] = 0.5
    elif mdalgo == 2:
        overrides['SMASS'] = 0

    to_disable = ['EDIFFG', 'SPRING', 'IMAGES', 'LCLIMB', 'ICHAIN', 'IOPT']

    parent_has_spin = False
    shared_u_dict = {el: data['u_default'] for el, data in TM_DATA.items()}
    try:
        with open(dest_incar, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                line_clean = line.split('#')[0].split('!')[0].strip()
                if '=' in line_clean:
                    k, v = map(str.strip, line_clean.split('=', 1))
                    if k.upper() == 'ISPIN' and v == '2':
                        parent_has_spin = True
    except Exception:
        pass

    if poscar_path.exists() and parent_has_spin:
        p_elements, p_counts, p_has_tm, _, p_only_metals = parse_poscar(poscar_path)
        if not p_only_metals:
            mag_str, ldaul, ldauu, ldauj = setup_magmom_and_u(p_elements, p_counts, p_has_tm, context_name="AIMD-Anneal", u_dict=shared_u_dict)
            overrides['MAGMOM'] = mag_str
            if p_has_tm:
                overrides.update({'LDAU': ".TRUE.", 'LDAUTYPE': 2, 'LDAUL': ldaul, 'LDAUU': ldauu, 'LDAUJ': ldauj})

    smart_modify_incar(dest_incar, overrides, to_disable=to_disable)


def concatenate_xdatcar(xdatcar_heat, xdatcar_cool, output_xdatcar):
    """拼接升温与降温的 XDATCAR，消除重复文件头"""
    if not xdatcar_heat.exists() or not xdatcar_cool.exists():
        return False

    with open(xdatcar_heat, 'r', encoding='utf-8', errors='ignore') as fh, \
         open(xdatcar_cool, 'r', encoding='utf-8', errors='ignore') as fc, \
         open(output_xdatcar, 'w', encoding='utf-8') as fout:

        for line in fh:
            fout.write(line)

        lines_cool = fc.readlines()
        skip_header = True
        for line in lines_cool:
            if skip_header:
                if "Direct configuration=" in line:
                    skip_header = False
                    fout.write(line)
            else:
                fout.write(line)
    return True


def extract_thermo_data(oszicar_heat, oszicar_cool, potim_heat, potim_cool, output_file):
    """从 OSZICAR 流式提取温度与能量数据"""
    records = []
    current_time_ps = 0.0

    pattern = re.compile(r'^\s*(\d+)\s+T=\s*([\d\.]+)\s+E=\s*([-\d\.E\+]+).*?E0=\s*([-\d\.E\+]+)(?:.*?EK=\s*([-\d\.E\+]+))?')

    for oszicar, potim, stage_name in [(oszicar_heat, potim_heat, "Heat"), (oszicar_cool, potim_cool, "Cool")]:
        if not oszicar.exists():
            continue
        dt_ps = potim / 1000.0
        with open(oszicar, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                m = pattern.search(line)
                if m:
                    step = int(m.group(1))
                    temp = float(m.group(2))
                    toten = float(m.group(3))
                    e0 = float(m.group(4))
                    ekin = float(m.group(5)) if m.group(5) else 0.0
                    current_time_ps += dt_ps
                    records.append((stage_name, step, current_time_ps, temp, toten, ekin))

    if not records:
        return False

    with open(output_file, 'w', encoding='utf-8') as f:
        header = f"{'# Stage':^8} | {'Step':^8} | {'Time (ps)':^12} | {'Temp (K)':^10} | {'TOTEN (eV)':^16} | {'Ekin (eV)':^14}\n"
        f.write(header)
        f.write("#" + "-" * 75 + "\n")
        for stage, step, t_ps, temp, toten, ekin in records:
            f.write(f"{stage:^8} | {step:^8d} | {t_ps:^12.4f} | {temp:^10.2f} | {toten:^16.6f} | {ekin:^14.6f}\n")
    return True


def _daemon_aimd_anneal_loop(anneal_dir, heat_jid, cool_params, log_file):
    """后台退火淬火守护进程体"""
    with open(log_file, "a", encoding="utf-8") as log:
        log.write(f"\n{'=' * 80}\n")
        log.write(f"⏱️  [VASPFLOW 退火守护进程已激活] PID: {os.getpid()}\n")
        log.write(f"    工作根目录: {anneal_dir.resolve()}\n")
        log.write(f"    阶段 1: 正在监听升温熔融阶段 (Job ID: {heat_jid}) ...\n")
        log.write(f"{'=' * 80}\n")
        log.flush()

        heat_dir = anneal_dir / "heat"
        cool_dir = anneal_dir / "cool"

        wait_slurm_jobs([(heat_jid, heat_dir, "AIMD 升温阶段")], log, interval=30)

        heat_contcar = heat_dir / "CONTCAR"
        if not heat_contcar.exists() or heat_contcar.stat().st_size == 0:
            log.write("[-] [熔断错误] heat/CONTCAR 缺失或为空，升温阶段异常终止！守护程序退出。\n")
            log.flush()
            sys.exit(1)

        log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [√] 升温阶段顺利完工，提取到有效 CONTCAR 资产！\n")
        log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 阶段 2: 部署降温退火环境并派发任务...\n")
        log.flush()

        cool_dir.mkdir(exist_ok=True)
        shutil.copy2(heat_contcar, cool_dir / "POSCAR")

        for f in ["POTCAR", "KPOINTS", "vasp_slurm.sh"]:
            if (heat_dir / f).exists():
                shutil.copy2(heat_dir / f, cool_dir / f)

        t_heat = cool_params['t_heat']
        t_cool = cool_params['t_cool']
        nsw_cool = cool_params['nsw_cool']
        potim_cool = cool_params['potim_cool']
        mdalgo_val = cool_params['mdalgo_val']
        nblock_val = cool_params['nblock_val']

        setup_aimd_incar(
            src_incar=heat_dir / "INCAR",
            dest_incar=cool_dir / "INCAR",
            poscar_path=cool_dir / "POSCAR",
            tebeg=t_heat,
            teend=t_cool,
            nsw=nsw_cool,
            potim=potim_cool,
            mdalgo=mdalgo_val,
            nblock=nblock_val
        )

        res = subprocess.run(["sbatch", "vasp_slurm.sh"], cwd=cool_dir, capture_output=True, text=True)
        cool_jid = parse_job_id(res.stdout)
        if not cool_jid:
            log.write(f"[-] 降温任务提交失败: {res.stderr}\n")
            log.flush()
            sys.exit(1)

        log.write(f"    [+] 降温作业派发成功: Job ID {cool_jid}，进入静默轮询...\n")
        log.flush()

        wait_slurm_jobs([(cool_jid, cool_dir, "AIMD 降温退火阶段")], log, interval=30)
        log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [√] 降温退火阶段全部计算完毕！\n")
        log.flush()

        log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 阶段 3: 执行轨迹拼接与热力学数据熔炼...\n")
        
        xdatcar_anneal = anneal_dir / "XDATCAR_anneal"
        if concatenate_xdatcar(heat_dir / "XDATCAR", cool_dir / "XDATCAR", xdatcar_anneal):
            log.write(f"    [+] 全程连续轨迹已导出至: {xdatcar_anneal.resolve()}\n")
        else:
            log.write("    [-] 警告: 未能成功拼接 XDATCAR。\n")

        thermo_file = anneal_dir / "AIMD_THERMO.dat"
        potim_heat = cool_params['potim_heat']
        if extract_thermo_data(heat_dir / "OSZICAR", cool_dir / "OSZICAR", potim_heat, potim_cool, thermo_file):
            log.write(f"    [+] 全程温度与能量演化大表已导出至: {thermo_file.resolve()}\n")
        else:
            log.write("    [-] 警告: 未能成功提取热力学数据。\n")

        log.write(f"\n{'=' * 80}\n")
        log.write("🎉 [VASPFLOW] 退火淬火全套流程圆满完成！守护进程正常退出。\n")
        log.write(f"{'=' * 80}\n")
        log.flush()


def run_anneal_workflow(args=None):
    """VASPFLOW 升温熔融-降温退火全自动流水线"""
    root_dir = Path(".").resolve()
    target_name = args[0] if (args and len(args) > 0) else "anneal"
    anneal_dir = root_dir / target_name
    anneal_dir.mkdir(exist_ok=True)
    log_file = anneal_dir / "anneal_daemon.log"

    print("\n" + "=" * 90)
    print(f" 🧭 VASPFLOW 升温熔融-退火淬火自动化流水线 ➡️ [ 工作域: ./{target_name}/ ]")
    print("=" * 90)

    src_poscar = root_dir / "CONTCAR" if (root_dir / "CONTCAR").exists() and (root_dir / "CONTCAR").stat().st_size > 0 else root_dir / "POSCAR"
    if not src_poscar.exists() or src_poscar.stat().st_size == 0:
        print("[-] 错误: 当前目录下缺失有效的 POSCAR 或 CONTCAR 引导结构！")
        return

    print(f"  [+] 成功锚定初始构型母版: {src_poscar.name}")

    print("\n" + "-" * 70)
    print(" 🕹️  退火动力学专属参数配置 (其余电子结构标签完全从母版 INCAR 继承)")
    print("-" * 70)
    print("  ⚙️  [阶段一：升温熔融参数 (Heat Stage)]")
    t_start = float(input("  [?] 1. 升温起始温度 T_start (单位 K, 默认 300.0): ").strip() or 300.0)
    t_heat = float(input("  [?] 2. 升温目标最高温度 T_heat (单位 K, 默认 1200.0): ").strip() or 1200.0)
    time_heat_ps = float(input("  [?] 3. 升温及维持总时间 (单位 ps, 默认 10.0): ").strip() or 10.0)
    potim_heat = float(input("  [?] 4. 升温时间步长 POTIM (单位 fs, 默认 1.0): ").strip() or 1.0)
    nsw_heat = int(round(time_heat_ps * 1000.0 / potim_heat))
    print(f"      -> 自动折算升温步数: NSW = {nsw_heat} 步")

    print("\n  ⚙️  [阶段二：降温退火参数 (Cool Stage)]")
    t_cool = float(input("  [?] 1. 降温终点温度 T_cool (单位 K, 默认 300.0): ").strip() or 300.0)
    time_cool_ps = float(input("  [?] 2. 降温及弛豫总时间 (单位 ps, 默认 15.0): ").strip() or 15.0)
    potim_cool = float(input("  [?] 3. 降温时间步长 POTIM (单位 fs, 默认 1.0): ").strip() or 1.0)
    nsw_cool = int(round(time_cool_ps * 1000.0 / potim_cool))
    print(f"      -> 自动折算降温步数: NSW = {nsw_cool} 步")

    print("\n  ⚙️  [公共控温器与轨迹写盘控制]")
    print("   [1] Andersen 控温器 | [2] Nosé-Hoover (推荐) | [3] Langevin 控温器")
    mdalgo_raw = input("  [?] 请选择动力学控温算法 (1/2/3, 默认 2): ").strip()
    mdalgo_val = int(mdalgo_raw) if mdalgo_raw in ['1', '2', '3'] else 2

    nblock_raw = input("  [?] 轨迹写入频率 NBLOCK (回车默认 1, 长跑建议 10): ").strip()
    nblock_val = int(nblock_raw) if nblock_raw.isdigit() else 1
    print("-" * 70)

    heat_dir = anneal_dir / "heat"
    heat_dir.mkdir(exist_ok=True)
    shutil.copy2(src_poscar, heat_dir / "POSCAR")

    for f in ["vasp_slurm.sh"]:
        if (root_dir / f).exists():
            shutil.copy2(root_dir / f, heat_dir / f)

    subprocess.run(['vaspkit'], cwd=heat_dir, input="103\n", text=True, capture_output=True)
    subprocess.run(['vaspkit'], cwd=heat_dir, input="102\n1\n1 1 1\n", text=True, capture_output=True)

    setup_aimd_incar(
        src_incar=root_dir / "INCAR",
        dest_incar=heat_dir / "INCAR",
        poscar_path=heat_dir / "POSCAR",
        tebeg=t_start,
        teend=t_heat,
        nsw=nsw_heat,
        potim=potim_heat,
        mdalgo=mdalgo_val,
        nblock=nblock_val
    )

    slurm_script = heat_dir / "vasp_slurm.sh"
    if not slurm_script.exists():
        print("[-] 错误: 未检测到 vasp_slurm.sh 脚本，无法自动提交任务！")
        return

    print(f"  🚀 正在向集群派发 {target_name}/heat 升温阶段计算...")
    res = subprocess.run(["sbatch", "vasp_slurm.sh"], cwd=heat_dir, capture_output=True, text=True)
    heat_jid = parse_job_id(res.stdout)
    if not heat_jid:
        print(f"[-] 提交失败: {res.stderr}")
        return

    print(f"      [+] 升温任务提交成功: Job ID {heat_jid}")

    cool_params = {
        't_heat': t_heat,
        't_cool': t_cool,
        'nsw_cool': nsw_cool,
        'potim_cool': potim_cool,
        'potim_heat': potim_heat,
        'mdalgo_val': mdalgo_val,
        'nblock_val': nblock_val
    }

    with open(log_file, "w", encoding="utf-8") as log:
        log.write(f"=== 退火淬火自动流水线初始化 ({time.strftime('%Y-%m-%d %H:%M:%S')}) ===\n")
        log.write(f"工作域: {anneal_dir}\n")
        log.write(f"升温任务 Job ID: {heat_jid} (T: {t_start} -> {t_heat} K, NSW: {nsw_heat})\n")
        log.write(f"预置降温参数: T: {t_heat} -> {t_cool} K, NSW: {nsw_cool}, POTIM: {potim_cool} fs\n")

    print("\n" + "-" * 90)
    print(f"  🚀 升温任务已派发！守护进程将自动在 ./{target_name}/ 域内执行：")
    print("      1. 监听升温阶段执行完毕，并校验 CONTCAR 有效性；")
    print("      2. 提取升温 CONTCAR 自动配置 cool/ 降温退火环境并提交计算；")
    print("      3. 降温完成后，自动在同级目录下生成连续拼接轨迹 【XDATCAR_anneal】；")
    print("      4. 提取全程温度、动能与总能数据导出为大表 【AIMD_THERMO.dat】。")
    print(f"  📄 实时守护日志文件: ./{anneal_dir.name}/{log_file.name}")
    print("  💡 终端控制权已释放，您可以继续在此窗口进行其他操作。")
    print("-" * 90)

    try:
        pid = os.fork()
        if pid > 0:
            print(f"[√] 后台守护进程注入成功 (Daemon PID: {pid})！退出当前前台会话。\n")
            return
    except OSError as e:
        print(f"[-] Fork 失败，回退至前台执行: {e}")
        _daemon_aimd_anneal_loop(anneal_dir, heat_jid, cool_params, log_file)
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
    with open(os.devnull, 'r') as devnull_r, open(log_file, 'a') as devnull_w:
        os.dup2(devnull_r.fileno(), sys.stdin.fileno())
        os.dup2(devnull_w.fileno(), sys.stdout.fileno())
        os.dup2(devnull_w.fileno(), sys.stderr.fileno())

    _daemon_aimd_anneal_loop(anneal_dir, heat_jid, cool_params, log_file)
    sys.exit(0)