# PHON NSTRUCT

> 来源：[VASP Wiki · PHON NSTRUCT](https://vasp.at/wiki/PHON_NSTRUCT)

**说明**：Sets the number of structures for electron-phonon interactions from Monte-Carlo (MC) sampling.

| 字段 | 值 |
| --- | --- |
| 标签 | `PHON NSTRUCT` |
| 类型 | [integer] |
| 默认值 | none |

## 官方文档

Sets the number of structures for electron-phonon interactions from Monte-Carlo (MC) sampling.

---


For PHON_NSTRUCT=0 the ZG configuration[[1]](https://vasp.at/wiki/#cite_note-zacharias:prb:2016-1) (one-shot) method is executed.

For PHON_NSTRUCT>0 that many MC structures are prepared.

For further usage of this tag see: [Electron-phonon interactions from Monte-Carlo sampling](https://vasp.at/wiki/Electron-phonon_interactions_from_Monte-Carlo_sampling).

> **Mind**: This feature is available for VASP >= 6.0.

### Related tags and articles

[Electron-phonon interactions from Monte-Carlo sampling](https://vasp.at/wiki/Electron-phonon_interactions_from_Monte-Carlo_sampling), [PHON_LMC](https://vasp.at/wiki/PHON_LMC), [PHON_LBOSE](https://vasp.at/wiki/PHON_LBOSE), [PHON_TLIST](https://vasp.at/wiki/PHON_TLIST), [TEBEG](https://vasp.at/wiki/TEBEG)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22PHON_NSTRUCT%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-zacharias:prb:2016_1-0) [M. Zacharias and F. Giustino, Phys. Rev. B **94**, 075125 (2016).](https://doi.org/10.1103/PhysRevB.94.075125)

---

---

分类：Electron-phonon interactions、INCAR tag、Phonons
