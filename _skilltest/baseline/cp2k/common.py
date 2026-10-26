# -*- coding: utf-8 -*-
"""CP2KFLOW 工作流通用装配层（对应 vaspflow-ui 的 opt/common.py）。

各工作流只负责声明"这次算什么"（RUN_TYPE 与几个物理参数）；母版资产交割、
坐标引用对齐、关键词改写、作业脚本落地统一在这里完成。

一致性护栏：本模块**不直接 open(...,'w') 写输入文件**，改写一律走
core.smart_modify_cp2k（全仓唯一允许改输入的地方）；提交一律走 ui.TaskSubmitter。
"""

from pathlib import Path

from core import (
    Cp2kInput,
    copy_master_assets,
    resolve_master_coords,
    resolve_master_input,
    smart_modify_cp2k,
    summarize_structure,
)
from slurm_gen import CONFIG, write_default_slurm
from ui import DEFAULT_SCRIPT, TaskSubmitter


def parse_cli_overrides(args):
    """从参数里摘出 KEY=VALUE 形式的关键词覆写。

    这是对 vaspflow "硬编码一组 overrides" 的轻量泛化：交互与默认值保留，
    同时允许命令行一次性注入任意 CP2K 关键词路径（如
    `&MOTION/&MD/STEPS=20000`），无需改代码。
    返回 (overrides, 其余位置参数)。
    """
    overrides, positional = {}, []
    for token in args or []:
        if "=" in token and not token.startswith("-"):
            key, _, value = token.partition("=")
            if key:
                overrides[key] = value
                continue
        positional.append(token)
    return overrides, positional


def load_extra_overrides(path):
    """从文本文件读取覆写清单（每行 KEY=VALUE，# 开头为注释）。"""
    overrides = {}
    file_path = Path(path)
    if not file_path.exists():
        print(f"  [-] 警告: 覆写清单 {path} 不存在，已忽略。")
        return overrides
    for line in file_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        overrides[key.strip()] = value.strip()
    return overrides


def _coord_literal(coord_name):
    """渲染坐标引用字面量：.xyz 走 @ 外部文件，.cell 走普通字符串。"""
    return f"@{coord_name}" if not str(coord_name).lower().endswith(".cell") else str(coord_name)


def align_coord_reference(target_dir):
    """保证 &TOPOLOGY/&COORD 指向工作区里真实存在的坐标文件。

    CP2K 特有的一处坑：母版可能写 `@cp2k.xyz`、`coord.xyz` 或别的名字；
    交割后文件统一叫 cp2k.xyz，这里把它对齐（值没变则不产生 diff）。
    """
    editor = Cp2kInput(Path(target_dir) / CONFIG["inp_file"])
    coord_file = next((c for c in ("cp2k.xyz", "cp2k.cell")
                       if (Path(target_dir) / c).exists()), None)
    if not coord_file:
        return {}
    current = editor.get("&TOPOLOGY/&COORD/COORD_FILE_NAME")
    if current is None or editor.resolve_variables(current).lstrip("@") != coord_file:
        return {"&TOPOLOGY/&COORD/COORD_FILE_NAME": _coord_literal(coord_file)}
    return {}


def header(title, target_name):
    print("\n" + "=" * 88)
    print(f" 🧪 CP2KFLOW {title} ➡️ [ 目标执行区: ./{target_name}/ ]")
    print("=" * 88)


def build_calc_env(base_dir, target_dir, default_overrides, to_disable=None,
                   cli_overrides=None, script_type="ssmp", copy_data=True):
    """装配一个 CP2K 计算目录：交割母版 -> 对齐坐标 -> 改写输入 -> 落地作业脚本。

    返回 (是否成功, Cp2kInput 编辑器)。
    """
    base_dir, target_dir = Path(base_dir), Path(target_dir)

    inp_src = resolve_master_input(base_dir)
    if inp_src is None:
        print(f"[-] CP2KFLOW 错误: 在 {base_dir.resolve()} 下未找到母版 CP2K 输入文件 "
              f"(候选: {' / '.join(['cp2k.inp', 'cp2k.in', 'input.inp'])})！")
        return False, None

    coord_src = resolve_master_coords(base_dir)
    if coord_src is None:
        print(f"[-] CP2KFLOW 错误: 在 {base_dir.resolve()} 下未找到结构文件 (候选: cp2k.xyz / coord.xyz / *.cell)！")
        return False, None

    copied = copy_master_assets(target_dir, base_dir, inp_src, coord_src, include_data=copy_data)
    print(f"  [√] 母版资产平移交割完毕 ({len(copied)} 项): {', '.join(copied) if copied else '无'}")

    coord_name = next((n for n in copied if n.endswith((".xyz", ".cell"))), "cp2k.xyz")
    summarize_structure(target_dir, coords_name=coord_name)

    overrides = dict(default_overrides or {})
    overrides.update(align_coord_reference(target_dir))
    overrides.update(cli_overrides or {})

    report = smart_modify_cp2k(target_dir / CONFIG["inp_file"], set_values=overrides,
                               remove_paths=to_disable)
    for path, action in report:
        tag = {"updated": "覆写", "inserted": "新增", "unchanged": "无变化",
               "disabled": "停用", "missing": "未命中", "removed": "整段剥离"}.get(action, action)
        print(f"      [{'√' if action != 'missing' else '-'}] {tag:<4s} {path}")

    print(f"  [√] 输入文件改写完成 (幂等，可 diff 审查): {target_dir.name}/{CONFIG['inp_file']}")

    script_path = target_dir / DEFAULT_SCRIPT
    if script_path.exists():
        print(f"  [√] 已继承母版 Slurm 脚本: {target_dir.name}/{DEFAULT_SCRIPT}")
    else:
        write_default_slurm(target_dir, jobname=target_dir.name, script_type=script_type)
        print(f"  [√] Slurm 脚本已按集中配置生成: {target_dir.name}/{DEFAULT_SCRIPT}")

    print("-" * 88)
    return True, Cp2kInput(target_dir / CONFIG["inp_file"])


def finalize(target_dir, desc, submit_prompt=True):
    """打印收尾指引，并在允许时询问是否立即提交。返回 Job ID 或 None。"""
    target_dir = Path(target_dir)
    print(f"[√] 🎉 {desc} 环境组装就绪！")

    if not submit_prompt:
        jid = TaskSubmitter.submit_job(target_dir, DEFAULT_SCRIPT, desc=desc)
        print("=" * 88 + "\n")
        return jid

    try:
        answer = input(f"[?] 是否立即提交 {target_dir.name} 作业？ (y/n, 回车默认 y): ").strip().lower() or "y"
    except EOFError:
        # 非交互环境（管道 / 自动化验证）：不擅自提交，交由调用方显式决定
        answer = "n"

    if answer == "y":
        jid = TaskSubmitter.submit_job(target_dir, DEFAULT_SCRIPT, desc=desc)
        print("=" * 88 + "\n")
        return jid

    print(f"    👉 cd {target_dir.resolve()}")
    print(f"    👉 sbatch {DEFAULT_SCRIPT}")
    print("=" * 88 + "\n")
    return None
