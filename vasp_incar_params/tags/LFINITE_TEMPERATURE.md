# LFINITE TEMPERATURE

> 来源：[VASP Wiki · LFINITE TEMPERATURE](https://vasp.at/wiki/LFINITE_TEMPERATURE)

**说明**：switches on the finite-temperature formalism of many-body perturbation theory for adiabatic-connection-fluctuation-dissipation-theorem (ACFDT)/GW calculations.

| 字段 | 值 |
| --- | --- |
| 标签 | `LFINITE TEMPERATURE` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

LFINITE_TEMPERATURE switches on the finite-temperature formalism of many-body perturbation theory for adiabatic-connection-fluctuation-dissipation-theorem (ACFDT)/GW calculations.

---

This feature is available as of VASP.6.1.0 for ACFDT/random-phase-approximation (RPA), i.e., [ALGO](https://vasp.at/wiki/ALGO)=ACFDT, ACFDTR, ACFDTRK, and low-scaling [GW calculations](https://vasp.at/wiki/GW_calculations), i.e., [ALGO](https://vasp.at/wiki/ALGO)=EVGW0R, GWR[K].

To this end, the electronic temperature is set with the k-point smearing parameter [SIGMA](https://vasp.at/wiki/SIGMA) in units of eV, e.g. a value of ${ \sigma=1 eV }$ corresponds to a electronic temperature of ${ T\approx 11 604 K }$.

> **Warning**: Can only be used in combination with Fermi smearing ISMEAR = -1.

### Related tags and articles

[NOMEGA](https://vasp.at/wiki/NOMEGA),
[NOMEGAPAR](https://vasp.at/wiki/NOMEGAPAR),
[NTAUPAR](https://vasp.at/wiki/NTAUPAR),
[ISMEAR](https://vasp.at/wiki/ISMEAR)

---

- [↑](https://vasp.at/wiki/#cite_ref-Kaltak:PRB:2020_1-0) [M. Kaltak and G. Kresse, Phys. Rev. B. **101**, 205145 (2020).](https://doi.org/10.1103/PhysRevB.101.205145)

---

分类：ACFDT、GW、INCAR tag、Low-scaling GW and RPA、Many-body perturbation theory
