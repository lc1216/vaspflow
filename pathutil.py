# -*- coding: utf-8 -*-
"""跨命令共享的路径解析与安全文件操作。

统一约定：
* 所有命令的文件夹参数都通过 first_positional() 提取，自动跳过 --选项，
  避免 `cell --novdw` 被误当成目录名；
* 工作流里的资产拷贝统一走 copy_asset()/copy_asset_if_nonempty()，
  源与目标相同（如目标目录就是当前目录）时不会抛 SameFileError；
* 不改变各命令“相对当前目录的输出子目录 / batch 容器”的既有含义，
  只负责把路径解析和文件操作变得一致、可预测。
"""
from pathlib import Path
import shutil


def positional_args(args):
    """过滤掉 --选项 后的位置参数列表（保持原顺序）。"""
    return [str(a) for a in (args or []) if not str(a).startswith('-')]


def first_positional(args, default=None):
    """返回第一个位置参数（跳过 --选项）；没有时返回 default。"""
    vals = positional_args(args)
    return vals[0] if vals else default


def resolve_folder(value, base='.'):
    """把文件夹参数解析为 Path；相对路径相对 base，空串/'.'表示 base 本身。"""
    base_path = Path(base or '.')
    if value is None:
        return base_path
    text = str(value).strip()
    if not text or text == '.':
        return base_path
    path = Path(text).expanduser()
    return path if path.is_absolute() else base_path / path


def resolve_target_dir(args, default_name=None, base='.'):
    """按统一规则解析工作流的目标目录。

    * 第一个位置参数是目录名/路径时，以它为输出目录；
    * 没有位置参数时，返回 base/default_name（default_name 为 None 则 base）；
    * 选项（以 - 开头）不会被误当成目录名。
    """
    base_path = Path(base or '.')
    name = first_positional(args, None)
    if name is None:
        return base_path / default_name if default_name else base_path
    return resolve_folder(name, base_path)


def same_path(a, b):
    """两个路径是否指向同一个文件/目录（解析失败时按字符串比较兜底）。"""
    try:
        return Path(a).resolve() == Path(b).resolve()
    except OSError:
        return Path(a) == Path(b)


def copy_asset(src, dst, require_nonempty=False, required=False):
    """安全拷贝单个资产文件。

    返回 True 表示发生了拷贝；源文件不存在（或 require_nonempty 且为空）时返回 False，
    required=True 时改为抛 FileNotFoundError。源与目标同一文件时直接跳过，
    避免 shutil.copy2 抛 SameFileError。
    """
    src = Path(src)
    dst = Path(dst)
    exists = src.is_file()
    if exists and require_nonempty:
        try:
            exists = src.stat().st_size > 0
        except OSError:
            exists = False
    if not exists:
        if required:
            raise FileNotFoundError(str(src))
        return False
    if same_path(src, dst):
        return False
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    return True


def copy_asset_if_nonempty(src, dst, required=False):
    """仅拷贝存在且非空的资产文件（工作流中最常用的语义）。"""
    return copy_asset(src, dst, require_nonempty=True, required=required)


def remove_files(directory, names):
    """只删除 directory 下名字在 names 中的普通文件，不碰子目录与其他文件。

    返回实际删除的文件名列表。用于替换“整目录 rmtree”的危险清理逻辑。
    """
    directory = Path(directory)
    removed = []
    if not directory.is_dir():
        return removed
    for name in names:
        target = directory / name
        try:
            if target.is_file():
                target.unlink()
                removed.append(name)
        except OSError:
            pass
    return removed
