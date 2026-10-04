# KERNEL TRUNCATION/LTRUNCATE

> 来源：[VASP Wiki · KERNEL TRUNCATION/LTRUNCATE](https://vasp.at/wiki/KERNEL_TRUNCATION/LTRUNCATE)

**说明**：Truncates the Coulomb kernel to remove electrostatic interactions along non-periodic dimensions.

| 字段 | 值 |
| --- | --- |
| 标签 | `KERNEL TRUNCATION/LTRUNCATE` |
| 类型 | .True..False. |
| 默认值 | .False. |

## INCAR 用法示例

```text
KERNEL_TRUNCATION {
     LTRUNCATE       = T
     IDIMENSIONALITY = 2
     ISURFACE        = 3
     LCOARSEN        = F
}
```

```text
KERNEL_TRUNCATION {
     LTRUNCATE       = T
     IDIMENSIONALITY = 2
     ISURFACE        = 3
     IPAD            = 1
     FACTOR          = 0.5
}
```

```text
LTRUNCATE       = T
     IDIMENSIONALITY = 2
     ISURFACE        = 3
     LCOARSEN        = F
```

## 官方文档

Truncates the Coulomb kernel to remove [electrostatic interactions](https://vasp.at/wiki/Category:Electrostatics) along non-periodic dimensions.

---


In the simplest implementation of the Coulomb-kernel-truncation method (`KERNEL_TRUNCATION/LCOARSEN = F`), the computational cell provided in the [POSCAR](https://vasp.at/wiki/POSCAR) file is internally padded by an additional vacuum (see [KERNEL_TRUNCATION/IPAD](https://vasp.at/wiki/KERNEL_TRUNCATION/IPAD)). This implies increasing the [FFT-grid sizes](https://vasp.at/wiki/Energy_cutoff_and_FFT_meshes) by a certain factor and thus leads to a significant increase in computational cost.

> **Tip**: Use the `KERNEL_TRUNCATION/LCOARSEN = T` to avoid the increased FFT-grid sizes.

> **Mind**: • KERNEL_TRUNCATION/LTRUNCATE acts as a "super-tag", i.e. unless this tag is switched on further options in KERNEL_TRUNCATION will be ignored. • This tag is only available as of VASP.6.5.0.

Detailed information about the setting are documented on respective related tags.

> **Warning**: When padding is used, the vaccum is added on the edges of the cell, therefore it is very important there are no atoms on the cell boundary in the non-periodic direction. We recommend centering the motif in the simulation box. If you encounter problems using Coulomb truncation with padding, try the same calculations without padding (see examples bellow).

### Example

```
KERNEL_TRUNCATION {
     LTRUNCATE       = T
     IDIMENSIONALITY = 2
     ISURFACE        = 3
     LCOARSEN        = F
}
```

In this case, we pad the cell along the surface normal direction.
The Coulomb interaction is truncated beyond the boundaries of the cell along this direction.

```
KERNEL_TRUNCATION {
     LTRUNCATE       = T
     IDIMENSIONALITY = 2
     ISURFACE        = 3
     IPAD            = 1
     FACTOR          = 0.5
}
```

This setup corresponds to truncating the Coulomb interaction along the surface normal direction (say, along z) for a [2D material](https://vasp.at/wiki/2D_material), using no vacuum padding and a truncation length of z/2. In this case, half of the simulation box is effectively unused and will produce a potential that is not desired.
However, the algorithm is much simpler.
We recommend this configuration for debugging purposes.

### Related tags and articles

[KERNEL_TRUNCATION/LCOARSEN](https://vasp.at/wiki/KERNEL_TRUNCATION/LCOARSEN),
[KERNEL_TRUNCATION/IDIMENSIONALITY](https://vasp.at/wiki/KERNEL_TRUNCATION/IDIMENSIONALITY),
[KERNEL_TRUNCATION/ISURFACE](https://vasp.at/wiki/KERNEL_TRUNCATION/ISURFACE),
[KERNEL_TRUNCATION/FACTOR](https://vasp.at/wiki/KERNEL_TRUNCATION/FACTOR),
[KERNEL_TRUNCATION/IPAD](https://vasp.at/wiki/KERNEL_TRUNCATION/IPAD)

### References

- [↑](https://vasp.at/wiki/#cite_ref-vijay:prb:2025_1-0) [S. Vijay, M. Schlipf, H. Miranda, F. Karsai, M. Kaltak, M. Marsman, and G. Kresse, *Efficient periodic density functional theory calculations of charged molecules and surfaces using Coulomb kernel truncation*, Phys. Rev. B **112**, 045409 (2025).](https://doi.org/10.1103/cd6s-cdkf)

- [↑](https://vasp.at/wiki/#cite_ref-rozzi:prb:2006_2-0) [C. A. Rozzi, D. Varsano, A. Marini, E. K. Gross, A. J. Rubio, Phys. Rev. B **73**, 20511 (2006).](https://doi.org/10.1103/PhysRevB.73.205119)

- [↑](https://vasp.at/wiki/#cite_ref-sohier:prb:2017_3-0) [T. Sohier, M. Calandra, and F. Mauri, Phys. Rev. B 96, 75448 (2017).](https://doi.org/10.1103/PhysRevB.96.075448)

---

分类：2D materials、Electrostatics、INCAR tag
