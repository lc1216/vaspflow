# LHARTREE

> 来源：[VASP Wiki · LHARTREE](https://vasp.at/wiki/LHARTREE)

**说明**：Controls whether the bubble diagrams are included in the calculation.

| 字段 | 值 |
| --- | --- |
| 标签 | `LHARTREE` |
| 类型 | [logical] |
| 默认值 | .TRUE. |

## 官方文档

Controls whether the bubble diagrams are included in the [BSE](https://vasp.at/wiki/BSE) calculation.

---

[LADDER](https://vasp.at/wiki/LADDER) is used together with LHARTREE. If [LADDER](https://vasp.at/wiki/LADDER)=*.FALSE.*, the ladder diagrams, i.e., the exchange terms related to ${ W }$ or the screened exchange, are not included.

| LHARTREE | LADDER |  |
| --- | --- | --- |
| .TRUE. | .TRUE. | full BSE / TDHF |
| .FALSE. | .TRUE. | only excitonic effects (ladders) |
| .TRUE. | .FALSE. | random phase approximation (rings = bubbles only) |
| .FALSE. | .FALSE. | independent particle picture |

The last combination can be useful for sanity checks: the results must be identical to the results obtained using
[LOPTICS](https://vasp.at/wiki/LOPTICS)=*.TRUE.* in the preceding calculations. If this is not the case, it usually implies that the one-electron
energies have been updated in the [WAVECAR](https://vasp.at/wiki/WAVECAR) file, or that the  [WAVEDER](https://vasp.at/wiki/WAVEDER) file is not properly set up. The end of [BSE](https://vasp.at/wiki/BSE_calculations) explains how to recalculate the [WAVEDER](https://vasp.at/wiki/WAVEDER) file from an existing [WAVECAR](https://vasp.at/wiki/WAVECAR) file.

### Related tags and articles

[LADDER](https://vasp.at/wiki/LADDER),
[LOPTICS](https://vasp.at/wiki/LOPTICS),
[BSE calculations](https://vasp.at/wiki/BSE_calculations)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22LHARTREE%22_incategory:%22Howto%22)

---

---

分类：Bethe-Salpeter equations、INCAR tag、Many-body perturbation theory
