# ML W1

> 来源：[VASP Wiki · ML W1](https://vasp.at/wiki/ML_W1)

**说明**：This tag defines the weight $\beta$ for the radial (and angular) descriptor within the machine learning force field method (see this section).

| 字段 | 值 |
| --- | --- |
| 标签 | `ML W1` |
| 类型 | [real] |
| 默认值 | 0.1 |

## 官方文档

This tag defines the weight ${ \beta }$ for the radial (and angular) descriptor within the machine learning force field method (see [this section](https://vasp.at/wiki/Machine_learning_force_field:_Theory#Potential_energy_fitting)).

---

The weight for the angular descriptor ${ W_{2} }$ is internally computed from the weight of the radial descriptor ${ W_{1} }$ as:

${ W_{2}=1.0-W_{1}. }$

The value for ML_W1 must be chosen in the interval ${ [0, 1] }$.

By default, the angular and radial descriptors are both used although the latter is weighed less. In principle a weight of 0 for one of them is selectable which allows the code to internally skip the respective computation. However, it is generally recommended to use both descriptors to achieve satisfying training results.

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_RCUT1](https://vasp.at/wiki/ML_RCUT1), [ML_RCUT2](https://vasp.at/wiki/ML_RCUT2), [ML_SION1](https://vasp.at/wiki/ML_SION1), [ML_SION2](https://vasp.at/wiki/ML_SION2)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_W1%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Machine-learned force fields
