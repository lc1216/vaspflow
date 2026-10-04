# VALUE MAX

> 来源：[VASP Wiki · VALUE MAX](https://vasp.at/wiki/VALUE_MAX)

**说明**：sets the upper limits for the monitoring of geometric parameters (in case VASP was compiled with -Dtbdyn).

| 字段 | 值 |
| --- | --- |
| 标签 | `VALUE MAX` |
| 类型 | [real array] |
| 默认值 | — |

## 官方文档

VALUE_MAX sets the upper limits for the monitoring of geometric parameters (in case VASP was compiled with [-Dtbdyn](https://vasp.at/wiki/Precompiler_options#-Dtbdyn)).

---

For [MDALGO](https://vasp.at/wiki/MDALGO)=1 | 2, the geometric parameters defined in the [ICONST](https://vasp.at/wiki/ICONST) file may be monitored without being subjected to a constraint or bias potential (STATUS=7 in the [ICONST](https://vasp.at/wiki/ICONST)-file).

If all values of monitored parameters defined in the [ICONST](https://vasp.at/wiki/ICONST) file (STATUS=7) are smaller than [VALUE_MIN](https://vasp.at/wiki/VALUE_MIN) or larger than VALUE_MAX, the simulation terminates.

Upper limits for monitored coordinates, must be supplied for each geometric parameter in the [ICONST](https://vasp.at/wiki/ICONST) file with STATUS=7.

### Related tags and articles

[VALUE_MIN](https://vasp.at/wiki/VALUE_MIN),
[MDALGO](https://vasp.at/wiki/MDALGO)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22VALUE_MAX%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Molecular dynamics
