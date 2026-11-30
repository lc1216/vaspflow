# -*- coding: utf-8 -*-
"""VASP 色散校正（vdW）选项表 —— 供 cell / wf / wf batch 共用。

数值来自 VASP wiki（IVDW）：

    IVDW = 0        无校正
    IVDW = 1 / 10   DFT-D2 (Grimme)
    IVDW = 3        DFT-ulg
    IVDW = 4        dDsC
    IVDW = 11       DFT-D3，零阻尼 (zero damping)
    IVDW = 12       DFT-D3，Becke-Johnson 阻尼
    IVDW = 13       DFT-D4（外部包，VASP >= 6.2）
    IVDW = 15       simple-DFT-D3（外部包，VASP >= 6.6）
    IVDW = 2 / 20   TS (Tkatchenko-Scheffler)
    IVDW = 21       TS/HI（迭代 Hirshfeld 分区的 TS）
    IVDW = 202      MBD@rsSCS（多体色散）
    IVDW = 263      MBD@rSC/FI（VASP >= 6.1）
    IVDW = 14       libMBD（外部包，VASP >= 6.4.3）

另外 LVDW = .TRUE. 是旧写法，等价于 IVDW = 1。
"""

# key: 目录名后缀用的短名；ivdw: 写入 INCAR 的值；label: 交互显示文本
DISPERSION_CHOICES = [
    {"ivdw": 0,   "key": "novdw",    "label": "关闭色散校正", "note": "不写 IVDW"},
    {"ivdw": 12,  "key": "d3bj",     "label": "DFT-D3 (Becke-Johnson 阻尼)", "note": "最常用，推荐"},
    {"ivdw": 11,  "key": "d3zero",   "label": "DFT-D3 (零阻尼)", "note": ""},
    {"ivdw": 1,   "key": "d2",       "label": "DFT-D2 (Grimme)", "note": "老方法，仍可用"},
    {"ivdw": 20,  "key": "ts",       "label": "TS (Tkatchenko-Scheffler)", "note": ""},
    {"ivdw": 21,  "key": "tshi",     "label": "TS/HI (迭代 Hirshfeld)", "note": ""},
    {"ivdw": 4,   "key": "ddsc",     "label": "dDsC", "note": ""},
    {"ivdw": 3,   "key": "ulg",      "label": "DFT-ulg", "note": ""},
    {"ivdw": 202, "key": "mbd",      "label": "MBD@rsSCS（多体）", "note": "VASP >= 5.4.1"},
    {"ivdw": 263, "key": "mbdfi",    "label": "MBD@rSC/FI（多体）", "note": "VASP >= 6.1"},
    {"ivdw": 13,  "key": "d4",       "label": "DFT-D4", "note": "外部包，VASP >= 6.2"},
    {"ivdw": 14,  "key": "libmbd",   "label": "libMBD（外部包）", "note": "VASP >= 6.4.3"},
    {"ivdw": 15,  "key": "d3simple", "label": "simple-DFT-D3（外部包）", "note": "VASP >= 6.6"},
]

# 关闭时一并注释掉的标签（手写 vdW 参数与旧写法）
VDW_DISABLE = [
    "IVDW", "LVDW", "LUSE_VDW", "VDW_S6", "VDW_S8", "VDW_A1", "VDW_A2",
    "VDW_RADIUS", "VDW_R0", "VDW_C6", "VDW_D", "SCALEE",
]

_BY_KEY = {item["key"]: item for item in DISPERSION_CHOICES}
_BY_IVDW = {item["ivdw"]: item for item in DISPERSION_CHOICES}


def suffix_for(value) -> str:
    """把色散选择转成目录名后缀；None（沿用母版）返回空串。"""
    if value is None:
        return ""
    if value is True:          # 旧接口兼容：True = 开启 D3-BJ
        value = 12
    if value is False:         # 旧接口兼容：False = 关闭
        value = 0
    try:
        item = _BY_IVDW.get(int(value))
    except (TypeError, ValueError):
        return ""
    return f"_{item['key']}" if item else ""


