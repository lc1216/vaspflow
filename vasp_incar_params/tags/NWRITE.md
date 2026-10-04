# NWRITE

> 来源：[VASP Wiki · NWRITE](https://vasp.at/wiki/NWRITE)

**说明**：This tag determines how much will be written to the file ('verbosity tag').

| 字段 | 值 |
| --- | --- |
| 标签 | `NWRITE` |
| 类型 | 0 1 2 3 4 |
| 默认值 | 2 |

## 官方文档

This tag determines how much will be written to the file [OUTCAR](https://vasp.at/wiki/OUTCAR) ('verbosity tag').

---

The options for NWRITE are given in detail as

| --- | --- | --- | --- | --- |
| Contributions to electronic energy at each electronic iteration | f | f | e | e |
| Convergence information | f | f | e | e |
| Eigenvalues | f+l | i | i | e |
| DOS + charge density | f+l | i | i | e |
| Total energy and electronic contributions | i | i | i | i |
| Stress | i | i | i | i |
| Basis vectors | f+l | i | i | i |
| Forces | f+l | i | i | i |
| Lattice and space group information for ISYM>0 | f | f | f | f |
| Symmetry operations for ISYM>0 |  |  |  | f |
| Timing information |  |  | X | X |

where the following abbreviations have been used

| Code | Meaning |
| --- | --- |
| f+l | first and last ionic step |
| f | first ionic step |
| i | each ionic step |
| e | each electronic step |
| X | when applicable |

> **Tip**: For long molecular-dynamics runs, use `NWRITE = 0` or `NWRITE = 1`. For short runs use `NWRITE = 2`. `NWRITE = 3` might give information if something goes wrong.

> **Important**: `NWRITE = 4` is for debugging only.

### Related tags and articles

[OUTCAR](https://vasp.at/wiki/OUTCAR), [IALGO](https://vasp.at/wiki/IALGO), [IBRION](https://vasp.at/wiki/IBRION), [MDALGO](https://vasp.at/wiki/MDALGO), [ISIF](https://vasp.at/wiki/ISIF), [ISYM](https://vasp.at/wiki/ISYM), [EDIFF](https://vasp.at/wiki/EDIFF), [EDIFFG](https://vasp.at/wiki/EDIFFG), [Troubleshooting electronic convergence](https://vasp.at/wiki/Troubleshooting_electronic_convergence)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NWRITE%22_incategory:%22Examples%22)

---

分类：Electronic minimization、Forces、INCAR tag、Ionic minimization、Performance、Symmetry
