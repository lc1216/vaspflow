# -*- coding: utf-8 -*-
"""平级共享模块 —— CLI 参数解析（不属于四层里的任何一层）。

放这里的理由：三个领域包都要 ``--collect/--cpus/--profile`` 这类参数，若各写一份，
到第三份就成了 skill 说的"演进中长出来的重复"。参考项目也有同类**平级共享模块**
（``ui.py`` / ``slurm_gen.py`` / ``freq.py`` 不在层级图里但被广依赖）。

本模块只做字符串切分，不碰领域语义、不读 ``sys.argv``。
"""

from __future__ import annotations

#: 这些开关**不吞**下一个 token（否则 `geo --collect /path` 会把路径当开关的值）。
BOOL_KEYS = {
    "collect",
    "yes",
    "force",
    "rebuild",
    "dry-run",
    "no-submit",
    "verbose",
    "keep",
    "batch",
}


def parse_args(args, bool_keys=None):
    """把 ``["/case", "--profile", "gpu", "--collect"]`` 拆成 ``(["/case"], {"profile": "gpu", "collect": True})``。"""
    bools = BOOL_KEYS if bool_keys is None else set(bool_keys)
    positional, options = [], {}
    args = list(args or [])
    i = 0
    while i < len(args):
        token = args[i]
        is_flag = token.startswith("-") and token not in ("-", "--")
        if not is_flag:
            positional.append(token)
            i += 1
            continue
        key, eq, value = token.lstrip("-").partition("=")
        key = key.replace("_", "-").lower()
        if eq:
            options[key] = value
        elif key in bools:
            options[key] = True
        elif i + 1 < len(args) and not args[i + 1].startswith("-"):
            options[key] = args[i + 1]
            i += 1
        else:
            options[key] = True
        i += 1
    return positional, options


def as_bool(options, key, default=False):
    value = options.get(key, default)
    if isinstance(value, str):
        return value.strip().lower() not in ("0", "false", "no", "off", "")
    return bool(value)


def as_int(options, key, default=None):
    value = options.get(key)
    if value is None:
        return default
    try:
        return int(value)
    except (TypeError, ValueError):
        return default
