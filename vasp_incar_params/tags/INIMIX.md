# INIMIX

> 来源：[VASP Wiki · INIMIX](https://vasp.at/wiki/INIMIX)

**说明**：Determines the functional form of the initial mixing matrix in the Broyden scheme (4).

| 字段 | 值 |
| --- | --- |
| 标签 | `INIMIX` |
| 类型 | 0 1 2 |
| 默认值 | 1 |

## 官方文档

Determines the functional form of the initial mixing matrix in the Broyden scheme ([IMIX](https://vasp.at/wiki/IMIX)=4).

---

The initial mixing matrix might influence the convergence speed for complex situations (especially surfaces and magnetic systems), nevertheless INIMIX must not be changed from the default setting: anything which can be done with INIMIX can also be done with [AMIX](https://vasp.at/wiki/AMIX) and [BMIX](https://vasp.at/wiki/BMIX), and changing [AMIX](https://vasp.at/wiki/AMIX) and [BMIX](https://vasp.at/wiki/BMIX) is definitely preferable.

Possible choices for INIMIX are:


Linear mixing according to the setting of [AMIX](https://vasp.at/wiki/AMIX)

- INIMIX=1

Kerker mixing (see [IMIX](https://vasp.at/wiki/IMIX)=1) according to the settings of [AMIX](https://vasp.at/wiki/AMIX) and [BMIX](https://vasp.at/wiki/BMIX).

The mixed density is given by

${ \rho_{\rm mix}\left(G\right)=\rho_{\rm in}\left(G\right)+A \frac{G^2}{G^2+B^2}\Bigl(\rho_{\rm out}\left(G\right)-\rho_{\rm in}\left(G\right)\Bigr) }$

with ${ A }$=[AMIX](https://vasp.at/wiki/AMIX) and ${ B }$=[BMIX](https://vasp.at/wiki/BMIX)

- INIMIX=2

No mixing (equal to INIMIX=0 and [AMIX](https://vasp.at/wiki/AMIX)=1, not recommended)

### Related tags and articles

[IMIX](https://vasp.at/wiki/IMIX),
[MAXMIX](https://vasp.at/wiki/MAXMIX),
[AMIX](https://vasp.at/wiki/AMIX),
[BMIX](https://vasp.at/wiki/BMIX),
[AMIX_MAG](https://vasp.at/wiki/AMIX_MAG),
[BMIX_MAG](https://vasp.at/wiki/BMIX_MAG),
[AMIN](https://vasp.at/wiki/AMIN),
[MIXPRE](https://vasp.at/wiki/MIXPRE),
[WC](https://vasp.at/wiki/WC)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22INIMIX%22_incategory:%22Examples%22)

---

分类：Density mixing、INCAR tag
