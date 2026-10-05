# fermi_energy_min

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#realkinddp-fermi_energy_min)

| 字段 | 值 |
| --- | --- |
| 参数 | `fermi_energy_min` |
| 类型 | real(kind=dp) |
| 默认值 | No default |

## 官方文档

Instead of specifyfing a single Fermi energy, it is possible to scan the
Fermi level over a range of values, and recompute certain quantities for
each $\varepsilon_F$. This is the minimum value in the range (in
eV).

Note

Scanning the Fermi level is currently supported only by the
`postw90` module `berry`, for `berry_task=ahc,morb`. For all other
functionalities that require a knowledge of $\varepsilon_F$, use
`fermi_energy` instead.

There is no default value.
