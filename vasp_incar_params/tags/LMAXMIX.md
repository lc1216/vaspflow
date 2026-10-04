# LMAXMIX

> 来源：[VASP Wiki · LMAXMIX](https://vasp.at/wiki/LMAXMIX)

**说明**：controls up to which l-quantum number the one-center PAW charge densities are passed through the charge density mixer and written to the file.

| 字段 | 值 |
| --- | --- |
| 标签 | `LMAXMIX` |
| 类型 | [integer] |
| 默认值 | 2 |

## 官方文档

LMAXMIX controls up to which *l*-quantum number the one-center PAW charge densities are passed through the charge density mixer and written to the [CHGCAR](https://vasp.at/wiki/CHGCAR) file.

---

Higher *l*-quantum numbers (*l*>LMAXMIX) are not handled by the [density mixer](https://vasp.at/wiki/Category:Density_mixing) (these components of the one-center charge density are set to the value corresponding to the present orbitals). Usually, it is not necessary to increase LMAXMIX, but the following cases are exceptions:

- [DFT+U calculations](https://vasp.at/wiki/Category:DFT%2BU) require, in many cases, an increase of LMAXMIX to 4 for *d*-electrons (or 6 for *f*-elements) to obtain fast convergence to the ground state.

- The [CHGCAR](https://vasp.at/wiki/CHGCAR) file will contain the one-center PAW occupancy matrices up to LMAXMIX. When the [CHGCAR](https://vasp.at/wiki/CHGCAR) file is read and kept fixed in the course of the calculations ([ICHARG](https://vasp.at/wiki/ICHARG)=11), the results will not necessarily be identical to a self-consistent run. The deviations will be large for DFT+U calculations. For the calculation of band structures within the DFT+U approach, it is strictly required to increase LMAXMIX to 4 for *d*-elements and to 6 for *f*-elements.

- [SDFT calculations](https://vasp.at/wiki/Category:Magnetism) that consider noncollinear magnetism often require slow mixing of the spin density up to 4 for *d*-elements and up to 6 for *f*-elements to obtain fast convergence to the ground state.

### Related tags and articles

[IMIX](https://vasp.at/wiki/IMIX),
[INIMIX](https://vasp.at/wiki/INIMIX),
[MAXMIX](https://vasp.at/wiki/MAXMIX),
[BMIX](https://vasp.at/wiki/BMIX),
[AMIX_MAG](https://vasp.at/wiki/AMIX_MAG),
[BMIX_MAG](https://vasp.at/wiki/BMIX_MAG),
[AMIN](https://vasp.at/wiki/AMIN),
[MIXPRE](https://vasp.at/wiki/MIXPRE),
[WC](https://vasp.at/wiki/WC)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LMAXMIX%22_incategory:%22Examples%22)

---

分类：Density mixing、INCAR tag
