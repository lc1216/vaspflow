# KPOINTS OPT NKBATCH

> 来源：[VASP Wiki · KPOINTS OPT NKBATCH](https://vasp.at/wiki/KPOINTS_OPT_NKBATCH)

**说明**：determines the size of the batch of k-points for the KPOINTS_OPT driver.

| 字段 | 值 |
| --- | --- |
| 标签 | `KPOINTS OPT NKBATCH` |
| 类型 | [integer] |
| 默认值 | Number of k-points in the irreducible Brillouin zone of the self-consistent calculation. |

## 官方文档

KPOINTS_OPT_NKBATCH determines the size of the batch of k-points for the KPOINTS_OPT driver.

---

When the [KPOINTS_OPT](https://vasp.at/wiki/KPOINTS_OPT) is present an additional non-self-consistent calculation is performed after self-consistency is reached.
This one-shot calculation is done in batches of N k-points to reduce memory usage.
Increasing the size of the batch leads to faster calculation times but higher memory usage in the non-self-consistent calculation.

### Related tags and articles

[LKPOINTS_OPT](https://vasp.at/wiki/LKPOINTS_OPT), [KPOINTS_OPT](https://vasp.at/wiki/KPOINTS_OPT), [PROCAR_OPT](https://vasp.at/wiki/PROCAR_OPT)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LKPOINTS_OPT%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Memory、VASP
