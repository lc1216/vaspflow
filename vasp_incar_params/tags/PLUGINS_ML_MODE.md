# PLUGINS/ML MODE

> 来源：[VASP Wiki · PLUGINS/ML MODE](https://vasp.at/wiki/PLUGINS/ML_MODE)

**说明**：String-based tag selecting operation mode for running plugins.

| 字段 | 值 |
| --- | --- |
| 标签 | `PLUGINS/ML MODE` |
| 类型 | none run |
| 默认值 | none |

## 官方文档

String-based tag selecting operation mode for running [PLUGINS/FORCE_AND_STRESS](https://vasp.at/wiki/PLUGINS/FORCE_AND_STRESS) plugins.

---


- `PLUGINS/ML_MODE = run` VASP skips the ab-initio calculation and uses the forces and stress of the plugin to replace the forces of VASP.

### Related tags and articles

[Plugins](https://vasp.at/wiki/Plugins),
[PLUGINS/FORCE_AND_STRESS](https://vasp.at/wiki/PLUGINS/FORCE_AND_STRESS),
[PLUGINS/ML_OUTBLOCK](https://vasp.at/wiki/PLUGINS/ML_OUTBLOCK),
[PLUGINS/ML_OUTPUT_MODE](https://vasp.at/wiki/PLUGINS/ML_OUTPUT_MODE),
[PLUGINS/NEIGHBOR_CUTOFF](https://vasp.at/wiki/PLUGINS/NEIGHBOR_CUTOFF)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22PLUGINS/ML_MODE%22_incategory:%22Examples%22)

---

分类：INCAR tag
