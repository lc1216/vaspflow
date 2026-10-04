# LANGEVIN GAMMA

> 来源：[VASP Wiki · LANGEVIN GAMMA](https://vasp.at/wiki/LANGEVIN_GAMMA)

**说明**：specifies the friction coefficients (in ps^{-1}) for atomic degrees-of-freedom when using a Langevin thermostat (in case VASP was compiled with -Dtbdyn).

| 字段 | 值 |
| --- | --- |
| 标签 | `LANGEVIN GAMMA` |
| 类型 | [Real array] |
| 默认值 | NTYP×0 |

## INCAR 用法示例

```text
LANGEVIN_GAMMA = 0.0   0.0   10.0

''i.e.'', for all non-Langevin atoms, &gamma; should be set to zero.

== Related tags and articles ==
```

## 官方文档

LANGEVIN_GAMMA specifies the friction coefficients (in ps-1) for atomic degrees-of-freedom when using a Langevin thermostat (in case VASP was compiled with [-Dtbdyn](https://vasp.at/wiki/Precompiler_flags)).

---

When using a [Langevin thermostat](https://vasp.at/wiki/Langevin_thermostat)[[1]](https://vasp.at/wiki/#cite_note-allen:book:1991-1) ([MDALGO](https://vasp.at/wiki/MDALGO)=3), the friction coefficients γ for the atomic degrees-of-freedom are specified (in ps-1) using the LANGEVIN_GAMMA-tag.

One has to specify a separate friction coefficient for each of the NTYP atomic species found on the [POTCAR](https://vasp.at/wiki/POTCAR)-file.

##### Practical example

Consider a system consisting of 16 hydrogen and 48 silicon atoms. Suppose that eight silicon atoms are considered to be Langevin atoms and the remaining 32 Si atoms are either fixed or Newtonian atoms. The Langevin and Newtonian (or fixed) atoms should be considered as different species, *i.e.*, the [POSCAR](https://vasp.at/wiki/POSCAR)-file should contain the line like this:

```
Si H Si
40 16 8
```

As only the final eight Si atoms are considered to be Langevin atoms, the [INCAR](https://vasp.at/wiki/INCAR)-file should contain the following line defining the friction coefficients:

```
```

*i.e.*, for all non-Langevin atoms, γ should be set to zero.

### Related tags and articles

[LANGEVIN_GAMMA_L](https://vasp.at/wiki/LANGEVIN_GAMMA_L),
[MDALGO](https://vasp.at/wiki/MDALGO)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LANGEVIN_GAMMA%22_incategory:%22Examples%22)

### References

---

- [↑](https://vasp.at/wiki/#cite_ref-allen:book:1991_1-0) [M. P. Allen and D. J. Tildesley, *Computer simulation of liquids* (Oxford university press: New York, 1991).](https://books.google.co.jp/books?id=WFExDwAAQBAJ&lpg=PP1&hl=ja&pg=PP1#v=onepage&q&f=false)

---

分类：INCAR tag、Molecular dynamics、Thermostats
