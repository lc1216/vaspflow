# EDIFF

> 来源：[VASP Wiki · EDIFF](https://vasp.at/wiki/EDIFF)

**说明**：specifies the global break condition for the electronic SC-loop. is specified in units of eV.

| 字段 | 值 |
| --- | --- |
| 标签 | `EDIFF` |
| 类型 | [real] |
| 默认值 | 10^{-4} |

## 官方文档

EDIFF specifies the global break condition for the electronic SC-loop. EDIFF is specified in units of eV.

---


In most cases, the convergence speed is quadratic, so often the cost for the additional iterations is small. Hence, for well converged calculations, we strongly recommend to decrease EDIFF to 1E-6. For finite difference calculations (e.g. phonons), even EDIFF = 1E-7 might be required in order to obtain precise results. On the other hand, for large systems with many atoms and/or when using [METAGGA](https://vasp.at/wiki/METAGGA) functionals, attaining an energy convergence of 1E-8 or even 1E-7 might be difficult. So, overall EDIFF= 1E-6 is likely the best compromise.

> **Tip**: You can get information at each electronic step using `NWRITE = 2,3`.

### Related tags and articles

[EDIFFG](https://vasp.at/wiki/EDIFFG), [NWRITE](https://vasp.at/wiki/NWRITE)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22EDIFF%22_incategory:%22Examples%22)

---

---

分类：Electronic minimization、INCAR tag
