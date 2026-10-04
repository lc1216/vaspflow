# LKPOINTS WAN

> 来源：[VASP Wiki · LKPOINTS WAN](https://vasp.at/wiki/LKPOINTS_WAN)

**说明**：controlls whether VASP reads the file.

| 字段 | 值 |
| --- | --- |
| 标签 | `LKPOINTS WAN` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .TRUE. if KPOINTS_WAN file is present. |

## 官方文档

LKPOINTS_WAN controlls whether VASP reads the [KPOINTS_WAN](https://vasp.at/wiki/KPOINTS_WAN) file.

---

To avoid reading the [KPOINTS_WAN](https://vasp.at/wiki/KPOINTS_WAN) file without removing it from the working directory, the LKPOINTS_WAN tag can be set to `.FALSE.` in the [INCAR](https://vasp.at/wiki/INCAR) file.

### Related tags and articles

[KPOINTS_WAN](https://vasp.at/wiki/KPOINTS_WAN)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LKPOINTS_WAN%22_incategory:%22Examples%22)

---

---

分类：Crystal momentum、INCAR tag、Wannier functions
