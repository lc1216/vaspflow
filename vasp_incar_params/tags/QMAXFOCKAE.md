# QMAXFOCKAE

> 来源：[VASP Wiki · QMAXFOCKAE](https://vasp.at/wiki/QMAXFOCKAE)

**说明**：Sets the wave vector at which the local augmentation charges are fitted to restore the all-electron charge density on the plane-wave grid.

| 字段 | 值 |
| --- | --- |
| 标签 | `QMAXFOCKAE` |
| 类型 | [real array] |
| 默认值 | 0 |

## 官方文档

Sets the wave vector at which the local augmentation charges are fitted to restore the all-electron charge density on the plane-wave grid.

---

The fit is part of [shape restoration](https://vasp.at/wiki/Projector-augmented-wave_formalism#Shape_restoration), and [NMAXFOCKAE](https://vasp.at/wiki/NMAXFOCKAE) gives how many wave vectors are used. One value is read per species, in the order of the species in the [POSCAR](https://vasp.at/wiki/POSCAR) file.

The default, 0, is not itself a wave vector but a sentinel meaning *leave the built-in values alone*. As long as it is 0, the fit uses

- 6 Å-1 for `NMAXFOCKAE = 1`, a plane-wave energy of approximately 140 eV,

- 5 and 10 Å-1 for `NMAXFOCKAE = 2`, approximately 95 eV and 380 eV.

A positive value replaces the **first** wave vector. The second is always twice the first and cannot be chosen independently, so with `NMAXFOCKAE = 2` the setting

```
```

fits at 4 and 8 Å-1. With `NMAXFOCKAE = 1` the single wave vector is taken from QMAXFOCKAE directly.

We do not recommend setting these values manually.

### Related tags and articles

[NMAXFOCKAE](https://vasp.at/wiki/NMAXFOCKAE), [LMAXFOCKAE](https://vasp.at/wiki/LMAXFOCKAE), [LMAXFOCK](https://vasp.at/wiki/LMAXFOCK), [LFOCKAEDFT](https://vasp.at/wiki/LFOCKAEDFT), [LFOCKSTD](https://vasp.at/wiki/LFOCKSTD), [Projector-augmented-wave formalism](https://vasp.at/wiki/Projector-augmented-wave_formalism)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22QMAXFOCKAE%22_incategory:%22Howto%22)

### References

---

分类：INCAR tag、Projector-augmented-wave method
