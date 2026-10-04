# NTAUPAR

> 来源：[VASP Wiki · NTAUPAR](https://vasp.at/wiki/NTAUPAR)

**说明**：available as of VASP.6, specifies the number of MPI groups sharing same imaginary time grid points. The default value of NTAUPAR is set to the largest possible value supported on the compute nodes to speed up the GW or RPA calculation.

| 字段 | 值 |
| --- | --- |
| 标签 | `NTAUPAR` |
| 类型 | [integer] |
| 默认值 | depends on MAXMEM used in low scaling GW and RPA/ACFDT calculations. |

## INCAR 用法示例

```text
NTAUPAR={{TAG|NOMEGA}} is the maximum value possible, while NTAUPAR=1 is the smallest possible value.
```

## 官方文档

NTAUPAR available as of VASP.6, specifies the number of MPI groups sharing same imaginary time grid points. The default value of NTAUPAR is set to the largest possible value supported on the compute nodes to speed up the GW or RPA calculation.

---

NTAUPAR has the biggest impact on memory usage as well as total runtime for low-scaling GW and RPA calculations. If not found in the [INCAR](https://vasp.at/wiki/INCAR), NTAUPAR is set automatically based on the value of [MAXMEM](https://vasp.at/wiki/MAXMEM) (the available memory for each rank on each compute node), such that the GW and RPA job fits in the RAM on each compute node.

If [MAXMEM](https://vasp.at/wiki/MAXMEM) is not set, VASP looks in "/proc/meminfo" for "MemAvailable" to set [MAXMEM](https://vasp.at/wiki/MAXMEM) internally, otherwise the code uses the value provided in the [INCAR](https://vasp.at/wiki/INCAR).


### Related tags and articles

[NOMEGAPAR](https://vasp.at/wiki/NOMEGAPAR),
[NOMEGA](https://vasp.at/wiki/NOMEGA)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NTAUPAR%22_incategory:%22Examples%22)

---

---

分类：ACFDT、GW、INCAR tag、Low-scaling GW and RPA、Many-body perturbation theory、Memory、Parallelization、Performance
