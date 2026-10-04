# LWAVE

> 来源：[VASP Wiki · LWAVE](https://vasp.at/wiki/LWAVE)

**说明**：Determines whether the wavefunctions are written at the end of a run.

| 字段 | 值 |
| --- | --- |
| 标签 | `LWAVE` |
| 类型 | [logical] |
| 默认值 | .TRUE. |

## 官方文档

Determines whether the wavefunctions are written at the end of a run.

---

The wavefunctions are written to the [WAVECAR](https://vasp.at/wiki/WAVECAR) file by default. If `LH5 = T`, the wavefunctions are written to the [vaspwave.h5](https://vasp.at/wiki/Vaspwave.h5) instead.

### Related tags and articles

[Restart and output files cheat sheet](https://vasp.at/wiki/Restart_and_output_files_cheat_sheet)

[WAVECAR](https://vasp.at/wiki/WAVECAR), [LH5](https://vasp.at/wiki/LH5), [vaspwave.h5](https://vasp.at/wiki/Vaspwave.h5), [LCHARG](https://vasp.at/wiki/LCHARG)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22LWAVE%22_incategory:%22HowTo%22)

---

分类：Electronic minimization、INCAR tag、Projector-augmented-wave method
