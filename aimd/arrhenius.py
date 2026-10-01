# -*- coding: utf-8 -*-
import os
import sys
import re
import time
import random
import shutil
import subprocess
from pathlib import Path

try:
    from ase.io import read as ase_read
    from ase.io import write as ase_write
    ASE_AVAILABLE = True
except ImportError:
    ASE_AVAILABLE = False

from core import smart_modify_incar, parse_poscar, setup_magmom_and_u, TM_DATA, get_fft_grid_from_outcar
from ui import TaskSubmitter, job_is_running


def wait_slurm_jobs(job_records, log, interval=20):
    """监听 Slurm 队列状态（统一使用 ui.job_is_running）"""
    remaining = list(job_records)
    while remaining:
        time.sleep(interval)
        active = []
        for jid, folder, name in remaining:
            if job_is_running(jid):
                active.append((jid, folder, name))
            else:
                log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [√] {name} (Job {jid}) 已离开队列！\n")
                log.flush()
        remaining = active


def setup_aimd_incar_for_temp(src_incar, dest_incar, poscar_path, temp_k, nsw, potim, mdalgo, isif, nblock):
    """从结构优化生成的 INCAR 中继承泛函等参数，并注入 AIMD 动力学控制标签"""
    if src_incar.exists():
        shutil.copy2(src_incar, dest_incar)
    else:
        dest_incar.touch()

    overrides = {
        'IBRION': 0,
        'MDALGO': mdalgo,
        'ISIF': isif,
        'ISYM': 0,
        'NSW': int(nsw),
        'POTIM': float(potim),
        'TEBEG': float(temp_k),
        'TEEND': float(temp_k),
        'NWRITE': 0,
        'NBLOCK': int(nblock),
        'LCHARG': ".FALSE.",
        'LWAVE': ".FALSE.",
        'KBLOCK': 1
    }

    p_elements, p_counts, p_has_tm, _, p_only_metals = parse_poscar(poscar_path)

    if mdalgo == 1:
        overrides['ANDERSEN_PROB'] = 0.5
    elif mdalgo == 2:
        overrides['SMASS'] = 0
    elif mdalgo == 3:
        overrides['LANGEVIN_GAMMA'] = " ".join(["10.0"] * len(p_elements))

    to_disable = ['EDIFFG', 'SPRING', 'IMAGES', 'LCLIMB', 'ICHAIN', 'IOPT']
    smart_modify_incar(dest_incar, overrides, to_disable=to_disable)


def _daemon_arrhenius_supervision_loop(arrhenius_dir, opt_jid, temp_list, aimd_params, log_file_path=None):
    """后台守护监听：等待 opt 弛豫完成后自动组装并提交各温度的 AIMD 作业"""
    with open(log_file_path, "a", encoding="utf-8") as log:
        log.write(f"\n{'=' * 85}\n")
        log.write(f"⏱️  [VASPFLOW Arrhenius 守护进程已激活] PID: {os.getpid()}\n")
        log.write(f"    根工作目录: {arrhenius_dir.resolve()}\n")
        log.write(f"    阶段 1: 正在监听缺陷初态优化作业 (Job ID: {opt_jid}) ...\n")
        log.write(f"{'=' * 85}\n")
        log.flush()

        opt_dir = arrhenius_dir / "opt"
        wait_slurm_jobs([(opt_jid, opt_dir, "Arrhenius 缺陷态优化")], log, interval=25)

        opt_contcar = opt_dir / "CONTCAR"
        if not opt_contcar.exists() or opt_contcar.stat().st_size == 0:
            log.write("[-] [熔断终止] opt/CONTCAR 不存在或为空！结构优化可能异常中断，停止分发 AIMD 计算以保护机时。\n")
            log.flush()
            sys.exit(1)

        log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [√] 结构优化顺利完成，提取到高精平衡态 CONTCAR！\n")
        log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 阶段 2: 开始为多温区 Arrhenius 阵列部署 AIMD 计算空间...\n")
        log.flush()

        temp_job_queue = []
        for temp_k in temp_list:
            t_dir = arrhenius_dir / f"{int(temp_k)}K"
            try:
                t_dir.mkdir(exist_ok=True)

                # 复制结构优化收敛后的 CONTCAR 作为 AIMD 初始 POSCAR
                shutil.copy2(opt_contcar, t_dir / "POSCAR")

                for f in ["POTCAR", "KPOINTS", "vasp_slurm.sh"]:
                    if (opt_dir / f).exists():
                        shutil.copy2(opt_dir / f, t_dir / f)

                # 注入当前温度下的 AIMD INCAR 控制参数
                setup_aimd_incar_for_temp(
                    src_incar=opt_dir / "INCAR",
                    dest_incar=t_dir / "INCAR",
                    poscar_path=t_dir / "POSCAR",
                    temp_k=temp_k,
                    nsw=aimd_params['nsw'],
                    potim=aimd_params['potim'],
                    mdalgo=aimd_params['mdalgo'],
                    isif=aimd_params['isif'],
                    nblock=aimd_params['nblock']
                )

                temp_job_queue.append((f"{int(temp_k)}K", t_dir, f"AIMD-{int(temp_k)}K"))
                log.write(f"    [+] 温度域 【{int(temp_k)}K】 部署就绪: {t_dir.resolve()}\n")
            except (Exception, SystemExit) as e:
                # core.parse_poscar 用 sys.exit(1) 报错（SystemExit 不属于 Exception），
                # 所以两者都要捕获：否则单个温区失败会直接杀掉守护进程，
                # 留下半部署目录且零作业提交、无任何回滚。
                log.write(f"    [-] 温度域 【{int(temp_k)}K】 部署失败，已跳过: {e!r}\n")
            log.flush()

        if not temp_job_queue:
            log.write("[-] 所有温区部署均失败，未提交任何 AIMD 作业，守护进程退出。\n")
            log.flush()
            return

        log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 阶段 3: 正在向 Slurm 调度系统批量派发所有温度任务...\n")
        log.flush()

        submitted_records = TaskSubmitter.submit_batch(temp_job_queue, "vasp_slurm.sh")
        for name, _, jid in submitted_records:
            log.write(f"    🚀 作业派发成功: {name} -> Job ID: {jid}\n")

        log.write(f"\n{'=' * 85}\n")
        log.write(f"🎉 Arrhenius 多温区 AIMD 流水线已全部派发完成！守护任务顺利退出。\n")
        log.write(f"{'=' * 85}\n")
        log.flush()


