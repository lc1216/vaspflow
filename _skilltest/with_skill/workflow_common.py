# -*- coding: utf-8 -*-
"""平级共享模块 —— 流水线阶段 3–7 的通用组装（建目录 / 拷资产 / 改输入 / 备脚本）。

为什么单独立一层文件：

* ``opt`` / ``md`` / ``scf`` 三个领域包都要这段逻辑，而**包与包之间禁止互相 import**
  （红牌：依赖图会退化成网状）；
* 它也不适合塞进 ``core``——``core`` 不允许知道 Slurm / 作业脚本存在；
* 也不适合塞进 ``slurm_gen``——那里只负责「生成脚本」这一件事。

所以它是与 ``ui`` / ``slurm_gen`` 同级的**平级共享模块**（参考项目里 ``cont.py`` /
``voltage.py`` / ``freq.py`` 就在层级图之外被广泛依赖）。领域包只调这里的
``build_calc_dir`` / ``collect_report``，自己不 ``open(inp,'w')``。
"""

from __future__ import annotations

from pathlib import Path

import core_cp2k as core
import slurm_gen_cp2k as slurm_gen

SCRIPT_NAME = slurm_gen.DEFAULT_SCRIPT_NAME

#: 弛豫/采样类任务的母版资产（非空才拷）。
DEFAULT_ASSETS = ("cp2k.inp", "cp2k.xyz", "BASIS_MOLOPT", "POTENTIAL")

#: 归集时默认搬运的产物。
DEFAULT_ARTIFACTS = ("cp2k.inp", "cp2k.out", "cp2k.xyz", "cp2k.slurm", "cp2k_run.log")


def require_master_input(base):
    """阶段 1：锁定母版输入；缺失/空文件直接报错（绝不静默用空文件算）。"""
    inp = Path(base) / "cp2k.inp"
    if inp.exists() and inp.stat().st_size > 0:
        return inp
    raise core.Cp2kInputError(f"母版缺少非空 cp2k.inp: {base}")


def resolve_base_dir(positional, default="."):
    """第一个位置参数当母版目录；没有就用当前目录（判定只看磁盘，不看口头声明）。"""
    for item in positional or ():
        return Path(item)
    return Path(default)


def build_calc_dir(base_dir, target_name, run_type, set_values=None, set_flags=None, remove_paths=None,
                   assets=DEFAULT_ASSETS, inherit=True, job_name=None, profile_name=None,
                   script_type=None, cpus=None, mem=None, walltime=None, verbose=True):
    """阶段 3–7：建目标目录 → 拷母版资产 → 路径寻址改输入 → 继承或生成作业脚本。

    返回目标目录 ``Path``。**不提交、不守护**——那是 ``ui`` 的事，由任务模块显式调用，
    ``--no-submit`` 才能贯穿。
    """
    base = Path(base_dir)
    require_master_input(base)
    target = base / target_name
    target.mkdir(parents=True, exist_ok=True)
    if verbose:
        print(f"[*] 阶段 3 目标目录: {target}")

    core.stage_assets(base, target, assets)

    # 阶段 6：母版数值互锁（CUTOFF/REL_CUTOFF/EPS_SCF…）+ 任务专属改写
    sets = dict(core.inherit_numerics(base)) if inherit else {}
    sets[("GLOBAL", "RUN_TYPE")] = run_type
    sets.update(set_values or {})
    changes = core.smart_modify_cp2k(
        target / "cp2k.inp", set_values=sets, set_flags=set_flags or {}, remove_paths=remove_paths or []
    )
    report_changes(changes, verbose)

    # 阶段 7：默认继承母版脚本；母版没有才让 slurm_gen 生成（唯一写脚本的地方）
    script = core.stage_script(base, target, SCRIPT_NAME)
    if script is None:
        script = slurm_gen.write_job_script(
            target,
            script_name=SCRIPT_NAME,
            script_type=script_type,
            profile_name=profile_name,
            job_name=job_name or target_name,
            cpus=cpus,
            mem=mem,
            walltime=walltime,
            verbose=verbose,
        )
    return target


