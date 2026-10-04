# LANGEVIN GAMMA L

> 来源：[VASP Wiki · LANGEVIN GAMMA L](https://vasp.at/wiki/LANGEVIN_GAMMA_L)

**说明**：specifies the friction coefficient (in ps^{-1}) for lattice degrees-of-freedom in case of Parrinello-Rahman dynamics (in case VASP was compiled with -Dtbdyn).

| 字段 | 值 |
| --- | --- |
| 标签 | `LANGEVIN GAMMA L` |
| 类型 | [Real] |
| 默认值 | 0 |

## 官方文档

LANGEVIN_GAMMA_L specifies the friction coefficient (in ps-1) for lattice degrees-of-freedom in case of Parrinello-Rahman dynamics (in case VASP was compiled with [-Dtbdyn](https://vasp.at/wiki/Precompiler_flags)).

---

When running *NpT* simulations with a [Langevin thermostat](https://vasp.at/wiki/MDALGO#LangevinEOM)[[1]](https://vasp.at/wiki/#cite_note-allen:book:1991-1) ([MDALGO](https://vasp.at/wiki/MDALGO)=3), using the method of [Parrinello and Rahman](https://vasp.at/wiki/MDALGO#ParrinelloRahman)[[2]](https://vasp.at/wiki/#cite_note-parrinello:prl:1980-2)[[3]](https://vasp.at/wiki/#cite_note-parrinello:jap:1981-3), the friction coefficient for lattice degrees-of-freedom have to be specified (in ps-1) by means of the LANGEVIN_GAMMA_L-tag.
A fictitious mass for the lattice degrees-of-freedom has to be assigned using the [PMASS](https://vasp.at/wiki/PMASS) tag.

The friction coefficients γ for the atomic degrees-of-freedom are specified using the [LANGEVIN_GAMMA](https://vasp.at/wiki/LANGEVIN_GAMMA)-tag.

### Related tags and articles

[LANGEVIN_GAMMA](https://vasp.at/wiki/LANGEVIN_GAMMA),
[PMASS](https://vasp.at/wiki/PMASS),
[MDALGO](https://vasp.at/wiki/MDALGO)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LANGEVIN_GAMMA_L%22_incategory:%22Examples%22)

### References

---

- [↑](https://vasp.at/wiki/#cite_ref-allen:book:1991_1-0) [M. P. Allen and D. J. Tildesley, *Computer simulation of liquids* (Oxford university press: New York, 1991).](https://books.google.co.jp/books?id=WFExDwAAQBAJ&lpg=PP1&hl=ja&pg=PP1#v=onepage&q&f=false)

- [↑](https://vasp.at/wiki/#cite_ref-parrinello:prl:1980_2-0) [M. Parrinello and A. Rahman, Phys. Rev. Lett. **45**, 1196 (1980).](https://doi.org/10.1103/PhysRevLett.45.1196)

- [↑](https://vasp.at/wiki/#cite_ref-parrinello:jap:1981_3-0) [M. Parrinello and A. Rahman, J. Appl. Phys. **52**, 7182 (1981).](https://doi.org/10.1063/1.328693)

---

分类：INCAR tag、Molecular dynamics、Thermostats
