# ANDERSEN PROB

> 来源：[VASP Wiki · ANDERSEN PROB](https://vasp.at/wiki/ANDERSEN_PROB)

**说明**：sets the collision probability for the Anderson thermostat (in case VASP was compiled with -Dtbdyn).

| 字段 | 值 |
| --- | --- |
| 标签 | `ANDERSEN PROB` |
| 类型 | 0≤[real]≤1 |
| 默认值 | 0 |

## 官方文档

ANDERSEN_PROB sets the collision probability for the Anderson thermostat (in case VASP was compiled with [-Dtbdyn](https://vasp.at/wiki/Precompiler_flags)).

---

In the approach proposed by Andersen[[1]](https://vasp.at/wiki/#cite_note-Andersen80-1) the system is thermally coupled to a fictitious heat bath with the desired temperature. The coupling is represented by stochastic impulsive forces that act occasionally on randomly selected particles. The collision probability is defined as an average number of collisions per atom and time-step. This quantity can be controlled by the flag ANDERSEN_PROB. The total number of collisions with the heat-bath is written in the file [REPORT](https://vasp.at/wiki/REPORT) for each MD step.


### Related tags and articles

[MDALGO](https://vasp.at/wiki/MDALGO)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ANDERSEN_PROB%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-Andersen80_1-0) [H. C. Andersen, J. Chem. Phys. 72, 2384 (1980).](http://dx.doi.org/10.1063/1.439486)

---

---

分类：INCAR tag、Molecular dynamics、Thermostats
