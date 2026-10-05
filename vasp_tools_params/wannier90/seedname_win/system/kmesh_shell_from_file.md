# kmesh_shell_from_file

> 来源：[wannier90 · System](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#logical-kmesh_shell_from_file)

| 字段 | 值 |
| --- | --- |
| 参数 | `kmesh_shell_from_file` |
| 类型 | logical |
| 默认值 | — |

## 官方文档

If set to `.true.`, the b-vectors of each shell, and their grouping into
shells, are read from the file `seedname.kshell` (see
Section `seedname.kshell`) rather than being
determined automatically. This is useful when the automatic search
fails, which typically happens when the k-point mesh has accidentally
degenerate shells of neighbours. The weights $w_s$ are then computed
from the shells given in the file, one weight per shell.

The default value is `.false.`.
