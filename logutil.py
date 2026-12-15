# -*- coding: utf-8 -*-
"""轻量日志工具。

- `LogFile`   : 兼容文件对象的写日志上下文管理器，自动为没有时间戳前缀的行加上
                `[YYYY-mm-dd HH:MM:SS] `，用于 NEB 等后台守护日志（stdout 已重定向到该文件）。
- `get_logger`: 标准 logging.Logger（带时间戳/级别），供新代码使用。
"""

import logging
import time
from pathlib import Path


class LogFile:
    """自动给每行加时间戳前缀的文件包装器（支持 with）。"""

    def __init__(self, path, mode="a", encoding="utf-8", stamp=True):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._fh = open(path, mode, encoding=encoding)
        self._stamp = stamp

    def _format(self, text):
        out = []
        for line in text.splitlines(keepends=True):
            s = line.lstrip()
            if self._stamp and s.strip() and not s.startswith("["):
                line = f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {line}"
            out.append(line)
        return "".join(out)

    def write(self, text):
        self._fh.write(self._format(str(text)))
        return len(text)

    def flush(self):
        self._fh.flush()

    def close(self):
        try:
            self._fh.close()
        except Exception:
            pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
        return False


def get_logger(name, logfile=None, level=logging.INFO):
    """标准 logging 记录器：控制台 + 可选文件（带时间戳与级别）。"""
    logger = logging.getLogger(name)
    logger.setLevel(level)
    if logger.handlers:
        return logger
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s",
                           datefmt="%Y-%m-%d %H:%M:%S")
    sh = logging.StreamHandler()
    sh.setFormatter(fmt)
    logger.addHandler(sh)
    if logfile:
        fh = logging.FileHandler(str(logfile), encoding="utf-8")
        fh.setFormatter(fmt)
        logger.addHandler(fh)
    logger.propagate = False
    return logger
