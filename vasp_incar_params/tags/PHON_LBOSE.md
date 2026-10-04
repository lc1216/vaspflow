# PHON LBOSE

> 来源：[VASP Wiki · PHON LBOSE](https://vasp.at/wiki/PHON_LBOSE)

**说明**：Determines whether structures in the sampling are created according to Bose-Einstein or Maxwell-Boltzmann statistics.

| 字段 | 值 |
| --- | --- |
| 标签 | `PHON LBOSE` |
| 类型 | [logical] |
| 默认值 | .TRUE. |

## 官方文档

Determines whether structures in the sampling are created according to Bose-Einstein or Maxwell-Boltzmann statistics.

---


For PHON_LBOSE=*.FALSE.* Maxwell-Boltzmann statistics is used.

For further usage of this tag see: [Electron-phonon interactions from Monte-Carlo sampling](https://vasp.at/wiki/Electron-phonon_interactions_from_Monte-Carlo_sampling).

> **Warning**: This tag does not work together with PHON_NSTRUCT=0.

> **Mind**: This feature is available for VASP >= 6.0.

### Related tags and articles

[Electron-phonon interactions from Monte-Carlo sampling](https://vasp.at/wiki/Electron-phonon_interactions_from_Monte-Carlo_sampling), [PHON_LMC](https://vasp.at/wiki/PHON_LMC), [PHON_NSTRUCT](https://vasp.at/wiki/PHON_NSTRUCT), [PHON_TLIST](https://vasp.at/wiki/PHON_TLIST), [TEBEG](https://vasp.at/wiki/TEBEG)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22PHON_LBOES%22_incategory:%22Examples%22)

---

---

分类：Electron-phonon interactions、INCAR tag、Phonons
