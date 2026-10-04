# LDAUU

> 来源：[VASP Wiki · LDAUU](https://vasp.at/wiki/LDAUU)

**说明**：Sets the effective on-site Coulomb interactions (eV).

| 字段 | 值 |
| --- | --- |
| 标签 | `LDAUU` |
| 类型 | [real array] |
| 默认值 | NTYP*0.0 |

## 官方文档

Sets the effective on-site Coulomb interactions (eV).

---

LDAUU specifies the strength of the effective on-site Coulomb interactions in eV. It must hold one value for each atomic species.

> **Warning**: The total energy will depend on the parameters ${ U }$ (LDAUU) and ${ J }$ (LDAUJ). It is, therefore, not meaningful to compare the total energies resulting from calculations with different ${ U }$ and/or ${ J }$; or ${ U-J }$ in the case of Dudarev's approach (LDAUTYPE=2).

> **Mind**: For LDAUTYPE=3, the LDAUU and LDAUJ tags specify the strength (in eV) of the spherical potential acting on the spin-up and spin-down manifolds, respectively.

### Related tags and articles

[LDAU](https://vasp.at/wiki/LDAU),
[LDAUTYPE](https://vasp.at/wiki/LDAUTYPE),
[LDAUL](https://vasp.at/wiki/LDAUL),
[LDAUJ](https://vasp.at/wiki/LDAUJ),
[LDAUPRINT](https://vasp.at/wiki/LDAUPRINT),
[LMAXMIX](https://vasp.at/wiki/LMAXMIX)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LDAUU%22_incategory:%22Examples%22)

---

---

分类：DFT+U、Exchange-correlation functionals、INCAR tag、Strongly correlated electrons
