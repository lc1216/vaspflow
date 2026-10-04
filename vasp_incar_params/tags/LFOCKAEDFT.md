# LFOCKAEDFT

> 来源：[VASP Wiki · LFOCKAEDFT](https://vasp.at/wiki/LFOCKAEDFT)

**说明**：Use the same charge augmentation for the Hartree and DFT exchange-correlation part as is used in the Fock exchange and the many-body methods beyond DFT, such as RPA and MP2.

| 字段 | 值 |
| --- | --- |
| 标签 | `LFOCKAEDFT` |
| 类型 | [logical] |
| 默认值 | False most calculations = True optimized-potential methods with shape restoration active |
| 默认值条件 | most calculations → True |

## 官方文档

Use the same charge augmentation for the Hartree and DFT exchange-correlation part as is used in the Fock exchange and
the many-body methods beyond DFT, such as RPA and MP2.

---

LFOCKAEDFT should be set only in exceptional cases. The Hartree as well
as the DFT part are usually calculated very accurately using the one-center
PAW spheres. Restoring the all-electron charge accurately on the plane-wave
grid potentially adds noise, but should not change the results (relative energies,
forces etc.).

That augmentation is [shape restoration](https://vasp.at/wiki/Projector-augmented-wave_formalism#Shape_restoration), controlled by [LMAXFOCKAE](https://vasp.at/wiki/LMAXFOCKAE) and [NMAXFOCKAE](https://vasp.at/wiki/NMAXFOCKAE).

### Related tags and articles

[LMAXFOCKAE](https://vasp.at/wiki/LMAXFOCKAE),
[NMAXFOCKAE](https://vasp.at/wiki/NMAXFOCKAE),
[QMAXFOCKAE](https://vasp.at/wiki/QMAXFOCKAE), [Projector-augmented-wave formalism](https://vasp.at/wiki/Projector-augmented-wave_formalism)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22LFOCKAEDFT%22_incategory:%22Howto%22)

### References

---

分类：Exchange-correlation functionals、GW、Hybrid functionals、INCAR tag、Many-body perturbation theory
