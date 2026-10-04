# BMIX

> 来源：[VASP Wiki · BMIX](https://vasp.at/wiki/BMIX)

**说明**：sets the cutoff wave vector for Kerker mixing scheme (1 and/or 1).

| 字段 | 值 |
| --- | --- |
| 标签 | `BMIX` |
| 类型 | [real] |
| 默认值 | 1.0 |

## 官方文档

BMIX sets the cutoff wave vector for Kerker mixing scheme  ([IMIX](https://vasp.at/wiki/IMIX)=1 and/or [INIMIX](https://vasp.at/wiki/INIMIX)=1).

---

The mixed density is given by

${ \rho_{\rm mix}\left(G\right)=\rho_{\rm in}\left(G\right)+A \frac{G^2}{G^2+B^2}\Bigl(\rho_{\rm out}\left(G\right)-\rho_{\rm in}\left(G\right)\Bigr) }$

with ${ A }$=[AMIX](https://vasp.at/wiki/AMIX) and ${ B }$=BMIX

In VASP the eigenvalue spectrum of the charge dielectric matrix is calculated and written to the [OUTCAR](https://vasp.at/wiki/OUTCAR) file at each electronic step. This allows a rather easy optimization of the mixing parameters, if required. Search in the [OUTCAR](https://vasp.at/wiki/OUTCAR) file for

```
eigenvalues of (default mixing * dielectric matrix)
```

The parameters for the mixing are optimal if the mean eigenvalue Γmean=1, and if the width of the eigenvalue spectrum is minimal. For an initial linear mixing (BMIX≈0) an optimal setting for [AMIX](https://vasp.at/wiki/AMIX) can be found easily by setting [AMIX](https://vasp.at/wiki/AMIX)optimal=[AMIX](https://vasp.at/wiki/AMIX)current*Γmean. For the Kerker scheme ([IMIX](https://vasp.at/wiki/IMIX)=1) either [AMIX](https://vasp.at/wiki/AMIX) or BMIX can be optimized, but we recommend to change only BMIX and keep [AMIX](https://vasp.at/wiki/AMIX) fixed (you must decrease BMIX if the mean eigenvalue is larger than one, and increase BMIX if the mean eigenvalue Γmean<1).

### Related tags and articles

[IMIX](https://vasp.at/wiki/IMIX),
[INIMIX](https://vasp.at/wiki/INIMIX),
[MAXMIX](https://vasp.at/wiki/MAXMIX),
[AMIX](https://vasp.at/wiki/AMIX),
[AMIX_MAG](https://vasp.at/wiki/AMIX_MAG),
[BMIX_MAG](https://vasp.at/wiki/BMIX_MAG),
[AMIN](https://vasp.at/wiki/AMIN),
[MIXPRE](https://vasp.at/wiki/MIXPRE),
[WC](https://vasp.at/wiki/WC)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22BMIX%22_incategory:%22Examples%22)

### References

---

分类：Density mixing、INCAR tag
