# spn_formatted

> 来源：[wannier90 · Global variables](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#logical-spn_formatted)

| 字段 | 值 |
| --- | --- |
| 参数 | `spn_formatted` |
| 类型 | logical |
| 默认值 | false |

## 官方文档

If `spn_formatted`=`true`, then the spin matrix elements will be read
from disk as formatted (ie ASCII) files; otherwise they will be read as
unformatted files. Unformatted is generally preferable as the files will
take less disk space and I/O is significantly faster. However such files
will not be transferable between all machine architectures and formatted
files should be used if transferability is required (i.e., for test
cases).

The default value is `false`.
