# ML LBASIS DISCARD

> 来源：[VASP Wiki · ML LBASIS DISCARD](https://vasp.at/wiki/ML_LBASIS_DISCARD)

**说明**：Controls whether calculation is continued or stopped after the maximum number of local reference configurations for a given species is reached.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML LBASIS DISCARD` |
| 类型 | [logical] |
| 默认值 | .TRUE. |

## 官方文档

Controls whether calculation is continued or stopped after the maximum number of local reference configurations [ML_MB](https://vasp.at/wiki/ML_MB) for a given species is reached.

---


For ML_LBASIS_DISCARD=.TRUE. (default) the code will not stop, when the number of local reference configurations for a given species would exceed the maximum, but old configurations may be replaced by new ones.

In multi-component systems it can happen that, although [ML_MB](https://vasp.at/wiki/ML_MB) is set to the maximum that is computationally affordable, one species exceeds [ML_MB](https://vasp.at/wiki/ML_MB) while the other species are not sufficiently sampled and still far below [ML_MB](https://vasp.at/wiki/ML_MB). For that ML_LBASIS_DISCARD=.TRUE. should be set. In that case the fast sampled species would retain the same number of local reference configurations and the new local reference configurations would replace old ones. At the same time new local reference configurations could be added for the slowly-sampled species further improving their accuracy for fitting.

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_MB](https://vasp.at/wiki/ML_MB), [ML_MCONF](https://vasp.at/wiki/ML_MCONF), [ML_EPS_LOW](https://vasp.at/wiki/ML_EPS_LOW)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_LBASIS_DISCARD%22_incategory:%22Examples%22)

---

分类：INCAR tag、Machine-learned force fields
