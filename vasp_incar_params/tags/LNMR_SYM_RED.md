# LNMR SYM RED

> 来源：[VASP Wiki · LNMR SYM RED](https://vasp.at/wiki/LNMR_SYM_RED)

**说明**：discard symmetry operations that are not consistent with the way k-space derivatives are calculated in the linear-response calculations of chemical shifts.

| 字段 | 值 |
| --- | --- |
| 标签 | `LNMR SYM RED` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

discard symmetry operations that are not consistent with the way *k*-space derivatives are calculated in the linear-response calculations of chemical shifts.

---


> **Warning**: It matters how the real-space-lattice vectors are set up relative to the cartesian coordinates in the POSCAR file.

 It determines the orientation of the *k*-space star and, hence, can affect the efficiency via the number of *k*-points in the IBZ.

### Related tags and articles

[LCHIMAG](https://vasp.at/wiki/LCHIMAG),
[DQ](https://vasp.at/wiki/DQ),
[ICHIBARE](https://vasp.at/wiki/ICHIBARE),
[NLSPLINE](https://vasp.at/wiki/NLSPLINE)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LNMR_SYM_RED%22_incategory:%22Examples%22)

---

分类：INCAR tag、NMR、Symmetry
