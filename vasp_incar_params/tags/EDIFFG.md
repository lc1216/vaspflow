# EDIFFG

> 来源：[VASP Wiki · EDIFFG](https://vasp.at/wiki/EDIFFG)

**说明**：defines the break condition for the ionic relaxation loop.

| 字段 | 值 |
| --- | --- |
| 标签 | `EDIFFG` |
| 类型 | [real] |
| 默认值 | EDIFF ×10 |

## 官方文档

EDIFFG defines the break condition for the ionic relaxation loop.

---

When EDIFFG is positive, the relaxation is stopped when the change of the total energy is smaller than EDIFFG between two ionic steps.

When EDIFFG is negative, the relaxation is stopped when the norms of all the forces are smaller than |EDIFFG|. This is usually a more convenient setting.


> **Warning**: EDIFFG does not apply to molecular-dynamics simulations.

> **Tip**: You can get information at each electronic step using `NWRITE = 2,3`.

### Related tags and articles

[EDIFF](https://vasp.at/wiki/EDIFF), [NWRITE](https://vasp.at/wiki/NWRITE)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22EDIFFG%22_incategory:%22Examples%22)

---

---

分类：Forces、INCAR tag、Ionic minimization
