# ELPH SELFEN STATIC

> 来源：[VASP Wiki · ELPH SELFEN STATIC](https://vasp.at/wiki/ELPH_SELFEN_STATIC)

**说明**：Activates the adiabatic approximation for the phonon-induced electron self-energy.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH SELFEN STATIC` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

Activates the adiabatic approximation for the phonon-induced electron self-energy.

> **Mind**: Available as of VASP 6.5.0

---

The adiabatic approximation assumes that the electron dynamics are much faster than the phonon dynamics.
In other words, there is no energy exchange between the electronic and the phononic subsystems.
Mathematically, this is equivalent to setting the phonon frequencies in the denominator of the Fan-Migdal self-energy to zero.

> **Warning**: The adiabatic approximation is ill-suited for polar materials where it may introduce large errors [1].

### Related tags and articles

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_SELFEN_FAN](https://vasp.at/wiki/ELPH_SELFEN_FAN)

- [ELPH_SELFEN_DELTA](https://vasp.at/wiki/ELPH_SELFEN_DELTA)

### References

- [↑](https://vasp.at/wiki/#cite_ref-ponce:jcp:2015_1-0) [S. Poncé, Y. Gillet, J. Laflamme Janssen, A. Marini, M. Verstraete, and X. Gonze, *Temperature dependence of the electronic structure of semiconductors and insulators*, J. Chem. Phys. **143 (10)**, 102813 (2015).](https://doi.org/10.1063/1.4927081)

---

分类：Electron-phonon_interactions、INCAR tag
