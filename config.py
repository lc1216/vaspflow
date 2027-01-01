# -*- coding: utf-8 -*-
"""vaspflow 配置：外部程序（LOBSTER / bader / …）的路径登记与解析。

设计目标是"慢慢补充"：**新增一个外部程序 = 在 TOOLS 里加一条**，
其余（交互提问、探测可执行文件、保存、各模块读取）全部自动生效。

配置优先级（resolve 时的查找顺序）：

    1. 环境变量（每个工具自己的，如 LOBSTER_BIN）
    2. 配置文件里保存的路径（~/.vaspflow.json，或仓库内 .vaspflow.json）
    3. PATH 里的同名命令
    4. 常见安装位置（globs，如 ~/vasp/lobster-*/lobster-*）

配置文件位置：
    $VASPFLOW_CONFIG            （显式指定时优先）
    <工作目录>/.vaspflow.json    （项目级，可随项目走）
    ~/.vaspflow.json            （用户级，默认写入这里）
"""

import glob
import json
import os
import shutil
from pathlib import Path

CONFIG_ENV = "VASPFLOW_CONFIG"
CONFIG_NAME = ".vaspflow.json"

# ---------------------------------------------------------------------------
# 外部程序登记表：新增工具只要在这里加一条
#   label : 交互时显示的名字
#   exe   : 可执行文件名（扫目录时按这个匹配）
#   env   : 支持的环境变量（有就优先用）
#   globs : 常见安装位置的猜测（按顺序尝试）
# ---------------------------------------------------------------------------
TOOLS = {
    "lobster": {
        "label": "LOBSTER（COHP / COOP / COBI）",
        "exe": ["lobster"],
        "env": "LOBSTER_BIN",
        "globs": [
            "~/vasp/lobster-*/lobster-*",
            "~/vasp/lobster-*/lobster-*/bin/lobster",
            "~/vasp/lobster-*/lobster-*/lobster",
            "~/vasp/lobster-*/lobster-*/bin/lobster-*",
            "~/vasp/lobster-*/lobster-*/lobster.x",
            "~/vasp/lobster-*/bin/lobster",
            "~/lobster-*/lobster-*",
            "~/lobster-*/lobster-*/bin/lobster",
            "~/lobster-*/lobster-*/lobster",
            "~/lobster-*/bin/lobster",
            "~/opt/lobster*/bin/lobster",
            "~/opt/lobster*/lobster",
            "~/software/lobster*/bin/lobster",
            "~/conda3/lobster-*/lobster-*",
        ],
    },
    "bader": {
        "label": "bader（Bader 电荷分析）",
        "exe": ["bader"],
        "env": "BADER_BIN",
        "globs": [
            "~/vasp/bader*/bader",
            "~/vasp/bader*/bin/bader",
            "~/bader*/bader",
            "~/opt/bader*/bader",
        ],
    },
    "chgsum": {
        "label": "chgsum.pl（VTST 工具，bader_vtst 需要）",
        "exe": ["chgsum.pl"],
        "env": "CHGSUM_BIN",
        "globs": ["~/vasp/vtstscripts*/chgsum.pl", "~/vtstscripts*/chgsum.pl"],
    },
}


# ---------------------------------------------------------------------------
# 配置文件读写
# ---------------------------------------------------------------------------
def config_path(write: bool = False) -> Path:
    """配置文件路径。

    存在项目级 .vaspflow.json 时读写都优先它（避免 setup 写用户级后被项目旧文件遮蔽）；
    否则读取/写入用户级 ~/.vaspflow.json。
    """
    env = os.environ.get(CONFIG_ENV)
    if env:
        return Path(env).expanduser()
    local = Path.cwd() / CONFIG_NAME
    if local.exists():
        return local
    return Path.home() / CONFIG_NAME


def load_config(path: Path | None = None) -> dict:
    p = Path(path) if path else config_path()
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save_config(cfg: dict, path: Path | None = None) -> Path:
    p = Path(path) if path else config_path(write=True)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return p


# ---------------------------------------------------------------------------
# 探测可执行文件
# ---------------------------------------------------------------------------
def _is_exe(p: Path) -> bool:
    return p.is_file() and os.access(p, os.X_OK)


def find_executable(user_path, tool: str):
    """在用户给的位置里找可执行文件。

    user_path 可以是：
        * 直接指向可执行文件（~/vasp/lobster-6.0.0/lobster-6.0.0）
        * 目录（~/vasp/lobster-6.0.0），会在其中递归查找（最多 5 层）
    返回找到的绝对路径，找不到返回 None。
    """
    spec = TOOLS.get(tool, {})
    names = [n.lower() for n in spec.get("exe", [tool])]
    p = Path(str(user_path)).expanduser()
    if not p.exists():
        return None
    if p.is_file():
        return p.resolve() if _is_exe(p) else None
    if not p.is_dir():
        return None

    # 1) 目录里的直接命中（文件名完全等于 exe 名）
    for name in names:
        cand = p / name
        if _is_exe(cand):
            return cand.resolve()

    # 2) 文件名包含工具名（如 lobster-6.0.0），且可执行
    hits = []
    for depth_root, dirs, files in os.walk(p):
        depth = len(Path(depth_root).relative_to(p).parts)
        if depth > 4:
            dirs[:] = []
            continue
        for f in files:
            fp = Path(depth_root) / f
            low = f.lower()
            if not any(n in low for n in names):
                continue
            if _is_exe(fp) and not low.endswith((".so", ".py", ".sh", ".pl", ".txt", ".md")):
                hits.append(fp)
    if hits:
        hits.sort(key=lambda x: (len(x.parts), x.name))
        return hits[0].resolve()
    return None


def _guess(tool: str):
    """按 PATH → 常见安装位置 的顺序猜一个（与文档声明的解析优先级一致）。"""
    spec = TOOLS.get(tool, {})
    for name in spec.get("exe", (tool,)):
        got = shutil.which(name)
        if got:
            return Path(got).resolve()
    for pat in spec.get("globs", ()):
        try:
            for hit in sorted(glob.glob(str(Path(pat).expanduser()))):
                hp = Path(hit)
                if _is_exe(hp):
                    return hp.resolve()
        except Exception:
            continue
    return None


def resolve(tool: str):
    """返回该工具应当使用的可执行路径；找不到时返回原来的命令名（交给 PATH）。"""
    spec = TOOLS.get(tool, {})
    env_name = spec.get("env")
    if env_name:
        env_val = os.environ.get(env_name)
        if env_val:
            p = Path(env_val).expanduser()
            if _is_exe(p):
                return str(p)
    cfg = load_config()
    saved = (cfg.get("tools") or {}).get(tool)
    if saved:
        p = Path(saved).expanduser()
        if _is_exe(p):
            return str(p)
    guessed = _guess(tool)
    if guessed:
        return str(guessed)
    return spec.get("exe", [tool])[0]


def status(tool: str) -> str:
    """人可读的状态：配置/猜测/PATH/未找到。"""
    spec = TOOLS.get(tool, {})
    env_name = spec.get("env")
    env_val = os.environ.get(env_name) if env_name else None
    if env_val and _is_exe(Path(env_val).expanduser()):
        return f"{env_val}（来自 ${env_name}）"
    cfg = load_config()
    saved = (cfg.get("tools") or {}).get(tool)
    if saved and _is_exe(Path(saved).expanduser()):
        return f"{saved}（已配置）"
    guessed = _guess(tool)
    if guessed:
        return f"{guessed}（自动找到，未写入配置）"
    return "未找到"
