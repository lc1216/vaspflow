# transport

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#logical-transport)

| 字段 | 值 |
| --- | --- |
| 参数 | `transport` |
| 类型 | logical |
| 默认值 | — |

## 官方文档

If `transport = true`, then the code will calculate quantum
conductance and density of states of a one-dimensional system. The
results will be written to files `seedname_qc.dat` and
`seedname_dos.dat`, respectively. Since both quantities are a function
of energy, they will be evaluated from `tran_win_min` to `tran_win_max`
with an interval of `tran_energy_step`.

The default value of this parameter is `false`.
