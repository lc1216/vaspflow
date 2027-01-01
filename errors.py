# -*- coding: utf-8 -*-
"""统一库级错误类型。

库模块遇到不可恢复的错误时抛出 VaspflowError，由 CLI 入口统一转为退出码，
而不是在任意深度直接调用 sys.exit()。该类继承 SystemExit 以保持既有调用方
（例如批量守护循环里的 ``except SystemExit``）的语义兼容，同时携带可读消息。
"""


class VaspflowError(SystemExit):
    """可被宿主捕获的工作流错误，CLI 默认以退出码 1 结束。"""

    def __init__(self, message: str = "", code: int = 1):
        super().__init__(code)
        self.message = message

    def __str__(self) -> str:
        return self.message
