# ML OUTPUT MODE

> 来源：[VASP Wiki · ML OUTPUT MODE](https://vasp.at/wiki/ML_OUTPUT_MODE)

**说明**：This tag allows to disable certain file output which helps to increase performance in molecular-dynamics simulations with machine-learned force fields in prediction-only mode ().

| 字段 | 值 |
| --- | --- |
| 标签 | `ML OUTPUT MODE` |
| 类型 | — |
| 默认值 | 0 if ML_MODE = run = 1 else |
| 默认值条件 | if → 1 |

## 官方文档

This tag allows to disable certain file output which helps to increase performance in molecular-dynamics simulations with machine-learned force fields in prediction-only mode (`ML_MODE = run`).

> **Mind**: This tag is only available as of VASP.6.4.0.

---

This tag is useful in combination with [ML_OUTBLOCK](https://vasp.at/wiki/ML_OUTBLOCK) to further reduce per-time-step calculations and file output. The following options exist for this tag:


- `ML_OUTPUT_MODE = 0`: **Reduced file output mode**, in contrast to normal operation the following changes apply:

- Pair-correlation functions are not computed.

- No output to [PCDAT](https://vasp.at/wiki/PCDAT) file.

- No `pair_correlation` output section in [vaspout.h5](https://vasp.at/wiki/Vaspout.h5).

- No `structure`, `varray name="forces"` and `varray name="stress"` output sections in [vasprun.xml](https://vasp.at/wiki/Vasprun.xml).

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_MODE](https://vasp.at/wiki/ML_MODE), [ML_LFAST](https://vasp.at/wiki/ML_LFAST), [ML_IERR](https://vasp.at/wiki/ML_IERR), [ML_OUTBLOCK](https://vasp.at/wiki/ML_OUTBLOCK)

---

---

分类：INCAR tag、Machine-learned force fields
