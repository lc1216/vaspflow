# fermi_energy

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#realkinddp-fermi_energy)

| 字段 | 值 |
| --- | --- |
| 参数 | `fermi_energy` |
| 类型 | real(kind=dp) |
| 默认值 | 0 |

## 官方文档

The Fermi energy in eV.
If `fermi_energy` is specified, `fermi_energy_min`, `fermi_energy_max`,
and `fermi_energy_step` should not be specified, and vice-versa.

The default value is 0.0

- For Fermi surface:
    This parameter is written into the bxsf file.

- For transport:
    The energy axis of the quantum conductance and
    density of states data will be shifted rigidly by this amount.