def label_for(value) -> str:
    if value is None:
        return "沿用母版"
    if value is True:
        value = 12
    if value is False:
        value = 0
    item = _BY_IVDW.get(int(value))
    return f"{item['label']} (IVDW={item['ivdw']})" if item else f"IVDW={value}"


def parse_spec(text):
    """解析命令行/配置里的色散写法。

    支持：``novdw`` / ``off`` / ``0`` / ``11`` / ``12`` / ``d3bj`` / ``d3zero`` /
    ``d2`` / ``ts`` / ``tshi`` / ``mbd`` / ``ddsc`` / ``ulg`` / ``d4`` …
    """
    raw = str(text).strip().lower()
    if raw in ("", "inherit", "keep"):
        return None
    if raw in ("off", "no", "novdw", "no-vdw", "nod3", "0"):
        return 0
    if raw in ("on", "yes", "vdw", "d3", "default"):
        return 12
    if raw in _BY_KEY:
        return _BY_KEY[raw]["ivdw"]
    try:
        value = int(raw)
    except ValueError:
        return None
    return value if value in _BY_IVDW else None


def ask_dispersion(default=None, interactive=True, title="色散校正（vdW）"):
    """交互选色散校正。返回值：None=沿用母版 / int=IVDW 值（0 表示关闭）。"""
    if not interactive:
        return default
    print(f"\n[*] {title} ——")
    print("      [0] 沿用母版 INCAR 的设置（默认）")
    for index, item in enumerate(DISPERSION_CHOICES, start=1):
        note = f"   {item['note']}" if item["note"] else ""
        print(f"      [{index}] {item['label']:<34s} IVDW = {item['ivdw']:<3d}{note}")
    print("      也可直接输入 IVDW 数值（如 12）或短名（d3bj / d3zero / ts / mbd / novdw）")
    default_hint = "0" if default is None else (
        str(default) if isinstance(default, int) else ("12" if default else "0")
    )
    raw = input(f"  [?] 选择 (回车默认 {default_hint}): ").strip() or default_hint
    if raw in ("0", ""):
        return None
    if raw.isdigit() and 1 <= int(raw) <= len(DISPERSION_CHOICES):
        return DISPERSION_CHOICES[int(raw) - 1]["ivdw"]
    parsed = parse_spec(raw)
    if parsed is None:
        print(f"  [!] 无法识别 {raw}，沿用母版")
        return None
    return parsed


def apply_dispersion(overrides, to_disable, value, incar_path=None, log=print):
    """把色散选择写进 overrides / to_disable，返回实际生效的选择。

    * ``None``  → 不动（沿用母版）
    * ``0``     → 注释掉 IVDW / LVDW / 手写 vdW 参数
    * 其它整数  → 写 ``IVDW = <值>``，同时注释手写 vdW 参数

    若 INCAR 里是 PBEsol（``GGA = PS``），IVDW 会让 VASP 报
    ``Only one functional can be specified`` 而直接退出，这里自动改为注释。
    """
    if value is None:
        return None
    if value is True:
        value = 12
    if value is False:
        value = 0
    try:
        value = int(value)
    except (TypeError, ValueError):
        return None

    if value == 0:
        to_disable.extend(VDW_DISABLE)
        log("  [√] 已关闭色散校正（注释 IVDW / LVDW 与手写 vdW 参数）")
        return 0

    if incar_path is not None:
        try:
            from opt.common import read_incar_value
            gga = (read_incar_value(incar_path, "GGA") or "").upper()
        except Exception:
            gga = ""
        if gga in ("PS", "PS1", "PS2"):
            to_disable.append("IVDW")
            log("  [!] PBEsol(GGA=PS) 与 IVDW 冲突（VASP 会报 "
                '"Only one functional"），已注释 IVDW、不开启色散')
            return 0

    overrides["IVDW"] = value
    to_disable.extend([k for k in VDW_DISABLE if k != "IVDW"])
    log(f"  [√] 已设置色散校正：{label_for(value)}")
    return value
