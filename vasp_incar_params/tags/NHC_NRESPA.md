# NHC NRESPA

> 来源：[VASP Wiki · NHC NRESPA](https://vasp.at/wiki/NHC_NRESPA)

**说明**：The number of subdivisions of the integration step used in propagation of thermostat variables in the Nosé-Hoover chain thermostat.

| 字段 | 值 |
| --- | --- |
| 标签 | `NHC NRESPA` |
| 类型 | [integer] |
| 默认值 | 1 |

## 官方文档

The number of subdivisions of the integration step used in propagation of thermostat variables in the [Nosé-Hoover chain thermostat](https://vasp.at/wiki/Nos%C3%A9-Hoover_chain_thermostat).

---

NHC_NRESPA sets the number of subdivisions of the integration step used in propagation of thermostat variables in the [[Nosé-Hoover chain thermostat. This might be needed in accurate calculations where, due to rapidly varying terms appearing in thermostat variables propagators could cause significant drifts of total energy (including energy contributions due to thermostat), which is a conserved quantity.

### Related tags and articles

[NHC_PERIOD](https://vasp.at/wiki/NHC_PERIOD), [NHC_NS](https://vasp.at/wiki/NHC_NS), [Nosé-Hoover chain thermostat](https://vasp.at/wiki/Nos%C3%A9-Hoover_chain_thermostat)

---

---

分类：INCAR tag、Thermostats
