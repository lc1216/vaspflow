# NGYF

> 来源：[VASP Wiki · NGYF](https://vasp.at/wiki/NGYF)

**说明**：sets the number of grid points in the "fine" FFT grid along the second lattice vector.

| 字段 | 值 |
| --- | --- |
| 标签 | `NGYF` |
| 类型 | [integer] |
| 默认值 | set in accordance with PREC , NGY , ENCUT and ENAUG |

## 官方文档

NGYF sets the number of grid points in the "fine" FFT grid along the second lattice vector.

---

On this "fine" FFT mesh the localized augmentation charges are represented if ultrasoft pseudopotentials (USPPs) or the PAW method are used. In case USPPs are used, the local potentials (exchange-correlation, Hartree-potential and ionic potentials) are also calculated on this "fine" FFT-mesh.

By default NGYF is set in accordance with the requested "precision" mode [PREC](https://vasp.at/wiki/PREC), [NGY](https://vasp.at/wiki/NGY), and the plane wave kinetic energy cutoffs [ENCUT](https://vasp.at/wiki/ENCUT) and [ENAUG](https://vasp.at/wiki/ENAUG):

| PREC | NGY | NGYF |
| --- | --- | --- |
| Normal | 3/2×${ G_{\rm cut} }$ | 2×NGY |
| Single (VASP.5) | 3/2×${ G_{\rm cut} }$ | NGY |
| Single (VASP.6) | 2×${ G_{\rm cut} }$ | NGY |
| SingleN (VASP.6) | 3/2×${ G_{\rm cut} }$ | NGY |
| Accurate | 2×${ G_{\rm cut} }$ | 2×NGY |
| Low | 3/2×${ G_{\rm cut} }$ | 3×${ G_{\rm aug} }$ |
| Medium | 3/2×${ G_{\rm cut} }$ | 4×${ G_{\rm aug} }$ |
| High | 2×${ G_{\rm cut} }$ | 16/3×${ G_{\rm aug} }$ |

where

${ E_{\rm cut}=\frac{\hbar^2}{2m_e}G_{\rm cut}^2 \qquad E_{\rm aug}=\frac{\hbar^2}{2m_e}G_{\rm aug}^2 }$

with ${ E_{\rm cut} }$=[ENCUT](https://vasp.at/wiki/ENCUT) and ${ E_{\rm aug} }$=[ENAUG](https://vasp.at/wiki/ENAUG).

Alternatively, NGYF can be set to a specific value in the [INCAR](https://vasp.at/wiki/INCAR) file.

### Related tags and articles

[NGX](https://vasp.at/wiki/NGX),
[NGY](https://vasp.at/wiki/NGY),
[NGZ](https://vasp.at/wiki/NGZ),
[NGXF](https://vasp.at/wiki/NGXF),
[NGZF](https://vasp.at/wiki/NGZF),
[PREC](https://vasp.at/wiki/PREC),
[ENCUT](https://vasp.at/wiki/ENCUT),
[ENAUG](https://vasp.at/wiki/ENAUG)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NGYF%22_incategory:%22Examples%22)

---

分类：INCAR tag、Projector-augmented-wave method
