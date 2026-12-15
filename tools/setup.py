# -*- coding: utf-8 -*-
"""vaspflow setup —— 外部程序路径配置命令。

配置读写、可执行文件探测等公共逻辑在根目录 `config.py`（Level-0 共享服务），
本模块只保留交互式 setup 流程，保持 `from tools.setup import resolve` 之类的旧导入可用。
"""
from config import (CONFIG_ENV, CONFIG_NAME, TOOLS, config_path, load_config,
                    save_config, _is_exe, find_executable, _guess, resolve, status)

__all__ = ["CONFIG_ENV", "CONFIG_NAME", "TOOLS", "config_path", "load_config",
           "save_config", "find_executable", "resolve", "status",
           "ask", "run_setup_workflow"]


# ---------------------------------------------------------------------------
# 交互式 setup
# ---------------------------------------------------------------------------
def ask(prompt: str) -> str:
    try:
        return input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return ""


def run_setup_workflow(args=None):
    """vaspflow setup [--list] [--tool=名字 --path=位置] [--reset]"""
    args = list(args or [])
    list_only = False
    reset = False
    tool_arg = None
    path_arg = None
    for a in args:
        if a in ("--list", "-l"):
            list_only = True
        elif a == "--reset":
            reset = True
        elif a.startswith("--tool="):
            tool_arg = a.split("=", 1)[1].strip().lower()
        elif a.startswith("--path="):
            path_arg = a.split("=", 1)[1].strip()

    print("\n" + "=" * 84)
    print(" ⚙️  VASPFLOW SETUP: 外部程序配置")
    print("=" * 84)
    cfg_file = config_path(write=True)
    print(f"  配置文件: {cfg_file}")

    if reset:
        save_config({"tools": {}})
        print("  [√] 已清空配置")
        return 0

    if list_only:
        print("\n  已登记的外部程序：")
        for name, spec in TOOLS.items():
            print(f"      {name:<8s} {spec['label']}")
            print(f"               当前: {status(name)}")
        print("\n  设置方法: python vaspflow.py setup")
        print("=" * 84)
        return 0

    if tool_arg:
        if tool_arg not in TOOLS:
            print(f"[-] 不认识 {tool_arg}。可选: {', '.join(TOOLS)}")
            return 1
        if not path_arg:
            print(f"[-] 用法: python vaspflow.py setup --tool={tool_arg} --path=<目录或可执行文件>")
            return 1
        found = find_executable(path_arg, tool_arg)
        if not found:
            print(f"[-] 在 {path_arg} 里没找到可执行文件（{TOOLS[tool_arg]['label']}）")
            return 1
        cfg = load_config()
        cfg.setdefault("tools", {})[tool_arg] = str(found)
        save_config(cfg)
        print(f"  [√] {TOOLS[tool_arg]['label']} -> {found}")
        print("=" * 84)
        return 0

    # ---------- 交互式：逐个登记 ----------
    cfg = load_config()
    tools_cfg = dict(cfg.get("tools") or {})
    changed = False

    names = list(TOOLS)
    for idx, name in enumerate(names, 1):
        spec = TOOLS[name]
        print(f"\n[{idx}/{len(names)}] {spec['label']}")
        print(f"      当前: {status(name)}")
        raw = ask("  [?] 安装位置（目录或可执行文件，回车跳过）: ")
        if not raw:
            print("      - 跳过")
            continue
        found = find_executable(raw, name)
        if not found:
            print(f"      [!] 在 {raw} 里没找到 {spec['exe'][0]} 可执行文件，跳过")
            continue
        tools_cfg[name] = str(found)
        changed = True
        print(f"      [√] 找到: {found}")

    print("\n" + "-" * 84)
    for name in names:
        print(f"  {name:<8s} {status(name)}")

    if changed:
        cfg["tools"] = tools_cfg
        saved = save_config(cfg)
        print(f"\n[√] 配置已写入: {saved}")
        print("    之后 cohp / bader 等命令会自动使用这些路径。")
        print("    （也可 export LOBSTER_BIN=... 之类的环境变量，优先级更高）")
    else:
        print("\n[i] 没有改动（全部跳过）。")
    print("\n  想新增其它外部程序？在 settings.py 的 TOOLS 里加一条即可。")
    print("=" * 84)
    return 0
