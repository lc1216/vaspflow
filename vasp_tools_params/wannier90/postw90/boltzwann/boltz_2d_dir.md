# boltz_2d_dir

> 来源：[wannier90 · BoltzWann](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#sec:boltz2ddir)

| 字段 | 值 |
| --- | --- |
| 参数 | `boltz_2d_dir` |
| 类型 | character(len=4) |
| 默认值 | no |

## 官方文档

For two-dimensional systems, the direction along which the system is
non-periodic. It can assume the following values: `x` for a 2D system on
the $yz$ plane, `y` for a 2D system on the $xz$ plane, `z` for a 2D
system on the $xy$ plane, or `no` for a 3D system with periodicity along
all three directions.

This value is used when calculating the Seebeck coefficient, where the
electrical conductivity tensor needs to be inverted. If the value is
different from zero, only the relevant $2\times 2$ sub-block of the
electrical conductivity is inverted.

The default value is `no`.
