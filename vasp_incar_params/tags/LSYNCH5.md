# LSYNCH5

> 来源：[VASP Wiki · LSYNCH5](https://vasp.at/wiki/LSYNCH5)

**说明**：determines whether the output in is always synchronized with VASP while the calculation is running.

| 字段 | 值 |
| --- | --- |
| 标签 | `LSYNCH5` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

LSYNCH5 determines whether the output in [vaspout.h5](https://vasp.at/wiki/Vaspout.h5) is always synchronized with VASP while the calculation is running.

---

If you set this flag, VASP will enable single-writer-multiple-reader mode for the HDF5 file.
This allows you to monitor the output using [py4vasp](https://vasp.at/py4vasp/latest/index.html) while the calculation is still running.

> **Mind**: Synchronizing the HDF5 file continuously comes with a computational cost. Please do your own testing whether that is a bottleneck for your calculation.

### Related tags and articles

[LH5](https://vasp.at/wiki/LH5)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LSYNCH5%22_incategory:%22Examples%22)

---

分类：INCAR tag
