# TEBEG

> 来源：[VASP Wiki · TEBEG](https://vasp.at/wiki/TEBEG)

**说明**：sets the starting temperature (in K) for an ab-initio molecular dynamics run (0) and other routines (e.g.).

| 字段 | 值 |
| --- | --- |
| 标签 | `TEBEG` |
| 类型 | [real] |
| 默认值 | 0 |

## 官方文档

TEBEG sets the starting temperature (in K) for an ab-initio molecular dynamics run ([IBRION](https://vasp.at/wiki/IBRION)=0) and other routines (e.g. [Electron-phonon interactions from Monte-Carlo sampling](https://vasp.at/wiki/Electron-phonon_interactions_from_Monte-Carlo_sampling)).

---

If no initial velocities are supplied on the [POSCAR](https://vasp.at/wiki/POSCAR) file, the velocities are set randomly according to a Maxwell-Boltzmann distribution at the initial temperature TEBEG. Velocities are only used for molecular dynamics ([IBRION](https://vasp.at/wiki/IBRION)=0).

**Mind**: If [MDALGO](https://vasp.at/wiki/MDALGO)>0 is used VASP defines the temperature as

${
T= \frac{1}{ k_B T 3 (N_{\rm ions}-N_{\rm constraints})} \sum\limits_{n}^{N_{\rm ions}} M_n | \vec v_n |^2.
 }$

This temperature is written to the [OUTCAR](https://vasp.at/wiki/OUTCAR) file.
Depending on the type of thermostat this temperature has to be rescaled to obtain the real simulation temperature.

- [Nosé-Hoover thermostat](https://vasp.at/wiki/Nos%C3%A9-Hoover_thermostat):

In this thermostat the number of degrees of freedom including constraints are already accounted for in the potential energy term. In this this method the center of mass is conserved. This lowers the degrees of freedom by one which is also taken into account in the [OUTCAR](https://vasp.at/wiki/OUTCAR) file.

- [Andersen thermostat](https://vasp.at/wiki/Andersen_thermostat):

Same as for [Nosé-Hoover thermostat](https://vasp.at/wiki/Nos%C3%A9-Hoover_thermostat).

- [Langevin thermostat](https://vasp.at/wiki/Langevin_thermostat):

As for the [Nosé-Hoover thermostat](https://vasp.at/wiki/Nos%C3%A9-Hoover_thermostat) and [Andersen thermostat](https://vasp.at/wiki/Andersen_thermostat) in this thermostat the number of degrees of freedom including constraints are already accounted for. The center of mass is not conserved in this method, hence this method has 3 degrees of freedom more than the [Nosé-Hoover thermostat](https://vasp.at/wiki/Nos%C3%A9-Hoover_thermostat) and the [Andersen thermostat](https://vasp.at/wiki/Andersen_thermostat).

### Related tags and articles

[TEEND](https://vasp.at/wiki/TEEND),
[IBRION](https://vasp.at/wiki/IBRION),
[SMASS](https://vasp.at/wiki/SMASS)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22TEBEG%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Molecular dynamics
