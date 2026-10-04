# VELOCITY

> 来源：[VASP Wiki · VELOCITY](https://vasp.at/wiki/VELOCITY)

**说明**：Determines whether the ionic velocities are written to the file during an MD run.

| 字段 | 值 |
| --- | --- |
| 标签 | `VELOCITY` |
| 类型 | [logical] |
| 默认值 | .false. |

## 官方文档

Determines whether the ionic velocities are written to the [vaspout.h5](https://vasp.at/wiki/Vaspout.h5) file during an [MD run](https://vasp.at/wiki/Molecular-dynamics_calculations).

> **Mind**: This tag is only available as of VASP.6.4.0.

---

You can use [py4vasp](https://vasp.at/py4vasp/latest/calculation/velocity/) to read the velocities into a Python dictionary

```
from py4vasp import calculation
calculation.velocity.read()
```

or to visualize the velocity in the crystal structure

```
from py4vasp import calculation
calculation.velocity.plot()
```

### Related tags and articles

[Sampling phonon spectra from molecular-dynamics simulations](https://vasp.at/wiki/Sampling_phonon_spectra_from_molecular-dynamics_simulations)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22VELOCITY%22_incategory:%22Howto%22)

---

分类：INCAR tag、Molecular dynamics
