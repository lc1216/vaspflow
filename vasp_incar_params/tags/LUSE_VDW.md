# LUSE VDW

> 来源：[VASP Wiki · LUSE VDW](https://vasp.at/wiki/LUSE_VDW)

**说明**：.TRUE. switches on the use of a nonlocal vdW-DF functional. These functionals depend on the electron density at two points in space and model long-range van der Waals (dispersion) correlation effects.

| 字段 | 值 |
| --- | --- |
| 标签 | `LUSE VDW` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

---

> **Mind**: In versions of VASP prior to 6.4.0, a meta-GGA functional (e.g., SCAN) could be combined only with the rVV10 nonlocal functional. Conversely, a GGA functional could be combined only with the original nonlocal functional of Dion et al.. This restriction is lifted since VASP.6.4.0 thanks to the introduction of the IVDW_NL tag.

### Related tags and articles

[GGA](https://vasp.at/wiki/GGA), [METAGGA](https://vasp.at/wiki/METAGGA), [IVDW_NL](https://vasp.at/wiki/IVDW_NL), [LSPIN_VDW](https://vasp.at/wiki/LSPIN_VDW), [Nonlocal vdW-DF functionals](https://vasp.at/wiki/Nonlocal_vdW-DF_functionals)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LUSE_VDW%22_incategory:%22Examples%22)

---

---

分类：Exchange-correlation functionals、INCAR tag、van der Waals functionals
