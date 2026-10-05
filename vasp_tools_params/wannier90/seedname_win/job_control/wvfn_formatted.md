# wvfn_formatted

> 来源：[wannier90 · Job Control](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#characterlen20-wvfn_formatted)

| 字段 | 值 |
| --- | --- |
| 参数 | `wvfn_formatted` |
| 类型 | character(len=20) |
| 默认值 | — |

## 官方文档

If `wvfn_formatted`=`true`, then the wavefunctions will be read from
disk as formatted (ie ASCII) files; otherwise they will be read as
unformatted files. Unformatted is generally preferable as the files will
take less disk space and I/O is significantly faster. However such files
will not be transferable between all machine architectures and formatted
files should be used if transferability is required (i.e., for test
cases).

The default value of this parameter is `false`.
