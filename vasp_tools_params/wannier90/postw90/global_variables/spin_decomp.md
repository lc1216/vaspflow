# spin_decomp

> 来源：[wannier90 · Global variables](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#logical-spin_decomp)

| 字段 | 值 |
| --- | --- |
| 参数 | `spin_decomp` |
| 类型 | logical |
| 默认值 | false |

## 官方文档

If `true`, extra columns are added to some output files (such as
`seedname-dos.dat` for the `dos` module, and analogously for the `berry`
and `BoltzWann` modules).

For the `dos` and `BoltzWann` modules, two further columns are
generated, which contain the decomposition of the required property
(e.g., total or orbital-projected DOS) of a spinor calculation into
up-spin and down-spin parts (relative to the quantization axis defined
by the input variables `spin_axis_polar` and `spin_axis_azimuth`). For
the `berry` module with `berry_task = kubo`, three extra columns are
added to `seedname-jdos.dat`, containing the decomposition of the JDOS
into up $\rightarrow$ up, down $\rightarrow$ down, and spin-flip
transitions. In the same way, six extra columns are added to the data
files `seedname-kubo*.dat` where the complex optical conductivity is
stored.

The file `seedname.spn` must be present at input. Furthermore, if this
variable is set to `true` it requires `num_elec_per_state = 1`.

The default value is `false`.