def report_changes(changes, verbose=True):
    if not verbose:
        return
    for key in ("set", "created", "sections_added", "removed"):
        for item in changes.get(key, []):
            print(f"    [{key}] {item}")
    if not any(changes.values()):
        print("    [~] 输入已是目标状态（改写幂等，本次无改动）")


def collect_report(work_dir, tag, run_type, converged=None, out_name="cp2k.out",
                   artifacts=DEFAULT_ARTIFACTS, extra_lines=None, log_file_path=None):
    """阶段 10–11：完成判定（可单独调用）→ 写 ``*_REPORT_TOTAL.txt`` → 归集 → 打包。

    归集目录 ``<work_dir>/<tag>_collected`` 与作业目录**刻意不同名**；打包后只删归集目录，
    作业目录里的原始 ``cp2k.out`` 原封不动（原项目在此踩过 rmtree 删掉原始输出的坑）。
    """
    work_dir = Path(work_dir)
    out_path = work_dir / out_name
    info = core.read_cp2k_out(out_path)
    if converged is None:
        converged = core.geo_opt_converged(out_path, run_type)

    collect = core.collect_dir_for(work_dir, tag)
    core.assert_collect_separate(collect, [work_dir])
    collect.mkdir(parents=True, exist_ok=True)
    core.stage_assets(work_dir, collect, artifacts)

    lines = [
        "=" * 72,
        f" {run_type} REPORT",
        "=" * 72,
        f"作业目录      : {work_dir}",
        f"输入          : {work_dir / 'cp2k.inp'}",
        f"输出          : {out_path}",
        f"输出非空      : {'YES' if info['exists'] and info['n_lines'] else 'NO'}",
        f"任务正常收尾  : {'YES' if info['completed'] else 'NO'}",
        f"收敛          : {'YES' if converged else 'NO'}",
        f"SCF 收敛      : {'YES' if info['scf_converged'] else 'NO'}"
        + (f" ({info['scf_steps']} steps)" if info["scf_steps"] else ""),
        f"几何步数      : {info['geo_opt_steps']}",
        f"MD 步数       : {info['md_steps']}",
        f"能量采样点数  : {len(info['energies'])}",
    ]
    if info["energies"]:
        lines.append(f"首/末能量(a.u.): {info['energies'][0]:.8f}  {info['final_energy']:.8f}")
        if len(info["energies"]) > 1:
            lines.append(f"能量变化(a.u.) : {info['final_energy'] - info['energies'][0]:+.8f}")
    if info["aborted"]:
        lines.append("警告          : 输出中出现 ABORT/EXIT CODE 标记")
    lines += list(extra_lines or [])
    lines += [
        "",
        "--- 汇总一行（便于 grep） ---",
        f"{work_dir.name}\t{run_type}\tconverged={converged}\tE={info['final_energy']}",
    ]
    core.write_report(collect / f"{tag.upper()}_REPORT_TOTAL.txt", lines)

    if log_file_path:
        import ui

        ui._log(log_file_path, f"[√] {tag} 归集完成: {work_dir.name}")
    return core.pack_and_clean(collect)


def analyze_and_collect(work_dir, job_id, tag, run_type="ENERGY", converged=None, extra_lines=None,
                        log_file_path=None, max_rounds=0, query_interval=None):
    """守护回调的公共骨架：等待出队 → 双条件完成判定 → 归集。

    收敛/完成判定全部委托给 ``core`` 的纯函数（喂一个 out 文件就能判），
    因此离线回归不依赖守护循环。
    """
    import ui

    ui._log(log_file_path, f"[*] 守护开始: {work_dir} 等待作业 {job_id}")
    ui.wait_for_jobs([job_id], max_rounds=max_rounds, interval=query_interval, log_file_path=log_file_path)
    if not core.has_output(work_dir):
        ui._log(log_file_path, f"[-] {work_dir}/cp2k.out 为空或缺失（作业出队但无产物），放弃后处理")
        return None
    return collect_report(work_dir, tag, run_type, converged=converged, extra_lines=extra_lines,
                          log_file_path=log_file_path)
