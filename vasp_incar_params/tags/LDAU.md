# LDAU

> 来源：[VASP Wiki · LDAU](https://vasp.at/wiki/LDAU)

**说明**：.TRUE. switches on DFT+U.

| 字段 | 值 |
| --- | --- |
| 标签 | `LDAU` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

---

LDAU is the main control tag to switch on DFT+U. Check [LDAUTYPE](https://vasp.at/wiki/LDAUTYPE) for an overview of the available methods. A typical setup in the INCAR file may include

```
 LDAU      = .TRUE.
 LDAUTYPE  = 2
 LDAUL     = 2 -1      # l quantum number where U is added for each atom; -1 is no U added
 LDAUU     = 7.00 0.00 # on-site Coulomb interaction (in eV) for each atom
 LDAUJ     = 1.00 0.00 # on-site exchange interaction (in eV) for each atom
 LMAXMIX   = 4
```

**Note on band-structure calculation**: The [CHGCAR](https://vasp.at/wiki/CHGCAR) file contains only information up to angular momentum quantum number ${ l }$=[LMAXMIX](https://vasp.at/wiki/LMAXMIX) for the [on-site PAW occupancy matrices](https://vasp.at/wiki/LDAUTYPE#occmat). When the [CHGCAR](https://vasp.at/wiki/CHGCAR) file is read and kept fixed in the course of the calculations ([ICHARG](https://vasp.at/wiki/ICHARG)=11), the results will necessarily be not identical to a self-consistent run. The deviations are often large for DFT+U calculations. For the calculation of band structures within the DFT+U approach, it is hence strictly required to increase [LMAXMIX](https://vasp.at/wiki/LMAXMIX) to 4 (${ d }$ elements) and 6 (${ f }$ elements).

### Related tags and articles

[LDAUTYPE](https://vasp.at/wiki/LDAUTYPE),
[LDAUL](https://vasp.at/wiki/LDAUL),
[LDAUU](https://vasp.at/wiki/LDAUU),
[LDAUJ](https://vasp.at/wiki/LDAUJ),
[LDAUPRINT](https://vasp.at/wiki/LDAUPRINT),
[LMAXMIX](https://vasp.at/wiki/LMAXMIX)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LDAU%22_incategory:%22Examples%22)

---

---

分类：DFT+U、Exchange-correlation functionals、INCAR tag、Strongly correlated electrons
