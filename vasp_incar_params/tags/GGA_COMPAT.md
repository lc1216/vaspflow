# GGA COMPAT

> 来源：[VASP Wiki · GGA COMPAT](https://vasp.at/wiki/GGA_COMPAT)

**说明**：If set to .FALSE., this tag restores the full lattice symmetry for gradient-corrected functionals.

| 字段 | 值 |
| --- | --- |
| 标签 | `GGA COMPAT` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .TRUE. |

## INCAR 用法示例

```text
GGA_COMPAT = .FALSE.
```

## 官方文档

---

[GGA](https://vasp.at/wiki/GGA) and [METAGGA](https://vasp.at/wiki/METAGGA) functionals might break the symmetry of
the Bravais lattice slightly for cells that are not primitive cubic cells.
The origin of this problem is subtle and relates to the fact that the gradient field breaks the lattice symmetry for noncubic lattices. This can be fixed by setting

```
GGA_COMPAT = .FALSE.
```

to apply a spherical cutoff to the gradient field. In other words, the gradient field, as well as the charge density are set to zero for all reciprocal lattice vectors ${ \mathbf{G} }$ that exceed a certain cutoff length
${ \mathbf{G}_{cut} }$ before calculating the exchange-correlation energy and potential.
The cutoff ${ \mathbf{G}_{cut} }$ is determined automatically so that the cutoff sphere is fully inscribed in the parallelepiped defined by the FFT grid in reciprocal space.

> **Mind**: For compatibility reasons with older versions of VASP, the default is GGA_COMPAT=.TRUE. However, setting the tag usually changes the energy only in the sub-meV energy range (0.1 meV), and for most results the setting of GGA_COMPAT is insignificant. The most important exception is for the calculation of magnetic anisotropy, for which we strongly recommend GGA_COMPAT=.FALSE.

### Related tags and articles

[GGA](https://vasp.at/wiki/GGA),
[METAGGA](https://vasp.at/wiki/METAGGA)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22GGA_COMPAT%22_incategory:%22Examples%22)

---

---

分类：Exchange-correlation functionals、INCAR tag、Symmetry