def run_arrhenius_workflow(args=None):
    """🚀 VASPFLOW AIMD: 阿伦尼乌斯 (Arrhenius) 离子扩散激活能多温区全自动流水线"""
    print("\n" + "=" * 95)
    print(" 🧭 VASPFLOW AIMD: 阿伦尼乌斯公式 (Arrhenius) 多温区扩散激活能全自动流水线")
    print("=" * 95)

    if not ASE_AVAILABLE:
        print("[-] 核心错误: 结构造样依赖 ase 模块！请执行: pip install ase")
        return

    root_dir = Path(".").resolve()
    target_name = args[0] if (args and len(args) > 0) else "Arrhenius"
    arrhenius_dir = root_dir / target_name
    arrhenius_dir.mkdir(exist_ok=True)
    log_file = arrhenius_dir / "arrhenius_daemon.log"

    src_structure = root_dir / "CONTCAR" if (root_dir / "CONTCAR").exists() and (root_dir / "CONTCAR").stat().st_size > 0 else root_dir / "POSCAR"
    if not src_structure.exists() or src_structure.stat().st_size == 0:
        print("[-] 错误: 当前目录下未检测到任何有效的 CONTCAR 或 POSCAR 结构母版！")
        return

    print(f"[*] 成功提取晶胞几何母版: {src_structure.name}")
    atoms = ase_read(str(src_structure))
    symbols = atoms.get_chemical_symbols()
    unique_elements = sorted(list(set(symbols)))

    # -------------------------------------------------------------
    # 步骤 1: 缺陷造样控制 (随机删除指定元素特定数量)
    # -------------------------------------------------------------
    print("\n[1/4] 载流子缺陷结构造样参数:")
    print(f"当前晶格可用元素: {', '.join(unique_elements)}")
    while True:
        target_el = input("  [?] 请输入待调控扩散的载流子元素符号 (如 Na, Li): ").strip()
        if target_el in unique_elements:
            break
        print(f"[-] 错误: 元素 '{target_el}' 不存在于当前晶格中，请重新输入。")

    target_indices = [i for i, s in enumerate(symbols) if s == target_el]
    total_target_count = len(target_indices)
    print(f"      -> 锁定元素 【{target_el}】: 超胞内共包含 {total_target_count} 个原子。")

    while True:
        del_num_in = input(f"  [?] 请输入随机删除的原子个数 (0 到 {total_target_count - 1}, 0 代表不删除保留完整构型, 默认 1): ").strip() or "1"
        if del_num_in.isdigit():
            del_count = int(del_num_in)
            if 0 <= del_count < total_target_count:
                break
        print(f"[-] 错误: 删除数量必须在 0 到 {total_target_count - 1} 之间！")

    seed_in = input("  [?] 请输入随机种子 Seed (用于可复现随机点位, 纯整数, 默认 42): ").strip() or "42"
    random_seed = int(seed_in) if seed_in.isdigit() else 42

    mutated_atoms = atoms.copy()
    if del_count > 0:
        rng = random.Random(random_seed)
        shuffled_indices = list(target_indices)
        rng.shuffle(shuffled_indices)
        deleted_indices = set(shuffled_indices[:del_count])
        surviving_atoms = [atoms[i] for i in range(len(atoms)) if i not in deleted_indices]
        del mutated_atoms[[i for i in range(len(atoms))]]
        for a in surviving_atoms:
            mutated_atoms.append(a)
        print(f"  [√] 缺陷造样完成 (Seed={random_seed}): 随机剥离了 {del_count} 个 {target_el} 原子，剩余 {len(mutated_atoms)} 个原子。")
    else:
        print("  [*] 未执行原子剥离，继承完整母版原子。")

    # 部署 opt 结构优化文件夹
    opt_dir = arrhenius_dir / "opt"
    opt_dir.mkdir(parents=True, exist_ok=True)
    ase_write(str(opt_dir / "POSCAR"), mutated_atoms, format="vasp", direct=True)

    # -------------------------------------------------------------
    # 步骤 2: 结构优化阶段参数配置 (继承母版 + 自选自旋/Hubbard U)
    # -------------------------------------------------------------
    print("\n[2/4] 缺陷初态结构优化阶段 (opt/) 物理参数配置:")
    for f in ["vasp_slurm.sh"]:
        if (root_dir / f).exists():
            shutil.copy2(root_dir / f, opt_dir / f)

    subprocess.run(['vaspkit'], cwd=opt_dir, input="103\n", text=True, capture_output=True)
    subprocess.run(['vaspkit'], cwd=opt_dir, input="102\n1\n1 1 1\n", text=True, capture_output=True)

    parent_incar = root_dir / "INCAR"
    dest_opt_incar = opt_dir / "INCAR"
    if parent_incar.exists():
        shutil.copy2(parent_incar, dest_opt_incar)
    else:
        dest_opt_incar.touch()

    # 交互式选择自旋、磁矩与 Hubbard U
    spin_choice = input("  [?] 是否开启自旋极化 (ISPIN=2)? (y/n, 默认 y): ").strip().lower() or 'y'
    u_choice = input("  [?] 是否开启 DFT+U (Hubbard U)? (y/n, 默认 y): ").strip().lower() or 'y'

    p_elements, p_counts, p_has_tm, _, p_only_metals = parse_poscar(opt_dir / "POSCAR")
    shared_u_dict = {el: data['u_default'] for el, data in TM_DATA.items()}

    opt_overrides = {
        'IBRION': 2,
        'NSW': 500,
        'ISIF': 2,               # AIMD 前置缺陷优化固定晶胞体积
        'EDIFF': "1E-05",
        'EDIFFG': "-3E-02",
        'LWAVE': ".FALSE.",
        'LCHARG': ".FALSE."
    }
    to_disable = ['SPRING', 'IMAGES', 'LCLIMB', 'ICHAIN', 'IOPT', 'POTIM', 'MDALGO', 'TEBEG', 'TEEND']

    if spin_choice == 'y':
        opt_overrides['ISPIN'] = 2
        if not p_only_metals:
            mag_str, ldaul, ldauu, ldauj = setup_magmom_and_u(p_elements, p_counts, p_has_tm, context_name="Arrhenius-Opt", u_dict=shared_u_dict)
            if mag_str:
                opt_overrides['MAGMOM'] = mag_str
            if u_choice == 'y' and p_has_tm:
                opt_overrides.update({'LDAU': ".TRUE.", 'LDAUTYPE': 2, 'LDAUL': ldaul, 'LDAUU': ldauu, 'LDAUJ': ldauj})
            else:
                to_disable.extend(['LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ'])
    else:
        opt_overrides['ISPIN'] = 1
        to_disable.extend(['MAGMOM', 'LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ'])

    grid = get_fft_grid_from_outcar(str(root_dir))
    if grid:
        opt_overrides.update(grid)

    smart_modify_incar(dest_opt_incar, opt_overrides, to_disable=to_disable)
    print("  [√] opt/ 结构优化环境组装完成！")

    # -------------------------------------------------------------
    # 步骤 3: 多温区 Arrhenius AIMD 动力学参数规划
    # -------------------------------------------------------------
    print("\n[3/4] 阿伦尼乌斯多温区 AIMD 动力学参数配置:")
    t_min = float(input("  [?] 1. 请输入模拟最低温度 T_min (单位 K, 默认 600): ").strip() or 600)
    t_max = float(input("  [?] 2. 请输入模拟最高温度 T_max (单位 K, 默认 1200): ").strip() or 1200)
    t_step = float(input("  [?] 3. 请输入温度间隔梯度 T_step (单位 K, 默认 200): ").strip() or 200)

    # 输入校验：T_step <= 0 会让下面的 while 永不终止（静默卡死直到内存耗尽）；
    # T_min > T_max 会产出空温区，守护进程随后"零目录 + 零作业"却仍打印成功。
    if t_step <= 0:
        print(f"[-] 错误: 温度间隔 T_step 必须为正数，收到 {t_step}。")
        return
    if t_min > t_max:
        print(f"[-] 错误: 最低温度 T_min ({t_min}) 不能高于最高温度 T_max ({t_max})。")
        return

    # 自动折算温度网格
    temp_list = []
    curr_t = t_min
    while curr_t <= t_max + 1e-4:
        temp_list.append(curr_t)
        curr_t += t_step

    if len(temp_list) > 200:
        print(f"[-] 错误: 该温度网格会产生 {len(temp_list)} 个温区（上限 200），请增大 T_step。")
        return

    print(f"      -> 规划生成的温度梯度 ({len(temp_list)} 个温区): {[f'{int(t)}K' for t in temp_list]}")

    print("\n  ===================== 🧬 控温算法矩阵 (MDALGO) =====================")
    print("   [1] Andersen 控温器 : 随机碰撞洗牌速度，抗发散能力强。")
    print("   [2] Nosé-Hoover     : 扩展拉格朗日量，物理涨落真实，标准 NVT 首选。")
    print("   [3] Langevin 控温器 : 粘滞阻尼与随机力，适合高温强扩散。")
    mdalgo_raw = input("  [?] 4. 动力学控温算法选择 (1/2/3, 默认 2): ").strip()
    mdalgo_val = int(mdalgo_raw) if mdalgo_raw in ['1', '2', '3'] else 2

    print("\n  ===================== 📦 动力学系综自由度 (ISIF) =====================")
    print("   [2] NVT 系综 (固定晶胞体积/形状，仅离子热运动, 默认推荐)")
    print("   [3] NPT 系综 (允许晶胞体积与形状涨落)")
    isif_raw = input("  [?] 5. 动力学系综选择 (2/3, 默认 2): ").strip()
    isif_val = int(isif_raw) if isif_raw in ['2', '3'] else 2

    potim_val = float(input("  [?] 6. 离子时间步长 POTIM (单位 fs, 默认 1.5): ").strip() or 1.5)
    time_ps = float(input("  [?] 7. 单温区总动力学模拟时间 (单位 ps, 默认 30.0): ").strip() or 30.0)
    nsw_val = int(round(time_ps * 1000.0 / potim_val))
    print(f"      -> 自动折算离子步数: NSW = {nsw_val} 步")

    nblock_raw = input("  [?] 8. 轨迹写盘采样频率 NBLOCK (每隔多少步输出一帧, 默认 10): ").strip()
    nblock_val = int(nblock_raw) if nblock_raw.isdigit() else 10

    aimd_params = {
        'mdalgo': mdalgo_val,
        'isif': isif_val,
        'potim': potim_val,
        'nsw': nsw_val,
        'nblock': nblock_val
    }

    # -------------------------------------------------------------
    # 步骤 4: 派发阶段一任务并挂接后台守护流水线
    # -------------------------------------------------------------
    print("\n[4/4] 启动流水线调度:")
    opt_jid = TaskSubmitter.submit_job(opt_dir, "vasp_slurm.sh", desc="Arrhenius Opt")
    if not opt_jid:
        print("[-] 提示: 未能成功提交 opt 结构优化作业或处于 --no-submit 模式。")
        return

    with open(log_file, "w", encoding="utf-8") as log:
        log.write(f"=== Arrhenius 扩散流水线初始化 ({time.strftime('%Y-%m-%d %H:%M:%S')}) ===\n")
        log.write(f"工作域: {arrhenius_dir}\n")
        log.write(f"阶段 1 结构优化 Job ID: {opt_jid}\n")
        log.write(f"预置温度梯度: {[f'{int(t)}K' for t in temp_list]}\n")
        log.write(f"AIMD 控制参数: MDALGO={mdalgo_val}, ISIF={isif_val}, POTIM={potim_val} fs, NSW={nsw_val}, NBLOCK={nblock_val}\n")

    print("\n" + "-" * 90)
    print(f"  🚀 阶段一结构优化已派发！守护进程已激活并在后台执行：")
    print(f"      1. 实时监听 opt/ 结构弛豫收敛，校验有效 CONTCAR 资产；")
    print(f"      2. 提取收敛结构在 ./{target_name}/ 根目录下自动铺设各温区工作空间: {[f'{int(t)}K/' for t in temp_list]}；")
    print(f"      3. 批量派发全部温区的 AIMD 任务。")
    print(f"  📄 实时守护跟踪日志: ./{arrhenius_dir.name}/{log_file.name}")
    print("  💡 终端控制权已释放，您可继续进行其他操作。")
    print("-" * 90)

    TaskSubmitter.daemonize(
        _daemon_arrhenius_supervision_loop,
        arrhenius_dir,
        opt_jid,
        temp_list,
        aimd_params,
        log_file=log_file
    )