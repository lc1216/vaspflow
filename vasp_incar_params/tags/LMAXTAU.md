# LMAXTAU

> 来源：[VASP Wiki · LMAXTAU](https://vasp.at/wiki/LMAXTAU)

**说明**：is the maximum l-quantum number included in the PAW one-center expansion of the kinetic energy density.

| 字段 | 值 |
| --- | --- |
| 标签 | `LMAXTAU` |
| 类型 | [integer] |
| 默认值 | 6 if LASPH =.TRUE. = 0 else |
| 默认值条件 | if.TRUE. → 0 |

## 官方文档

LMAXTAU is the maximum *l*-quantum number included in the PAW one-center expansion of the kinetic energy density.

---

The PAW one-center expansion of the density has component up to and including *L*=2**l*max, where *l*max is the *l*-quantum number of the partial waves on the [POTCAR](https://vasp.at/wiki/POTCAR) file, with the highest angular moment.
If the PAW one-center expansion of the density has component up to *L*, then the one-center expansion of the kinetic energy density has components up to *L*+2.

If you are willing to live with the computational costs, the default for LMAXTAU should be safe in all cases, except those involving *f*-elements.

### Related tags and articles

[METAGGA](https://vasp.at/wiki/METAGGA),
[CMBJ](https://vasp.at/wiki/CMBJ),
[CMBJA](https://vasp.at/wiki/CMBJA),
[CMBJB](https://vasp.at/wiki/CMBJB),
[LASPH](https://vasp.at/wiki/LASPH),
[LMIXTAU](https://vasp.at/wiki/LMIXTAU)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LMAXTAU%22_incategory:%22Examples%22)

---

---

分类：Exchange-correlation functionals、INCAR tag
