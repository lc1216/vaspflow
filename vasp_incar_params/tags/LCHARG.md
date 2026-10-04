# LCHARG

> 来源：[VASP Wiki · LCHARG](https://vasp.at/wiki/LCHARG)

**说明**：Determines whether the charge density is written.

| 字段 | 值 |
| --- | --- |
| 标签 | `LCHARG` |
| 类型 | [logical] |
| 默认值 | .True. |

## 官方文档

Determines whether the charge density is written.

---

If [LH5](https://vasp.at/wiki/LH5) = T , the charge density is instead written to [vaspwave.h5](https://vasp.at/wiki/Vaspwave.h5).

> **Mind**: For VASP version 6.0 to 6.4.2 the default for LCHARG = .NOT.LH5

### Related tags and articles

[Restart and output files cheat sheet](https://vasp.at/wiki/Restart_and_output_files_cheat_sheet)

[LWAVE](https://vasp.at/wiki/LWAVE), [LCHARGH5](https://vasp.at/wiki/LCHARGH5), [LH5](https://vasp.at/wiki/LH5), [LTAU](https://vasp.at/wiki/LTAU)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22LCHARG%22_incategory:%22Howto%22)

---

分类：Charge density、INCAR tag
