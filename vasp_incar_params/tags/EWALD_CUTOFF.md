# EWALD CUTOFF

> 来源：[VASP Wiki · EWALD CUTOFF](https://vasp.at/wiki/EWALD_CUTOFF)

**说明**：sets the unified cutoff radius for the Ewald summation of the electrostatic interaction. It controls both the number of cells that contribute (in real space) as well as the number of G-vectors that are considered (in reciprocal space).

| 字段 | 值 |
| --- | --- |
| 标签 | `EWALD CUTOFF` |
| 类型 | [real] |
| 默认值 | 4.0 |

## 官方文档

EWALD_CUTOFF sets the unified cutoff radius for the Ewald summation of the electrostatic interaction. It controls both the number of cells that contribute (in real space) as well as the number of G-vectors that are considered (in reciprocal space).

---

The default value of EWALD_CUTOFF is a safe choice in nearly all cases.
For bulk systems, increasing it will not change the total energy by more than a few $\mu$eV.

For surface calculations with large cells and thick vacuum regions, however, some necessary G-vectors may be cut off for the default value of EWALD_CUTOFF, and variations in total energy might increase to the order of 10 meV.
This can spoil convergence with respect to the number of layers or the size of the vacuum for weakly bound surfaces.


> **Mind**: Available as of VASP 6.6.0

### Related tags and articles

[2D materials](https://vasp.at/wiki/Category:2D_materials),
[electrostatics](https://vasp.at/wiki/Category:Electrostatics)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22EWALD_CUTOFF%22_incategory:%22HowTo%22)

---

分类：INCAR tag
