# LCHARGH5

> 来源：[VASP Wiki · LCHARGH5](https://vasp.at/wiki/LCHARGH5)

**说明**：Determines whether the charge densities are written to.

| 字段 | 值 |
| --- | --- |
| 标签 | `LCHARGH5` |
| 类型 | [logical] |
| 默认值 | LH5 |

## 官方文档

Determines whether the charge densities are written to [vaspwave.h5](https://vasp.at/wiki/Vaspwave.h5).

---

In most case it is enough to set [LH5](https://vasp.at/wiki/LH5) and/or [LCHARG](https://vasp.at/wiki/LCHARG) with the following exception: Explicitly set

```
 LH5=False
```

in order to get the charge density to the [vaspwave.h5](https://vasp.at/wiki/Vaspwave.h5) for plotting with [py4vasp](https://vasp.at/py4vasp/latest/index.html) while running a calculation where restart information (wave functions, etc) is written to legacy files ([WAVECAR](https://vasp.at/wiki/WAVECAR)).

> **Mind**: LCHARGH5 is available as of VASP version 6.0

### Related tags and articles

[Restart and output files cheat sheet](https://vasp.at/wiki/Restart_and_output_files_cheat_sheet)

[LWAVE](https://vasp.at/wiki/LWAVE), [LWAVEH5](https://vasp.at/wiki/LWAVEH5), [LCHARG](https://vasp.at/wiki/LCHARG), [LH5](https://vasp.at/wiki/LH5)

---

分类：Charge density、INCAR tag
