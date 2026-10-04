# NOMEGA DUMP

> 来源：[VASP Wiki · NOMEGA DUMP](https://vasp.at/wiki/NOMEGA_DUMP)

**说明**：selects the imaginary frequency point of screened potential in low-scaling GW calculations that is written to file.

| 字段 | 值 |
| --- | --- |
| 标签 | `NOMEGA DUMP` |
| 类型 | [integer] |
| 默认值 | -1 Warning: Available as of version 6.3.2. |

## 官方文档

NOMEGA_DUMP selects the imaginary frequency point of screened potential in [low-scaling GW calculations](https://vasp.at/wiki/Practical_guide_to_GW_calculations#Low_scaling_GW_algorithms) that is written to file.

> **Mind**: This tag can be used to obtain WFULLxxxx.tmp for BSE calculations.

---

NOMEGA_DUMP selects the imaginary frequency point of the screened Coulomb kernel that is written to [WFULLxxxx.tmp](https://vasp.at/wiki/WFULLxxxx.tmp) in [low-scaling GW calculations](https://vasp.at/wiki/Practical_guide_to_GW_calculations#Low_scaling_GW_algorithms).
If set to 0, [WFULLxxxx.tmp](https://vasp.at/wiki/WFULLxxxx.tmp) contains the screened Coulomb interaction W at ${ \omega=0 }$.
For positive values, these files contain the screened Coulomb interaction at the corresponding imaginary frequency point.
For negative values, [WFULLxxxx.tmp](https://vasp.at/wiki/WFULLxxxx.tmp) is not written.

### Related tags and articles

[ALGO](https://vasp.at/wiki/ALGO),
[NOMEGA](https://vasp.at/wiki/NOMEGA)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NOMEGA_DUMP%22_incategory:%22Examples%22)

---

---

分类：Bethe-Salpeter equations、Constrained-random-phase approximation、GW、INCAR tag、Low-scaling GW and RPA、Many-body perturbation theory
