# INCREM

> 来源：[VASP Wiki · INCREM](https://vasp.at/wiki/INCREM)

**说明**：controls the transformation velocity in the slow-growth approach (in case VASP was compiled with -Dtbdyn).

| 字段 | 值 |
| --- | --- |
| 标签 | `INCREM` |
| 类型 | [real array] |
| 默认值 | 0 |

## 官方文档

INCREM controls the transformation velocity in the slow-growth approach (in case VASP was compiled with [-Dtbdyn](https://vasp.at/wiki/Precompiler_options#-Dtbdyn)).

---

In [slow-growth simulations](https://vasp.at/wiki/Slow-growth_approach) ([MDALGO](https://vasp.at/wiki/MDALGO)=1 | 2), the value of each controlled geometric parameter with STATUS=0 is increased by INCREM in every simulation step.

It must be supplied for each controlled geometric parameter for which STATUS=0 was specified in the [ICONST](https://vasp.at/wiki/ICONST)-file.

### Related tags and articles

[MDALGO](https://vasp.at/wiki/MDALGO),
[ICONST](https://vasp.at/wiki/ICONST)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22INCREM%22_incategory:%22Examples%22)

---

---

分类：Advanced molecular-dynamics sampling、INCAR tag
