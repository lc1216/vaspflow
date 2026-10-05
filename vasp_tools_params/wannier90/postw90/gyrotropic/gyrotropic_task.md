# gyrotropic_task

> 来源：[wannier90 · Gyrotropic](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#characterlen120-gyrotropic_task)

| 字段 | 值 |
| --- | --- |
| 参数 | `gyrotropic_task` |
| 类型 | character(len=120) |
| 默认值 | No default |

## 官方文档

The quantity to compute when `gyrotropic=true`

May contain one or more of the following valid options (note that each
option starts with a '-'):

- `-D0` The Berry-curvature dipole tensor (dimensionless)

Output file: `seedname-gyrotropic-D.dat` ( see Sec.
output data format for file format description)

- `-Dw` The finite-frequency Berry-curvature dipole tensor
    (dimensionless)

Output file: `seedname-gyrotropic-tildeD.dat` ( see Sec.
output data format for file format description)

- `-C` The ohmic conductivity tensor (Ampere/cm)

Output file: `seedname-gyrotropic-C.dat` ( see Sec.
output data format for file format description)

- `-K` The orbital contribution to the kME tensor (Ampere)

Output file: `seedname-gyrotropic-K_orb.dat` ( see Sec.
output data format for file format description)

-
`-spin` : if this task is present, compute also the spin
    contribution.

Output file: `seedname-gyrotropic-K_spin.dat`

- `-NOA` The orbital contribution to the NOA (Å)

Output file: `seedname-gyrotropic-NOA_orb.dat` ( see Sec.
output data format for file format description)

-
`-spin` : if this task is present, compute also the spin
    contribution.

Output file: `seedname-gyrotropic-NOA_spin.dat`

- `-dos` the density of states

Output file:
`seedname-gyrotropic-DOS.dat`. First column - energy (eV), second
column - DOS ($1/(\mathrm{eV}\times\mathring{A}^3)$)

There is no default value.
