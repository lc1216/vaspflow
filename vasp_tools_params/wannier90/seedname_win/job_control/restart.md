# restart

> 来源：[wannier90 · Job Control](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#characterlen20-restart)

| 字段 | 值 |
| --- | --- |
| 参数 | `restart` |
| 类型 | character(len=20) |
| 默认值 | — |

## 官方文档

If `restart` is present the code will attempt to restart the calculation
from the `seedname.chk` file. The value of the parameter determines the
position of the restart

The valid options for this parameter are:

- `default`. Restart from the point at which the check file
    `seedname.chk` was written

- `wannierise`. Restart from the beginning of the wannierise routine

- `plot`. Go directly to the plotting phase

- `transport`. Go directly to the transport routines
