# LVTOT

> 来源：[VASP Wiki · LVTOT](https://vasp.at/wiki/LVTOT)

**说明**：Determines whether the total local potential $V_{\text{LOCPOT}}(\mathbf{r})$ (in eV) is written to the file.

| 字段 | 值 |
| --- | --- |
| 标签 | `LVTOT` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

Determines whether the total local potential ${ V_{\text{LOCPOT}}(\mathbf{r}) }$ (in eV) is written to the [LOCPOT](https://vasp.at/wiki/LOCPOT) file.

---

${
V_{\text{LOCPOT}}(\mathbf{r}) =
V_{\text{ionic}}(\mathbf{r}) +
\int \frac{n(\mathbf{r'})}{|\mathbf{r}-\mathbf{r'}|}d\mathbf{r'}+
V_{\text{xc}}(\mathbf{r})
 }$

where ${ V_{\text{ionic}}(\mathbf{r}) }$ is the ionic potential,
the second term is the Hartree potential, and
${ V_{\text{xc}}(\mathbf{r}) }$ is the (semi-)local exchange-correlation potential.


> **Warning**: LVHAR=T changes the content of the LOCPOT file.

[WRT_POTENTIAL](https://vasp.at/wiki/WRT_POTENTIAL) also gives access to the total local potential and offers more options.

### Related tags and articles

[Computing the work function](https://vasp.at/wiki/Computing_the_work_function), [LVHAR](https://vasp.at/wiki/LVHAR), [LOCPOT](https://vasp.at/wiki/LOCPOT), [WRT_POTENTIAL](https://vasp.at/wiki/WRT_POTENTIAL), [LVACPOTAV](https://vasp.at/wiki/LVACPOTAV), [POT](https://vasp.at/wiki/POT)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LVTOT%22_incategory:%22Examples%22)

---

---

分类：Electronic ground-state properties、INCAR tag、Potential
