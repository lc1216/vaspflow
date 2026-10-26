#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""cp2kflow —— Level 2 入口层：命令行路由。

**只做分派**：不解析领域参数、不拼目录、不碰输入文件、不提交作业。
新增一种计算类型 = 本文件加一行 ``elif`` + 新建一个领域模块（不改其它任何文件）。

用法：``python cp2kflow.py <命令> [参数...]``
"""

from __future__ import annotations

import sys
from pathlib import Path

# 脚本所在目录优先入 path：保证 `python cp2kflow.py` 与从别处 import 都拿到同一套模块。
_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

try:  # 饿汉式导入：任一子模块缺失即"安装不完整"，直接退出并给出原因
    import help as help_mod
    import md
    import opt
    import scf
    import slurm_gen_cp2k
    from core_cp2k import Cp2kInputError
    from ui import TaskSubmitter
except ImportError as exc:  # pragma: no cover - 部署期错误
    print(f"[-] CP2KFLOW 核心初始化失败: 缺失必要的子模块 ({exc})")
    sys.exit(1)


_SUBMIT_OFF_TOKENS = ("--no-submit", "-no-submit", "--dry-run", "-dry-run")


def _split_global_flags(raw):
    """先扫出全局开关（大小写不敏感、可出现在任意位置），再从参数里剔除。"""
    no_submit = any(a.lower() in _SUBMIT_OFF_TOKENS for a in raw)
    args = [a for a in raw if a.lower() not in _SUBMIT_OFF_TOKENS]
    return no_submit, args


def _harden_console():
    """Windows 默认 GBK 控制台：装饰字符编不出时替换而不是崩掉（一行代价换跨平台可用）。"""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(errors="replace")
            except (OSError, ValueError):
                pass


def main(argv=None):
    raw = list(sys.argv[1:] if argv is None else argv)
    if not raw:
        help_mod.show_help()
        return 0

    no_submit, args = _split_global_flags(raw)
    if no_submit:
        TaskSubmitter.set_submit_enabled(False)

    cmd = args[0].lower()
    rest = args[1:]

    try:
        if cmd in ("help", "-h", "--help"):
            help_mod.show_help()
        elif cmd in ("script", "slurm"):
            slurm_gen_cp2k.generate_slurm_script(rest)
        elif cmd in ("geo", "relax"):
            opt.run_geo_workflow(rest)
        elif cmd in ("cell", "i"):
            opt.run_cell_workflow(rest)
        elif cmd in ("md", "aimd"):
            md.run_md_workflow(rest)
        elif cmd in ("scf", "energy", "sp"):
            scf.run_scf_workflow(rest)
        else:
            print(f"[-] CP2KFLOW 路由错误: 未能识别的计算行为指令 '{cmd}'！")
            help_mod.show_help()
            return 1
    except Cp2kInputError as exc:
        # 解析/输入类失败的统一兜底：给一行人话，不吐 traceback（core 只抛，入口收）
        print(f"[-] 输入错误: {exc}")
        return 1
    except KeyboardInterrupt:
        print("[!] 用户中断")
        return 130
    return 0


if __name__ == "__main__":
    _harden_console()
    sys.exit(main())
