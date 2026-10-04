# LADDER

> 来源：[VASP Wiki · LADDER](https://vasp.at/wiki/LADDER)

**说明**：Controls whether the ladder diagrams are included in the calculation. Note that the default for and therefore LADDER is somewhat convoluted; so better to always double-check the file whether VASP behaves as expected. Generally, VASP will select ladder diagrams whenever this seems reasonable. …

| 字段 | 值 |
| --- | --- |
| 标签 | `LADDER` |
| 类型 | [logical] |
| 默认值 | .NOT. LRPA |

## 官方文档

Controls whether the ladder diagrams are included in the [BSE](https://vasp.at/wiki/BSE) calculation. Note that the default for [LRPA](https://vasp.at/wiki/LRPA) and therefore LADDER is somewhat convoluted; so better to always double-check the [OUTCAR](https://vasp.at/wiki/OUTCAR) file whether VASP behaves as expected. Generally, VASP will select ladder diagrams whenever this seems reasonable. This is for instance the case for [ALGO](https://vasp.at/wiki/ALGO)="BSE" or "TDHF" calculations.

---

If [LHARTREE](https://vasp.at/wiki/LHARTREE)=*.FALSE.*, the Hartree diagrams or bubble diagrams are not included. The following table summarizes all possible combinations:

| LHARTREE | LADDER |  |
| --- | --- | --- |
| .TRUE. | .TRUE. | full BSE / TDHF |
| .FALSE. | .TRUE. | only excitonic effects (ladders) |
| .TRUE. | .FALSE. | random phase approximation (rings = bubbles only) |
| .FALSE. | .FALSE. | independent particle picture |

The last combination can be useful for sanity checks: the results must be identical to the results obtained using
[LOPTICS](https://vasp.at/wiki/LOPTICS)=*.TRUE.* in the preceding calculations. If this is not the case, it usually implies that the one-electron
energies have been updated in the [WAVECAR](https://vasp.at/wiki/WAVECAR) file, or that the  [WAVEDER](https://vasp.at/wiki/WAVEDER) file is not properly set up. The end of [BSE](https://vasp.at/wiki/BSE) explains how to recalculate
the [WAVEDER](https://vasp.at/wiki/WAVEDER) file from an existing [WAVECAR](https://vasp.at/wiki/WAVECAR) file.

### Related tags and articles

[LHARTREE](https://vasp.at/wiki/LHARTREE),
[LOPTICS](https://vasp.at/wiki/LOPTICS),

[BSE calculations](https://vasp.at/wiki/BSE_calculations)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22LADDER%22_incategory:%22Howto%22)

---

---

分类：Bethe-Salpeter equations、INCAR tag、Many-body perturbation theory
