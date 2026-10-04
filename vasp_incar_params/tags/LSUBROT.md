# LSUBROT

> 来源：[VASP Wiki · LSUBROT](https://vasp.at/wiki/LSUBROT)

**说明**：This flag can be set for hybrid functionals (HF-type calculations). determines whether an optimal rotation matrix between the occupied and unoccupied block is sought, when a direct optimization of the energy functional is performed (i.e. All Damped). The corresponding algorithm is unpublished. …

| 字段 | 值 |
| --- | --- |
| 标签 | `LSUBROT` |
| 类型 | .FALSE..TRUE. |
| 默认值 | SUBROT = .FALSE. |

## 官方文档

Although the flag can be set for standard functionals, it is only efficient for hybrid functionals (HF-type calculations).

### References

- [↑](https://vasp.at/wiki/#cite_ref-kresse:prb:96_1-0) [G. Kresse and J. Furthmüller, Phys. Rev. B 54, 11169 (1996).](http://link.aps.org/doi/10.1103/PhysRevB.54.11169)

---

---

分类：Electronic minimization、INCAR tag
