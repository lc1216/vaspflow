# IWAVPR

> 来源：[VASP Wiki · IWAVPR](https://vasp.at/wiki/IWAVPR)

**说明**：determines how orbitals and/or charge densities are extrapolated from one ionic configuration to the next configuration.

| 字段 | 值 |
| --- | --- |
| 标签 | `IWAVPR` |
| 类型 | 0 1 2 3 10 11 12 13 |
| 默认值 | 12 if IBRION =0 (MD) and 11 (relaxation, on-the-fly machine learning MD) = 0 else (static calculation) |
| 默认值条件 | if 0 (MD) and 11 (relaxation, on-the-fly machine learning MD) → 0 |

## 官方文档

IWAVPR determines how orbitals and/or charge densities
are extrapolated from one ionic configuration to the next configuration.

---

For IWAVPRIWAVPR>10. In this case, the prediction is
performed without an external file [TMPCAR](https://vasp.at/wiki/TMPCAR) (i.e. all required arrays
are stored in the main memory).

The following options are available for IWAVPR:


- IWAVPR=1|11 Simple extrapolation of the charge density using atomic charge densities (eq. (9.8) in thesis G. Kresse). This switch is convenient for geometry optimizations (ionic relaxation and volume/cell shape with the conjugate gradient or Quasi-Newton methods, i.e. [IBRION](https://vasp.at/wiki/IBRION)=1,2,3 etc.)

- IWAVPR=2|12 A second-order extrapolation for the orbitals and the charge density (eq. (9.9) in thesis G. Kresse) is performed. This results in superior performance for first-principles molecular-dynamics simulations. It might cause instabilities during on-the-fly learning, so the default is 11 in this case.

- IWAVPR=3|13 In this case a second-order extrapolation for the orbitals, and a simple extrapolation of the charge density using atomic charge densities is done. This is a mixture between IWAVPR=1 and 2, however, it is usually worse than IWAVPR=2.

Mind: We don't encourage this setting.

### Related tags and articles

[IBRION](https://vasp.at/wiki/IBRION)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22IWAVPR%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Ionic minimization、Molecular dynamics
