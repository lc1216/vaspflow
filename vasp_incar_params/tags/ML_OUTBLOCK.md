# ML OUTBLOCK

> 来源：[VASP Wiki · ML OUTBLOCK](https://vasp.at/wiki/ML_OUTBLOCK)

**说明**：Output distance in number of steps for molecular-dynamics simulations with machine-learned force fields in prediction-only mode ().

| 字段 | 值 |
| --- | --- |
| 标签 | `ML OUTBLOCK` |
| 类型 | [integer] |
| 默认值 | 1 if 0<= VCAIMAGES <=1 and ML_LMLFF =.FALSE. in one of the two images = 10 else |
| 默认值条件 | if 0<<1 and.FALSE. in one of the two images → 10 |

## 官方文档

Output distance in number of steps for molecular-dynamics simulations with machine-learned force fields in prediction-only mode (`ML_MODE = run`).

> **Important**: This tag is only available as of VASP.6.4.0. Unfortunately, the implementation of this feature was incomplete before VASP.6.4.3. In VASP versions prior to 6.4.3 there was still substantial remaining per-time-step output, in particular in vasprun.xml and vaspout.h5 (see table below). If possible, please use VASP.6.4.3 or higher for production runs with potentially large file output.

---


In order to further increase the efficiency, calculation and output of pair-correlation functions can be completely switched off by setting `ML_OUTPUT_MODE = 0`.

> **Warning**: This tag will potentially override defaults and INCAR values of NBLOCK! NBLOCK will be automatically set to the maximum of ML_OUTBLOCK and NBLOCK.

 A comparison of the effects of [NBLOCK](https://vasp.at/wiki/NBLOCK) and ML_OUTBLOCK on the output frequency of different files/properties is given in the following table. Here, "yes" means the output will only be written in the interval in time steps given by the tag value. On the other hand, "no" indicates that the output will be written every time step regardless of the tag value.

| Output file/property | NBLOCK | ML_OUTBLOCK |  |
| --- | --- | --- | --- |
|  |  | ≤ 6.4.2 | ≥ 6.4.3 |
| screen output | no | yes | yes |
| OSZICAR | no | yes | yes |
| OUTCAR |  |  |  |
| ↳ energies and time | no | no | yes |
| ↳ forces and stress | yes | yes | yes |
| CONTCAR | no | yes | yes |
| XDATCAR | yes | yes | yes |
| PCDAT (1) | yes | yes | yes |
| REPORT | yes | yes | yes |
| ML_LOGFILE | no | yes | yes |
| ML_HEAT | no | no | yes |
| ML_EATOM | no | no | yes |
| vasprun.xml |  |  |  |
| ↳ energy | no | no | yes |
| ↳ forces (1) | no | no | yes |
| ↳ stress (1) | no | no | yes |
| ↳ structure (1) | no | no | yes |
| ↳ time | no | no | yes |
| vaspout.h5 |  |  |  |
| ↳ energies | no | no(2) | yes |
| ↳ forces | no | no(2) | yes |
| ↳ stress | no | no(2) | yes |
| ↳ position_ions | yes | yes | yes |
| ↳ lattice_vectors | yes | yes | yes |
| ↳ ion_velocities | yes | yes | yes |
| ↳ pair_correlation (1) | yes | yes | yes |

(1) `ML_OUTPUT_MODE = 0` can disable output completely

(2) Zeros are written for intermediate steps

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_MODE](https://vasp.at/wiki/ML_MODE), [ML_LFAST](https://vasp.at/wiki/ML_LFAST), [ML_ESTBLOCK](https://vasp.at/wiki/ML_ESTBLOCK), [ML_OUTPUT_MODE](https://vasp.at/wiki/ML_OUTPUT_MODE), [NBLOCK](https://vasp.at/wiki/NBLOCK)

---

---

分类：INCAR tag、Machine-learned force fields
