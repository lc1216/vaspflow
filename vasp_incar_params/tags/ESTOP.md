# ESTOP

> 来源：[VASP Wiki · ESTOP](https://vasp.at/wiki/ESTOP)

**说明**：specifies the stop condition for stochastic MP2.

| 字段 | 值 |
| --- | --- |
| 标签 | `ESTOP` |
| 类型 | [real] |
| 默认值 | 0.05 |

## 官方文档

ESTOP specifies the stop condition for stochastic MP2.

---

ESTOP defines the energy accuracy in units of eV for each individual tau-point of the two individual MP2 energy contributions (direct MP2 term + exchange MP2 term). Since the statistical errors of each contribution is independent, the standard deviation of the MP2 energy can be estimated as

${
\sigma = \texttt{ESTOP} * \sqrt{2 \cdot \texttt{NOMEGA}} \;.
 }$

According to our experience, the error of the resulting MP2 energy can then be safely estimated by ${ \pm 2 \sigma }$.

Thus, if you require an MP2 energy with a maximum error of ${ \Delta }$, you should set

${
 }$

See [this tutorial](https://vasp.at/wiki/Stochastic_LTMP2) for more Information about Laplace transformed MP2.

### Related tags and articles

[ALGO](https://vasp.at/wiki/ALGO),
[LMP2LT](https://vasp.at/wiki/LMP2LT),
[LSMP2LT](https://vasp.at/wiki/LSMP2LT),
[NOMEGA](https://vasp.at/wiki/NOMEGA),
[NSTORB](https://vasp.at/wiki/NSTORB)

---

---

分类：INCAR tag、MP2
