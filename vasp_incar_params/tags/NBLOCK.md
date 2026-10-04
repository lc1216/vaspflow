# NBLOCK

> 来源：[VASP Wiki · NBLOCK](https://vasp.at/wiki/NBLOCK)

**说明**：After ionic steps the pair-correlation function and the DOS are calculated and the ionic configuration is written to the -file.

| 字段 | 值 |
| --- | --- |
| 标签 | `NBLOCK` |
| 类型 | [integer] |
| 默认值 | 1 |

## 官方文档

After NBLOCK ionic steps the pair-correlation function and the DOS are calculated
and the ionic configuration is written to the [XDATCAR](https://vasp.at/wiki/XDATCAR)-file.

---

It is recommended to leave  NBLOCK to 1, since the computational overhead to determine the DOS and pair correlation function is minimal. Only for  molecular dynamics simulations with many 1000 steps or when using machine-learned force fields, it might be expedient to increase NBLOCK to say 10 or even 100, to avoid large [XDATCAR](https://vasp.at/wiki/XDATCAR)-files and the evaluation of the pair correlation function at every step.

> **Tip**: If machine-learned force fields are used in prediction-only mode (`ML_MODE = run`) prefer to use the ML_OUTBLOCK tag instead of NBLOCK to control the output frequency.

In addition

- NBLOCK controls how often the kinetic energy is scaled if `SMASS = -1`.

- After `KBLOCK * NBLOCK` ionic steps the averaged pair correlation function and DOS are written to the files [PCDAT](https://vasp.at/wiki/PCDAT)  and [DOSCAR](https://vasp.at/wiki/DOSCAR). The internal accumulators are reset, and after another `KBLOCK * NBLOCK` steps the new averaged quantities are written out.

> **Warning**: The product of KBLOCK and NBLOCK should not be larger than the number of steps NSW. If `KBLOCK * NBLOCK > NSW` before starting the main ion loop then KBLOCK is automatically reset to 1. Next, if the same conditions is still true, NBLOCK is reset to NSW. Also, mind that NBLOCK will be at minimum ML_OUTBLOCK in MLFF prediction-only MD runs.

### Related tags and articles

[PCDAT](https://vasp.at/wiki/PCDAT), [DOSCAR](https://vasp.at/wiki/DOSCAR), [XDATCAR](https://vasp.at/wiki/XDATCAR), [KBLOCK](https://vasp.at/wiki/KBLOCK), [ML_OUTBLOCK](https://vasp.at/wiki/ML_OUTBLOCK)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NBLOCK%22_incategory:%22Examples%22)

---

分类：INCAR tag、Molecular dynamics、Performance
