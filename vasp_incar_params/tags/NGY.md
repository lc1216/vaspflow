# NGY

> 来源：[VASP Wiki · NGY](https://vasp.at/wiki/NGY)

**说明**：sets the number of grid points in the FFT grid along the second lattice vector.

| 字段 | 值 |
| --- | --- |
| 标签 | `NGY` |
| 类型 | [integer] |
| 默认值 | set in accordance with PREC and ENCUT |

## 官方文档

NGY sets the number of grid points in the FFT grid along the second lattice vector.

---

By default NGY is set in accordance with the requested "precision" mode [PREC](https://vasp.at/wiki/PREC) and the plane wave kinetic energy cutoff [ENCUT](https://vasp.at/wiki/ENCUT):

| PREC | NGY |
| --- | --- |
| Normal | 3/2×${ G_{\rm cut} }$ |
| Single (VASP.5) | 3/2×${ G_{\rm cut} }$ |
| Single (VASP.6) | 2×${ G_{\rm cut} }$ |
| SingleN (VASP.6) | 3/2×${ G_{\rm cut} }$ |
| Accurate | 2×${ G_{\rm cut} }$ |
| Low | 3/2×${ G_{\rm cut} }$ |
| Medium | 3/2×${ G_{\rm cut} }$ |
| High | 2×${ G_{\rm cut} }$ |

where

${ E_{\rm cut}=\frac{\hbar^2}{2m_e}G_{\rm cut}^2 }$

with ${ E_{\rm cut} }$=[ENCUT](https://vasp.at/wiki/ENCUT).

Alternatively, NGY can be set to a specific value in the [INCAR](https://vasp.at/wiki/INCAR) file.

### Related tags and articles

[NGX](https://vasp.at/wiki/NGX),
[NGZ](https://vasp.at/wiki/NGZ),
[NGXF](https://vasp.at/wiki/NGXF),
[NGYF](https://vasp.at/wiki/NGYF),
[NGZF](https://vasp.at/wiki/NGZF),
[PREC](https://vasp.at/wiki/PREC),
[ENCUT](https://vasp.at/wiki/ENCUT),
[ENAUG](https://vasp.at/wiki/ENAUG)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NGY%22_incategory:%22Examples%22)

---

分类：INCAR tag、Projector-augmented-wave method
