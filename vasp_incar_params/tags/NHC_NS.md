# NHC NS

> 来源：[VASP Wiki · NHC NS](https://vasp.at/wiki/NHC_NS)

**说明**：The number of subdivisions of each RESPA step used in the integration step used in propagation of thermostat variables in the Nosé-Hoover chain thermostat.

| 字段 | 值 |
| --- | --- |
| 标签 | `NHC NS` |
| 类型 | [integer] 1 | 3 | 7 |
| 默认值 | 1 |

## 官方文档

The number of subdivisions of each RESPA step used in the integration step used in propagation of thermostat variables in the [Nosé-Hoover chain thermostat](https://vasp.at/wiki/Nos%C3%A9-Hoover_chain_thermostat).

---

The RESPA steps used in in propagation of thermostat variables in the [Nosé-Hoover chain thermostat](https://vasp.at/wiki/Nos%C3%A9-Hoover_chain_thermostat) are treated by Suzuki-Yoshida scheme[[1]](https://vasp.at/wiki/#cite_note-1)[[2]](https://vasp.at/wiki/#cite_note-2), whereby each step is subdivided further into NHC_NS parts. First, fourth, and sixth order schemes with, 1, 3, and 7 steps, respectively, are supported.

### Related tags and articles

[NHC_PERIOD](https://vasp.at/wiki/NHC_PERIOD), [NHC_NRESPA](https://vasp.at/wiki/NHC_NRESPA), [Nosé-Hoover chain thermostat](https://vasp.at/wiki/Nos%C3%A9-Hoover_chain_thermostat)

---

- [↑](https://vasp.at/wiki/#cite_ref-1) [M. Suzuki, J. Math. Phys. 26, 601 (1985).](https://pubs.aip.org/aip/jmp/article/26/4/601/227573/Decomposition-formulas-of-exponential-operators)

- [↑](https://vasp.at/wiki/#cite_ref-2) [H. Yoshida, Phys. Lett. A 150, 262 (1990).](https://www.sciencedirect.com/science/article/abs/pii/0375960190900923)

---

分类：INCAR tag、Thermostats
