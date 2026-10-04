# LMAXPAW

> 来源：[VASP Wiki · LMAXPAW](https://vasp.at/wiki/LMAXPAW)

**说明**：The maximum l-quantum number for the evaluation of the one-center terms on the radial grids in the PAW method.

| 字段 | 值 |
| --- | --- |
| 标签 | `LMAXPAW` |
| 类型 | [integer] |
| 默认值 | 2 l max , where l max is the maximum angular quantum number of the PAW partial waves in the POTCAR file. |

## 官方文档

The maximum *l*-quantum number for the evaluation of the one-center terms on the radial grids in the [PAW method](https://vasp.at/wiki/PAW_method).

---

Useful settings for LMAXPAW are for instance:

```
```

In this case, only spherical terms are evaluated on the radial grid. This does not mean that aspherical terms are totally neglected, because the compensation charges are always expanded up to 2*l* max  on the plane wave grid.

```
LMAXPAW=-1
```

For `LMAXPAW = -1`, no one-center correction terms are evaluated on the radial support grid, which effectively means that the behavior of US-PP's is recovered with PAW input datasets. Usually, this allows for somewhat faster calculations, and this switch might be of interest for relaxations and molecular dynamics runs. Energies should be evaluated with the default setting for LMAXPAW. For spinpolarized calculations, results using LMAXPAW=-1 might differ significantly from conventional PAW calculations, hence the use of `LMAXPAW = -1`  is not recommended for magnetic materials, spin-polarized molecules or atoms.

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LMAXPAW%22_incategory:%22Examples%22)

---

分类：INCAR tag、Projector-augmented-wave method
