# LASPH

> 来源：[VASP Wiki · LASPH](https://vasp.at/wiki/LASPH)

**说明**：include non-spherical contributions related to the gradient of the density in the PAW spheres.

| 字段 | 值 |
| --- | --- |
| 标签 | `LASPH` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

include non-spherical contributions related to the gradient of the density in the PAW spheres.

---

Usually VASP calculates only the spherical contribution to the gradient corrections inside the PAW spheres (non-spherical contributions for the LDA part of the potential and the Hartree potential are always included).


From VASP.5.X the aspherical contributions are properly accounted for in the Kohn-Sham potential as well, if
LASPH = .TRUE. is set. This is essential for accurate total energies and band structure calculations for *f*-elements (e.g. ceria), all 3*d*-elements (transition metal oxides), and magnetic atoms in the 2nd row (B-F atom), in particular if DFT+U or hybrid functionals, meta-GGAs, or vdW-DFT are used, since these functionals often result in aspherical charge densities.

### Related tags and articles

[LMAXPAW](https://vasp.at/wiki/LMAXPAW),
[LMAXTAU](https://vasp.at/wiki/LMAXTAU),
[LMIXTAU](https://vasp.at/wiki/LMIXTAU)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LASPH%22_incategory:%22Examples%22)

---

---

分类：Exchange-correlation functionals、INCAR tag
